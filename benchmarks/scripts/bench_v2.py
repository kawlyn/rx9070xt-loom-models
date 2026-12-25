#!/usr/bin/env python3
# =============================================================================
# Teaching File: bench_v2.py
# Purpose: Unified v2 benchmark runner for both Loom (loom-serve) and
#          llama.cpp (llama-server) on an AMD Radeon RX 9070 XT (gfx1201).
# Plain-English Terms:
#   - TTFT (Time To First Token): Wait time from request sent to first output.
#   - ITL (Inter-Token Latency): Time gap between streamed chunks during output.
#   - p50 / p95 / p99: Median (50%), near-worst (95%), and worst-tail (99%).
#   - SSE (Server-Sent Events): HTTP streaming format ("data: {...}\n\n").
#   - KV Cache / Prefix Cache: Saved prompt math reused on follow-up turns.
#   - Concurrency (N=1,2,4): How many users send requests at the exact same time.
#   - MTP (Multi-Token Prediction): Draft-and-verify decoding for faster output.
# Safety: Stops the server cleanly in a "finally:" block even if a test fails.
# =============================================================================

"""Unified v2 benchmark harness for Loom vs llama.cpp on RX 9070 XT (gfx1201).

Backward-compatible with v1 results.json: adds inline ITL (p50/p95/p99) inside each
metrics.<case> and appends a structured `v2` object covering:
  1. Inter-Token Latency (ITL p50/p95/p99 + per-token normalized ITL)
  2. Concurrency / Batched Throughput (N=1, 2, 4 parallel 2k_dec requests)
  3. Warm-Prefix TTFT (8K KV prefix-cache reuse)
  4. Mini-NIAH passkey retrieval (8K & max_ctx-1K x 10/50/90% depths)
  5. Power Efficiency (tok/s/W, J/tok) + Peak VRAM via amdgpu sysfs
  6. PPL / Logprobs probe with graceful fallback + greedy continuation parity
  7. Usability Smoke Suite (18 deterministic JSON/tool-call + mini-IFEval prompts)
"""
import argparse
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import niah_suite  # noqa: E402
import ppl_probe  # noqa: E402
import telemetry  # noqa: E402
import usability_suite  # noqa: E402

LOOM_SERVE = (
    os.environ.get("LOOM_SERVE")
    or shutil.which("loom-serve")
    or "/var/cache/lemonade/bin/loom/releases/v0.3.0/loom-serve"
)
LLAMA_SERVER = (
    os.environ.get("LLAMA_SERVER")
    or "/var/cache/lemonade/bin/llamacpp/rocm-stable/llama-b12973/llama-server"
)
# Vulkan build of llama.cpp (uses Mesa RADV driver on Linux instead of ROCm HIP).
LLAMA_VULKAN_SERVER = (
    os.environ.get("LLAMA_VULKAN_SERVER")
    or "/var/cache/lemonade/bin/llamacpp/vulkan/llama-server"
)
ROCM_PATHS_FILE = (
    os.environ.get("ROCM_PATHS_FILE")
    or "/var/cache/lemonade/bin/therock-wheels/gfx1201-10.2.0/runtime_paths.txt"
)

WORDS = [
    "apple", "river", "mountain", "forest", "planet", "engine", "silver", "bridge",
    "garden", "window", "market", "harbor", "shadow", "lantern", "desert", "copper",
]


# Repeat simple words to create a predictable prompt of about n tokens.
def make_prompt(n):
    return " ".join(WORDS[i % len(WORDS)] for i in range(n))


# Return the p-th percentile (for example p50=median, p95=slow tail).
def percentile(vals, p):
    if not vals:
        return None
    s = sorted(vals)
    idx = (len(s) - 1) * (p / 100.0)
    lo = int(idx)
    hi = min(lo + 1, len(s) - 1)
    frac = idx - lo
    return round(s[lo] + (s[hi] - s[lo]) * frac, 2)


# Calculate chunk-to-chunk gaps (ms) and mean time per generated token.
def compute_itl(chunk_ts, total_tokens):
    if len(chunk_ts) < 2:
        return {"p50": None, "p95": None, "p99": None, "mean": None, "samples": 0, "norm_tok_mean_ms": None}
    diffs = [(chunk_ts[i] - chunk_ts[i - 1]) * 1000.0 for i in range(1, len(chunk_ts))]
    total_ms = (chunk_ts[-1] - chunk_ts[0]) * 1000.0
    norm = round(total_ms / max(total_tokens - 1, 1), 2) if total_tokens > 1 else None
    return {
        "p50": percentile(diffs, 50),
        "p95": percentile(diffs, 95),
        "p99": percentile(diffs, 99),
        "mean": round(sum(diffs) / len(diffs), 2),
        "samples": len(diffs),
        "norm_tok_mean_ms": norm,
    }


