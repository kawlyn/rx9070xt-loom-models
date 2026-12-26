#!/usr/bin/env python3
# =============================================================================
# Teaching File: bench_v2.py
# Purpose: Unified v2 benchmark runner that drives all three runtimes
#          (Loom, llama.cpp ROCm, and llama.cpp Vulkan) end-to-end through
#          Lemonade Server (http://127.0.0.1:13305) on an AMD Radeon RX 9070 XT.
# Plain-English Terms:
#   - TTFT (Time To First Token): Wait time from request sent to first output.
#   - ITL (Inter-Token Latency): Time gap between streamed chunks during output.
#   - p50 / p95 / p99: Median (50%), near-worst (95%), and worst-tail (99%).
#   - SSE (Server-Sent Events): HTTP streaming format ("data: {...}\n\n").
#   - KV Cache / Prefix Cache: Saved prompt math reused on follow-up turns.
#   - Concurrency (N=1,2,4): How many users send requests at the exact same time.
#   - MTP (Multi-Token Prediction): Draft-and-verify decoding for faster output.
#   - Harness: The program that loads models and sends test requests. Here it is
#     Lemonade Server itself, so cold load time and HTTP routing are included.
# Safety: Unloads Lemonade cleanly in a "finally:" block even if a test fails.
# =============================================================================