# Send a streaming SSE chat request and record TTFT, ITL, tokens, and text.
def stream_chat(port, model_name, content, max_tokens=256, thinking=False, reasoning_effort=None, timeout=240):
    body = {
        "model": model_name,
        "messages": [{"role": "user", "content": content}],
        "temperature": 0,
        "max_tokens": max_tokens,
        "stream": True,
        "stream_options": {"include_usage": True},
    }
    if thinking is not None:
        body["chat_template_kwargs"] = {"enable_thinking": thinking}
    if reasoning_effort is not None:
        body["reasoning_effort"] = reasoning_effort
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.perf_counter()
    ttft = None
    first_any = None
    usage = None
    chunks = []
    rchunks = []
    chunk_ts = []
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        for raw in resp:
            line = raw.decode("utf-8", errors="ignore").strip()
            if not line.startswith("data: "):
                continue
            payload = line[6:]
            if payload == "[DONE]":
                break
            d = json.loads(payload)
            if d.get("usage"):
                usage = d["usage"]
            ch = d.get("choices") or []
            if ch:
                delta = ch[0].get("delta", {})
                rc = delta.get("reasoning_content")
                ctext = delta.get("content")
                if rc or ctext:
                    now = time.perf_counter()
                    chunk_ts.append(now)
                    if first_any is None:
                        first_any = now - t0
                if rc:
                    rchunks.append(rc)
                if ctext:
                    if ttft is None:
                        ttft = time.perf_counter() - t0
                    chunks.append(ctext)
    total = time.perf_counter() - t0
    eff_ttft = first_any if first_any is not None else (ttft or 0.0)
    ct = usage["completion_tokens"] if usage else (len(chunks) + len(rchunks))
    pt = usage["prompt_tokens"] if usage else 0
    cached = ((usage or {}).get("prompt_tokens_details") or {}).get("cached_tokens", 0)
    gen_s = max(total - eff_ttft, 1e-6)
    tps = (ct - 1) / gen_s if ct > 1 else 0.0
    pp_tps = pt / max(eff_ttft, 1e-6) if pt > 0 else 0.0
    return {
        "pt": pt,
        "ct": ct,
        "cached_tokens": cached,
        "ttft_ms": round(eff_ttft * 1000, 1),
        "content_ttft_ms": round((ttft or 0.0) * 1000, 1),
        "total_s": round(total, 2),
        "tok_s": round(tps, 1),
        "pp_tok_s": round(pp_tps, 1),
        "itl_ms": compute_itl(chunk_ts, ct),
        "text": "".join(chunks),
        "reasoning": "".join(rchunks),
    }


# Start loom-serve or llama-server as a child process and wait until ready.
def start_server(args, port, np_slots=1, override_ctx=None):
    dep_path = None
    ctx = override_ctx if override_ctx is not None else args.ctx
    if args.backend == "loom":
        env = dict(os.environ, HAL_AMD_GPU_ASSIGNMENT=os.environ.get("HAL_AMD_GPU_ASSIGNMENT", "linux_device:226:128"))
        cmd = [LOOM_SERVE, f"--model={args.model_path}"]
        if args.use_definition or not args.preset:
            model_spec = {"path": args.model_path}
            if args.preset:
                model_spec["preset"] = args.preset
            defn = {
                "kind": "text",
                "rows": args.rows,
                "context_capacity": ctx,
                "prefill_capacity": args.prefill,
                "max_tokens": args.max_tokens,
            }
            if args.draft_depth is not None:
                defn["draft_depth"] = args.draft_depth
            dep = {"name": args.model_name, "model": model_spec, "definition": defn}
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
                json.dump(dep, f)
                dep_path = f.name
            cmd = [LOOM_SERVE, f"--model={dep_path}"]
        else:
            cmd.append(f"--preset={args.preset}")
        cmd += [
            "--device=amdgpu://?completion_spin_ns=4294967295",
            f"--memory_bytes={args.memory_bytes}",
            "--state_slab_bytes=4mib",
            "--weight_slab_bytes=64mib",
            f"--listen=127.0.0.1:{port}",
            "--workers=8",
        ]
    else:
        # Both 'llama' (ROCm HIP) and 'vulkan' (Mesa RADV) run llama-server.
        if args.backend == "vulkan":
            # GGML_VK_VISIBLE_DEVICES=0 pins the RX 9070 XT and avoids the 780M iGPU.
            # Disable implicit Vulkan layers (like MangoHud overlays) so they cannot crash compute servers.
            server_bin = LLAMA_VULKAN_SERVER
            ld_path = os.path.dirname(server_bin)
            if os.environ.get("LD_LIBRARY_PATH"):
                ld_path = f"{ld_path}:{os.environ['LD_LIBRARY_PATH']}"
            env = dict(
                os.environ,
                GGML_VK_VISIBLE_DEVICES=os.environ.get("GGML_VK_VISIBLE_DEVICES", "0"),
                LD_LIBRARY_PATH=ld_path,
                DISABLE_MANGOHUD="1",
                VK_LOADER_LAYERS_DISABLE="~implicit~",
            )
            env.pop("MANGOHUD", None)
        else:
            server_bin = LLAMA_SERVER
            rocm_paths = [l.strip() for l in open(ROCM_PATHS_FILE) if l.strip()] if os.path.exists(ROCM_PATHS_FILE) else []
            ld_path = ":".join(rocm_paths + [os.path.dirname(server_bin)])
            env = dict(os.environ, HIP_VISIBLE_DEVICES="0", LD_LIBRARY_PATH=ld_path)
        cmd = [
            server_bin,
            "-m", args.model_path,
            "-ngl", "999",
            "-fa", "on",
            "-c", str(ctx),
            "-np", str(np_slots),
            "--host", "127.0.0.1",
            "--port", str(port),
        ]
        if args.draft_gguf:
            cmd += ["-md", args.draft_gguf, "--spec-type", "draft-mtp", "-ngld", "999", "--spec-draft-n-max", "4"]

    log_path = args.log if np_slots == 1 else f"{args.log}.np{np_slots}"
    lf = open(log_path, "w")
    p = subprocess.Popen(cmd, env=env, stdout=lf, stderr=subprocess.STDOUT)
    t0 = time.time()
    ok = False
    try:
        while time.time() - t0 < 150:
            if p.poll() is not None:
                break
            try:
                if args.backend == "loom":
                    st = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/status", timeout=2).read())
                    if st.get("data"):
                        reg = st["data"][0]["loom"]["registration"]
                        if reg == "ready":
                            ok = True
                            break
                        if reg == "failed":
                            raise RuntimeError(f"loom registration failed: {json.dumps(st['data'][0]['loom'].get('error'))}")
                else:
                    h = urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2)
                    if h.status == 200:
                        ok = True
                        break
            except RuntimeError:
                raise
            except Exception:
                pass
            time.sleep(0.3)
        if not ok:
            lf.flush()
            tail = open(log_path).read()[-2000:] if os.path.exists(log_path) else ""
            raise RuntimeError(f"{args.backend} (np={np_slots}) failed to become ready (rc={p.poll()}):\n{tail}")
        return p, lf, dep_path, round(time.time() - t0, 2)
    except Exception:
        stop_server(p, lf, dep_path)
        raise


# Gracefully terminate the child server and delete any temporary JSON file.
def stop_server(p, lf, dep_path):
    try:
        p.terminate()
        p.wait(timeout=10)
    except Exception:
        try:
            p.kill()
        except Exception:
            pass
    try:
        lf.close()
    except Exception:
        pass
    if dep_path and os.path.exists(dep_path):
        try:
            os.remove(dep_path)
        except Exception:
            pass


# Fire N=1, 2, and 4 parallel 2k_dec requests to measure batch throughput.
def run_concurrency(port, model_name, max_n, thinking, reasoning_effort, prompt_words=1800, max_tokens=160):
    results = {}
    base_prefix = "Here is a list of reference notes:\n" + make_prompt(prompt_words)
    for n in (1, 2, 4):
        if n > max_n:
            continue
        prompts = [
            f"{base_prefix}\n\n[Req {i}] Ignore the words above and briefly explain how TCP congestion control works."
            for i in range(n)
        ]
        # Distinct tiny prefix per request ensures real batching rather than collapsing into identical cache line.
        t0 = time.perf_counter()
        with concurrent.futures.ThreadPoolExecutor(max_workers=n) as ex:
            futs = [
                ex.submit(stream_chat, port, model_name, pr, max_tokens, thinking, reasoning_effort, 240)
                for pr in prompts
            ]
            res = [f.result() for f in futs]
        wall_s = max(time.perf_counter() - t0, 1e-6)
        total_ct = sum(r["ct"] for r in res)
        ttfts = [r["ttft_ms"] for r in res]
        per_users = [r["tok_s"] for r in res]
        agg_tps = round(total_ct / wall_s, 1)
        results[str(n)] = {
            "agg_tok_s": agg_tps,
            "per_user_tok_s": round(sum(per_users) / len(per_users), 1),
            "ttft_p50_ms": percentile(ttfts, 50),
            "ttft_p95_ms": percentile(ttfts, 95),
            "wall_s": round(wall_s, 2),
            "total_ct": total_ct,
        }
    base_agg = (results.get("1") or {}).get("agg_tok_s") or 0
    for k, v in results.items():
        n = int(k)
        v["scaling_eff"] = round(v["agg_tok_s"] / (base_agg * n), 2) if base_agg > 0 else None
    return results