"""Unified v2 benchmark harness running Loom, ROCm, and Vulkan via Lemonade Server.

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
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import niah_suite  # noqa: E402
import ppl_probe  # noqa: E402
import telemetry  # noqa: E402
import usability_suite  # noqa: E402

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


# Read Lemonade Server's version string from /api/v1/health so results record it.
def get_lemonade_version(port):
    try:
        data = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/api/v1/health", timeout=5).read())
        return data.get("version") or "unknown"
    except Exception:
        return "unknown"


# Unload any active model in Lemonade Server and pause briefly so VRAM frees up.
def lemonade_unload(port=None):
    cmd = ["lemonade"]
    if port is not None:
        cmd += ["--port", str(port)]
    cmd.append("unload")
    # Ignore non-zero exit codes in case nothing was loaded yet.
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    time.sleep(1.0)


# Cold-load a model through Lemonade Server and return load time in seconds.
def lemonade_load(args, np_slots=1, override_ctx=None):
    model_id = args.lemonade_model or args.model_name
    ctx = override_ctx if override_ctx is not None else args.ctx
    # Always start from an empty GPU so every run measures a true cold load.
    lemonade_unload(args.port)

    cmd = ["lemonade", "--port", str(args.port), "load", model_id]
    if args.backend == "loom":
        # Registered Loom bundles already point to their chat-16gb model.json config.
        pass
    elif args.backend == "llama":
        # Pass flash attention (-fa on) and parallel slot count (-np) to llama-server.
        # Lemonade adds --ctx-size, --port, --jinja, and --model-draft automatically.
        ll_args = f"-np {np_slots} -fa on"
        cmd += ["--llamacpp", "rocm", "--ctx-size", str(ctx), "--llamacpp-args", ll_args]
    elif args.backend == "vulkan":
        # Pin Vulkan0 (RX 9070 XT discrete GPU) so Lemonade avoids the 780M iGPU.
        ll_args = f"-np {np_slots} -fa on"
        cmd += [
            "--llamacpp", "vulkan",
            "--llamacpp-device", os.environ.get("LEMONADE_VULKAN_DEVICE", "Vulkan0"),
            "--ctx-size", str(ctx),
            "--llamacpp-args", ll_args,
        ]

    log_path = args.log if np_slots == 1 else f"{args.log}.np{np_slots}"
    t0 = time.perf_counter()
    with open(log_path, "w") as lf:
        lf.write(f"CMD: {' '.join(cmd)}\n")
        lf.flush()
        proc = subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT, timeout=240)
    elapsed = round(time.perf_counter() - t0, 2)
    if proc.returncode != 0:
        tail = open(log_path).read()[-2000:] if os.path.exists(log_path) else ""
        raise RuntimeError(f"lemonade load failed for {args.backend}/{model_id} (rc={proc.returncode}):\n{tail}")
    return elapsed


# Send a streaming SSE chat request through Lemonade Server and record TTFT, ITL, tokens, and text.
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
        # Distinct tiny suffix per request encourages real batching instead of identical prompt reuse.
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
    ap.add_argument("--model-path", default=None, help="Unused when routing via Lemonade Server (kept for compatibility)")
    ap.add_argument("--model-name", required=True, help="Display/logical model ID recorded in results.json")
    ap.add_argument("--lemonade-model", default=None, help="Exact registered Lemonade model name (defaults to --model-name)")
    ap.add_argument("--ctx", type=int, required=True)
    ap.add_argument("--rows", type=int, default=4)
    ap.add_argument("--prefill", type=int, default=1024)
    ap.add_argument("--max-tokens", type=int, default=4096)
    ap.add_argument("--draft-depth", type=int, default=None)
    ap.add_argument("--thinking", choices=["true", "false", "omit"], default="false")
    ap.add_argument("--reasoning-effort", default=None)
    ap.add_argument("--sections", default="all", help="Comma list: core,itl,concurrency,prefix,niah,power,ppl,usability or all")
    ap.add_argument("--skip-niah", action="store_true")
    ap.add_argument("--skip-usability", action="store_true")
    ap.add_argument("--skip-concurrency", action="store_true")
    ap.add_argument("--skip-ppl", action="store_true")
    ap.add_argument("--port", type=int, default=13305, help="Lemonade Server HTTP port (default: 13305)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--log", required=True)
    args = ap.parse_args()

    model_id = args.lemonade_model or args.model_name
    lemonade_ver = get_lemonade_version(args.port)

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
        "harness": f"lemonade-server {lemonade_ver}",
        "backend": args.backend,
        "lemonade_model": model_id,
        "model": args.model_name,
        "ctx": args.ctx,
        "rows": args.rows,
        "prefill": args.prefill,
        "depth": args.draft_depth,
        "load_s": None,
        "metrics": {},
        "outputs": {},
        "v2": {"schema_version": 2, "harness": f"lemonade-server {lemonade_ver}"},
    }

    load_s = lemonade_load(args, np_slots=1)
    try:
        out["load_s"] = load_s
        print(
            f"=== [v2 via Lemonade {lemonade_ver}] {args.backend} {model_id} ctx={args.ctx} "
            f"load={load_s}s sections={sorted(want)} ===",
            flush=True,
        )
        # Warmup request so GPU kernels settle before timed measurements.
        stream_chat(args.port, model_id, "Say hi.", max_tokens=16, thinking=thinking, reasoning_effort=args.reasoning_effort)

        # 1. Core speed + ITL + GPU power telemetry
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
                r = stream_chat(args.port, model_id, prompt, max_tokens=max_t, thinking=thinking, reasoning_effort=args.reasoning_effort)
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

        # 3. Warm-Prefix TTFT (8K KV prefix-cache reuse)
        if "prefix" in want and args.ctx >= 10240:
            pc = run_prefix_cache(args.port, model_id, thinking, args.reasoning_effort, prefix_tokens=8000)
            out["v2"]["prefix_cache"] = pc
            print(f"  prefix : pt={pc['prefix_tokens']} cold={pc['cold_ttft_ms']}ms warm={pc['warm_ttft_ms']}ms ({pc['speedup_x']}x) cached={pc['cached_tokens_reported']}", flush=True)

        # 4. Mini-NIAH passkey retrieval
        if "niah" in want:
            niah_res = niah_suite.run_niah(args.port, model_id, args.ctx, thinking=thinking, reasoning_effort=args.reasoning_effort)
            out["v2"]["niah"] = niah_res
            print(f"  niah   : {niah_res['passed']}/{niah_res['total']} lengths={niah_res['lengths']}", flush=True)

        # 6. PPL / Logprobs probe + greedy parity continuations
        if "ppl" in want:
            ppl_res = ppl_probe.run_ppl_probe(args.port, args.backend, model_id, thinking=thinking, reasoning_effort=args.reasoning_effort)
            out["v2"]["ppl"] = ppl_res
            print(f"  ppl    : status={ppl_res['status']} ppl={ppl_res['ppl']} note={ppl_res['reason']}", flush=True)

        # 7. Usability Smoke Suite (18 deterministic JSON/tool-call + mini-IFEval prompts)
        if "usability" in want:
            us_res = usability_suite.run_usability(args.port, model_id, thinking=thinking, reasoning_effort=args.reasoning_effort)
            out["v2"]["usability"] = us_res
            print(f"  usable : {us_res['passed']}/{us_res['total']} (json_tool={us_res['json_tool']}, ifeval={us_res['ifeval']}, think_leaks={us_res['think_leaks']})", flush=True)

        # 2. Concurrency on Loom (already supports rows=4 in the same loaded instance)
        if "concurrency" in want and args.backend == "loom":
            conc = run_concurrency(args.port, model_id, min(args.rows, 4), thinking, args.reasoning_effort)
            out["v2"]["concurrency"] = conc
            print("  conc   :", " | ".join(f"N={k}: agg={v['agg_tok_s']} user={v['per_user_tok_s']} eff={v['scaling_eff']}" for k, v in conc.items()), flush=True)
    finally:
        lemonade_unload(args.port)

    # 2b. Concurrency on llama.cpp (ROCm or Vulkan) reloads through Lemonade with -np 4
    #     (only when rows > 1; tight rows=1 models like 13.4 GB REAP skip multi-slot reload).
    if "concurrency" in want and args.backend in ("llama", "vulkan") and args.rows > 1:
        conc_ctx = max(12288, min(args.ctx, 16384))
        lemonade_load(args, np_slots=4, override_ctx=conc_ctx)
        try:
            stream_chat(args.port, model_id, "Say hi.", max_tokens=8, thinking=thinking, reasoning_effort=args.reasoning_effort)
            conc = run_concurrency(args.port, model_id, 4, thinking, args.reasoning_effort)
            out["v2"]["concurrency"] = conc
            print("  conc   :", " | ".join(f"N={k}: agg={v['agg_tok_s']} user={v['per_user_tok_s']} eff={v['scaling_eff']}" for k, v in conc.items()), flush=True)
        finally:
            lemonade_unload(args.port)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w") as outf:
        json.dump(out, outf, indent=2)


if __name__ == "__main__":
    main()