# Run two 8K requests sharing the exact same prefix to measure cache speedup.
def run_prefix_cache(port, model_name, thinking, reasoning_effort, prefix_tokens=8000):
    prefix = niah_suite.build_haystack_prefix(prefix_tokens, seed_tag="PC")
    p_cold = f"{prefix}\n\nQuestion A: In one short sentence, summarize the main role of a paged KV cache."
    p_warm = f"{prefix}\n\nQuestion B: In one short sentence, summarize why BTRFS snapshots are fast."
    r_cold = stream_chat(port, model_name, p_cold, max_tokens=48, thinking=thinking, reasoning_effort=reasoning_effort)
    r_warm = stream_chat(port, model_name, p_warm, max_tokens=48, thinking=thinking, reasoning_effort=reasoning_effort)
    spd = round(r_cold["ttft_ms"] / max(r_warm["ttft_ms"], 0.1), 2)
    return {
        "prefix_tokens": r_cold["pt"],
        "cold_ttft_ms": r_cold["ttft_ms"],
        "warm_ttft_ms": r_warm["ttft_ms"],
        "speedup_x": spd,
        "cached_tokens_reported": r_warm.get("cached_tokens", 0),
        "cache_hit": spd >= 1.5,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=["loom", "llama", "vulkan"], required=True)
    ap.add_argument("--model-path", required=True)
    ap.add_argument("--model-name", required=True)
    ap.add_argument("--ctx", type=int, required=True)
    ap.add_argument("--rows", type=int, default=4)
    ap.add_argument("--prefill", type=int, default=1024)
    ap.add_argument("--max-tokens", type=int, default=4096)
    ap.add_argument("--memory-bytes", type=int, default=15000000000)
    ap.add_argument("--draft-depth", type=int, default=None)
    ap.add_argument("--draft-gguf", default=None)
    ap.add_argument("--thinking", choices=["true", "false", "omit"], default="false")
    ap.add_argument("--reasoning-effort", default=None)
    ap.add_argument("--preset", default="chat-16gb")
    ap.add_argument("--use-definition", action="store_true")
    ap.add_argument("--sections", default="all", help="Comma list: core,itl,concurrency,prefix,niah,power,ppl,usability or all")
    ap.add_argument("--skip-niah", action="store_true")
    ap.add_argument("--skip-usability", action="store_true")
    ap.add_argument("--skip-concurrency", action="store_true")
    ap.add_argument("--skip-ppl", action="store_true")
    ap.add_argument("--port", type=int, default=8165)
    ap.add_argument("--out", required=True)
    ap.add_argument("--log", required=True)
    args = ap.parse_args()

    want = set(s.strip().lower() for s in args.sections.split(",") if s.strip())
    if "all" in want:
        want = {"core", "itl", "concurrency", "prefix", "niah", "power", "ppl", "usability"}
    if args.skip_niah:
        want.discard("niah")
    if args.skip_usability:
        want.discard("usability")
    if args.skip_concurrency:
        want.discard("concurrency")
    if args.skip_ppl:
        want.discard("ppl")

    thinking = {"true": True, "false": False, "omit": None}[args.thinking]
    card = telemetry.find_primary_amdgpu_card()
    idle_sample = telemetry.sample_once(card) if card else None
    idle_w = round(idle_sample["power_w"], 1) if (idle_sample and idle_sample["power_w"] is not None) else None

    out = {
        "backend": args.backend,
        "model": args.model_name,
        "ctx": args.ctx,
        "rows": args.rows,
        "prefill": args.prefill,
        "depth": args.draft_depth,
        "load_s": None,
        "metrics": {},
        "outputs": {},
        "v2": {"schema_version": 2},
    }

    p, lf, dep_path, load_s = start_server(args, args.port, np_slots=1)
    try:
        out["load_s"] = load_s
        print(f"=== [v2] {args.backend} {args.model_name} ctx={args.ctx} load={load_s}s sections={sorted(want)} ===", flush=True)
        # Warmup
        stream_chat(args.port, args.model_name, "Say hi.", max_tokens=16, thinking=thinking, reasoning_effort=args.reasoning_effort)

        # 1. Core + ITL + Power
        decode_powers = []
        prefill_powers = []
        peak_vram = None
        all_itls = []

        if "core" in want or "itl" in want or "power" in want:
            core_cases = [
                ("short", "What is the capital of France? Answer in one word.", 64, "other"),
                ("essay", "Write a clear, concise essay explaining how virtual memory and page tables work in modern operating systems.", 256, "decode"),
                ("code", "Write a clean Python implementation of an LRU cache using a doubly linked list and hash map with docstrings and type hints.", 256, "decode"),
                ("1k_pp", make_prompt(1000) + "\n\nReply with one sentence describing what the word bridge means.", 64, "prefill"),
                ("2k_dec", "Here is a list of words:\n" + make_prompt(2000) + "\n\nIgnore the words above and write a paragraph explaining how TCP congestion control works.", 256, "decode"),
            ]
            if args.ctx >= 10240:
                core_cases.append(("8k_pp", make_prompt(8000) + "\n\nReply with one sentence describing what the word harbor means.", 64, "prefill"))
            if args.ctx >= 12288:
                core_cases.append(("8k_dec", "Here is a list of words:\n" + make_prompt(8000) + "\n\nIgnore the words above and explain how TLS 1.3 handshakes work.", 256, "decode"))

            for name, prompt, max_t, kind in core_cases:
                ps = telemetry.PowerSampler(card, interval_s=0.1).start() if ("power" in want and card) else None
                r = stream_chat(args.port, args.model_name, prompt, max_tokens=max_t, thinking=thinking, reasoning_effort=args.reasoning_effort)
                ps_sum = ps.stop() if ps else None
                if ps_sum:
                    if ps_sum["peak_vram_gib"] is not None:
                        peak_vram = max(peak_vram or 0.0, ps_sum["peak_vram_gib"])
                    if kind == "decode" and ps_sum["avg_w"] is not None:
                        decode_powers.append((r["tok_s"], ps_sum["avg_w"], ps_sum["peak_w"] or ps_sum["avg_w"]))
                    elif kind == "prefill" and ps_sum["avg_w"] is not None:
                        prefill_powers.append(ps_sum["avg_w"])
                entry = {k: r[k] for k in ("pt", "ct", "ttft_ms", "content_ttft_ms", "total_s", "tok_s", "pp_tok_s")}
                entry["itl_ms"] = r["itl_ms"]
                out["metrics"][name] = entry
                out["outputs"][name] = r["text"]
                if r["reasoning"]:
                    out["outputs"][name + "_reasoning"] = r["reasoning"][:500]
                if kind == "decode" and r["itl_ms"]["p50"] is not None:
                    all_itls.append(r["itl_ms"])
                print(
                    f"  {name:7s}: pt={r['pt']:5d} ct={r['ct']:3d} ttft={r['ttft_ms']:6.1f}ms "
                    f"dec={r['tok_s']:5.1f} pp={r['pp_tok_s']:7.1f} "
                    f"itl(p50/p95/p99)={r['itl_ms']['p50']}/{r['itl_ms']['p95']}/{r['itl_ms']['p99']}",
                    flush=True,
                )

        if all_itls:
            out["v2"]["itl_summary"] = {
                "p50_ms": round(sum(x["p50"] for x in all_itls) / len(all_itls), 2),
                "p95_ms": round(max(x["p95"] for x in all_itls if x["p95"] is not None), 2),
                "p99_ms": round(max(x["p99"] for x in all_itls if x["p99"] is not None), 2),
                "norm_tok_mean_ms": round(
                    sum(x["norm_tok_mean_ms"] for x in all_itls if x["norm_tok_mean_ms"] is not None)
                    / max(sum(1 for x in all_itls if x["norm_tok_mean_ms"] is not None), 1),
                    2,
                ),
            }

        if "power" in want:
            dec_avg_w = round(sum(w for _, w, _ in decode_powers) / len(decode_powers), 1) if decode_powers else None
            dec_pk_w = round(max(pk for _, _, pk in decode_powers), 1) if decode_powers else None
            dec_avg_tps = (sum(t for t, _, _ in decode_powers) / len(decode_powers)) if decode_powers else None
            pref_avg_w = round(sum(prefill_powers) / len(prefill_powers), 1) if prefill_powers else None
            tpw, jpt = telemetry.efficiency_metrics(dec_avg_tps, dec_avg_w)
            out["v2"]["power"] = {
                "card": card["card"] if card else None,
                "idle_w": idle_w,
                "decode_avg_w": dec_avg_w,
                "decode_peak_w": dec_pk_w,
                "prefill_avg_w": pref_avg_w,
                "tok_per_watt": tpw,
                "j_per_tok": jpt,
                "peak_vram_gib": peak_vram,
                "total_vram_gib": card["vram_total_gib"] if card else None,
            }
            print(f"  power  : dec_avg={dec_avg_w}W peak={dec_pk_w}W tok/s/W={tpw} J/tok={jpt} peak_vram={peak_vram}GiB", flush=True)

        # 3. Warm-Prefix TTFT
        if "prefix" in want and args.ctx >= 10240:
            pc = run_prefix_cache(args.port, args.model_name, thinking, args.reasoning_effort, prefix_tokens=8000)
            out["v2"]["prefix_cache"] = pc
            print(f"  prefix : pt={pc['prefix_tokens']} cold={pc['cold_ttft_ms']}ms warm={pc['warm_ttft_ms']}ms ({pc['speedup_x']}x) cached={pc['cached_tokens_reported']}", flush=True)

        # 4. Mini-NIAH
        if "niah" in want:
            niah_res = niah_suite.run_niah(args.port, args.model_name, args.ctx, thinking=thinking, reasoning_effort=args.reasoning_effort)
            out["v2"]["niah"] = niah_res
            print(f"  niah   : {niah_res['passed']}/{niah_res['total']} lengths={niah_res['lengths']}", flush=True)

        # 6. PPL / Logprobs probe + greedy parity continuations
        if "ppl" in want:
            ppl_res = ppl_probe.run_ppl_probe(args.port, args.backend, args.model_name, thinking=thinking, reasoning_effort=args.reasoning_effort)
            out["v2"]["ppl"] = ppl_res
            print(f"  ppl    : status={ppl_res['status']} ppl={ppl_res['ppl']} note={ppl_res['reason']}", flush=True)

        # 7. Usability Smoke Suite
        if "usability" in want:
            us_res = usability_suite.run_usability(args.port, args.model_name, thinking=thinking, reasoning_effort=args.reasoning_effort)
            out["v2"]["usability"] = us_res
            print(f"  usable : {us_res['passed']}/{us_res['total']} (json_tool={us_res['json_tool']}, ifeval={us_res['ifeval']}, think_leaks={us_res['think_leaks']})", flush=True)

        # 2. Concurrency on Loom (already supports rows=4 in the same server instance!)
        if "concurrency" in want and args.backend == "loom":
            conc = run_concurrency(args.port, args.model_name, min(args.rows, 4), thinking, args.reasoning_effort)
            out["v2"]["concurrency"] = conc
            print("  conc   :", " | ".join(f"N={k}: agg={v['agg_tok_s']} user={v['per_user_tok_s']} eff={v['scaling_eff']}" for k, v in conc.items()), flush=True)
    finally:
        stop_server(p, lf, dep_path)

    # 2b. Concurrency on llama-server (ROCm or Vulkan) requires -np 4 (separate clean pass so 8K/NIAH get full slot ctx).
    if "concurrency" in want and args.backend in ("llama", "vulkan"):
        conc_ctx = max(12288, min(args.ctx, 16384))
        p2, lf2, dep2, _ = start_server(args, args.port + 1, np_slots=4, override_ctx=conc_ctx)
        try:
            stream_chat(args.port + 1, args.model_name, "Say hi.", max_tokens=8, thinking=thinking, reasoning_effort=args.reasoning_effort)
            conc = run_concurrency(args.port + 1, args.model_name, 4, thinking, args.reasoning_effort)
            out["v2"]["concurrency"] = conc
            print("  conc   :", " | ".join(f"N={k}: agg={v['agg_tok_s']} user={v['per_user_tok_s']} eff={v['scaling_eff']}" for k, v in conc.items()), flush=True)
        finally:
            stop_server(p2, lf2, dep2)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w") as outf:
        json.dump(out, outf, indent=2)


if __name__ == "__main__":
    main()
