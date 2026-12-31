#!/usr/bin/env python3
"""Standardized Cross-ISA llama-bench / llama-server benchmark & JSONL logger.

Logs one atomic JSONL record per run with schema:
  model, quant, drafter, node, isa, backend,
  prompt_tps, gen_tps, draft_acceptance_rate, peak_ram_mb, watts, meta

Enforces edge-safe speculative defaults:
  - --spec-draft-n-max 2 on IQ3_XXS, RVV 1.0 (opi-rv2), and CM5 (nostromo-cm5)
  - --min-p 0 and llama.cpp >= b12847 gate for MiniCPM5-15B-A2.5B
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
from telemetry_cross_isa import CrossISASampler

WORDS = [
    "apple", "river", "mountain", "forest", "planet", "engine", "silver", "bridge",
    "garden", "window", "market", "harbor", "shadow", "lantern", "desert", "copper",
]
ESSAY_PROMPT = (
    "Write a clear, concise essay explaining how virtual memory and page tables "
    "work in modern operating systems."
)
CODE_PROMPT = (
    "Write a clean Python implementation of an LRU cache using a doubly linked list "
    "and hash map with docstrings and type hints."
)
PARITY_PROMPT = "Explain the difference between a mutex and a semaphore in three concise bullet points."


def make_prompt(n):
    return " ".join(WORDS[i % len(WORDS)] for i in range(n))


def load_json(name):
    with open(os.path.join(SCRIPT_DIR, name), "r") as f:
        return json.load(f)


def build_env(backend_cfg):
    env = os.environ.copy()
    for k, v in (backend_cfg.get("env") or {}).items():
        env[k] = str(v)
    rp_file = backend_cfg.get("runtime_paths_file")
    if rp_file and os.path.isfile(rp_file):
        paths = [ln.strip() for ln in open(rp_file) if ln.strip()]
        existing = env.get("LD_LIBRARY_PATH", "")
        env["LD_LIBRARY_PATH"] = ":".join(paths + ([existing] if existing else []))
    return env


def resolve_bin(path_str):
    expanded = os.path.expanduser(path_str)
    if os.path.sep in expanded:
        return expanded
    return shutil.which(expanded) or expanded


def get_llama_build(bin_path, env):
    try:
        out = subprocess.check_output([bin_path, "--version"], env=env, stderr=subprocess.STDOUT, text=True, timeout=10)
        m = re.search(r"build\s+(\d+)", out)
        if m:
            return int(m.group(1)), out.strip().splitlines()[0]
        return None, out.strip().splitlines()[0] if out.strip() else "unknown"
    except Exception as e:
        return None, f"error: {e}"


NO_PROXY_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def wait_server_ready(port, proc, timeout=240):
    t0 = time.perf_counter()
    while time.perf_counter() - t0 < timeout:
        if proc.poll() is not None:
            return False, round(time.perf_counter() - t0, 2)
        try:
            with NO_PROXY_OPENER.open(f"http://127.0.0.1:{port}/health", timeout=3) as r:
                if r.status == 200:
                    return True, round(time.perf_counter() - t0, 2)
        except Exception:
            pass
        time.sleep(0.4)
    return False, round(time.perf_counter() - t0, 2)


def stream_chat(port, content, max_tokens=256, thinking=False, min_p=None, timeout=900):
    body = {
        "model": "local",
        "messages": [{"role": "user", "content": content}],
        "temperature": 0.0,
        "seed": 42,
        "max_tokens": max_tokens,
        "stream": True,
        "stream_options": {"include_usage": True},
    }
    if thinking is not None:
        body["chat_template_kwargs"] = {"enable_thinking": thinking}
    if min_p is not None:
        body["min_p"] = min_p

    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.perf_counter()
    first_any = None
    usage = None
    timings = None
    chunks = []
    with NO_PROXY_OPENER.open(req, timeout=timeout) as resp:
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
            if d.get("timings"):
                timings = d["timings"]
            ch = d.get("choices") or []
            if ch:
                delta = ch[0].get("delta", {})
                txt = delta.get("content") or delta.get("reasoning_content")
                if txt:
                    if first_any is None:
                        first_any = time.perf_counter() - t0
                    if delta.get("content"):
                        chunks.append(delta["content"])
    total = time.perf_counter() - t0
    eff_ttft = first_any if first_any is not None else total
    ct = (usage or {}).get("completion_tokens") or (timings or {}).get("predicted_n") or len(chunks)
    pt = (usage or {}).get("prompt_tokens") or (timings or {}).get("prompt_n") or 0

    if timings and timings.get("predicted_per_second"):
        gen_tps = round(float(timings["predicted_per_second"]), 2)
    else:
        gen_s = max(total - eff_ttft, 1e-6)
        gen_tps = round((ct - 1) / gen_s, 2) if ct > 1 else 0.0

    if timings and timings.get("prompt_per_second"):
        pp_tps = round(float(timings["prompt_per_second"]), 2)
    else:
        pp_tps = round(pt / max(eff_ttft, 1e-6), 2) if pt > 0 else 0.0

    draft_n = (timings or {}).get("draft_n")
    draft_acc = (timings or {}).get("draft_n_accepted")
    acc_rate = round(draft_acc / draft_n, 4) if (draft_n and draft_n > 0 and draft_acc is not None) else None

    return {
        "pt": pt,
        "ct": ct,
        "ttft_ms": round(eff_ttft * 1000.0, 1),
        "gen_tps": gen_tps,
        "prompt_tps": pp_tps,
        "draft_n": draft_n,
        "draft_n_accepted": draft_acc,
        "draft_acceptance_rate": acc_rate,
        "text": "".join(chunks),
    }


def compute_spec_n_max(args, node_cfg, model_cfg, quant):
    if args.spec_draft_n_max is not None:
        return args.spec_draft_n_max
    # Edge-safe speculative cap: IQ3_XXS, RVV 1.0, or CM5 -> n-max 2
    if (
        (quant and "IQ3" in quant.upper())
        or node_cfg.get("edge_safe_draft_cap")
        or "rvv" in node_cfg.get("isa", "").lower()
    ):
        return 2
    return model_cfg.get("default_spec_draft_n_max") or node_cfg.get("default_spec_draft_n_max", 3)


def build_server_cmd(bin_path, backend_cfg, node_cfg, model_cfg, args, port, use_drafter=True):
    cmd = [
        bin_path,
        "-m", os.path.abspath(args.model_path),
        "--host", "127.0.0.1",
        "--port", str(port),
        "-c", str(args.ctx or node_cfg.get("default_ctx", 4096)),
        "--jinja",
    ]
    cmd.extend(backend_cfg.get("extra_args") or [])

    kvq = args.kv_quant if args.kv_quant is not None else node_cfg.get("kv_quant")
    if kvq and kvq.lower() != "none":
        cmd.extend(["-ctk", kvq, "-ctv", kvq])

    for tok in (model_cfg.get("extra_args") or []):
        cmd.append(tok)

    if use_drafter and args.draft_path:
        spec_type = args.spec_type or model_cfg.get("spec_type") or "draft-simple"
        n_max = compute_spec_n_max(args, node_cfg, model_cfg, args.quant or model_cfg.get("default_quant", ""))
        cmd.extend([
            "--spec-type", spec_type,
            "--spec-draft-model", os.path.abspath(args.draft_path),
            "--spec-draft-n-max", str(n_max),
        ])
        if "-ngl" in cmd:
            ngl_val = cmd[cmd.index("-ngl") + 1]
            cmd.extend(["--spec-draft-ngl", "0" if ngl_val == "0" else "99"])
    return cmd


def run_llama_server_bench(args, node_cfg, backend_cfg, model_cfg, env, build_num, build_str):
    bin_path = resolve_bin(backend_cfg["llama_server"])
    use_drafter = bool(args.draft_path)
    cmd = build_server_cmd(bin_path, backend_cfg, node_cfg, model_cfg, args, args.port, use_drafter=use_drafter)
    thinking = model_cfg.get("thinking")
    min_p = 0.0 if "--min-p" in (model_cfg.get("extra_args") or []) else None

    log_path = f"/tmp/bench_cross_isa_{args.node}_{args.model}_{args.backend}_{'spec' if use_drafter else 'base'}.log"
    print(f"[run] {' '.join(cmd)}", flush=True)
    lf = open(log_path, "w")
    proc = subprocess.Popen(cmd, env=env, stdout=lf, stderr=subprocess.STDOUT)
    sampler = CrossISASampler(
        telemetry_cfg=node_cfg.get("telemetry"),
        pid=proc.pid,
        watts_override=args.watts_override,
    )
    try:
        ok, load_s = wait_server_ready(args.port, proc, timeout=args.load_timeout)
        if not ok:
            lf.close()
            tail = open(log_path).read()[-600:]
            raise RuntimeError(f"llama-server failed to start ({load_s}s): {tail}")
        print(f"  ready in {load_s}s", flush=True)

        # Warmup
        stream_chat(args.port, "Say hi.", max_tokens=16, thinking=thinking, min_p=min_p)

        sampler.start()
        cases = {}
        for cname, prompt, mt in [
            ("essay", ESSAY_PROMPT, args.max_tokens),
            ("code", CODE_PROMPT, args.max_tokens),
            ("1k_pp", make_prompt(args.pp_tokens) + "\n\nReply with one sentence describing what the word bridge means.", 24),
        ]:
            m = stream_chat(args.port, prompt, max_tokens=mt, thinking=thinking, min_p=min_p)
            cases[cname] = m
            acc_str = f" acc={m['draft_acceptance_rate']:.3f}" if m["draft_acceptance_rate"] is not None else ""
            print(
                f"    [{cname:5s}] pt={m['pt']:4d} ct={m['ct']:3d} "
                f"pp={m['prompt_tps']:7.1f} gen={m['gen_tps']:6.1f} ttft={m['ttft_ms']:6.1f}ms{acc_str}",
                flush=True,
            )
        telem = sampler.stop()
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
        if not lf.closed:
            lf.close()

    total_draft_n = sum(c["draft_n"] for c in cases.values() if c.get("draft_n"))
    total_draft_acc = sum(c["draft_n_accepted"] for c in cases.values() if c.get("draft_n_accepted") is not None)
    overall_acc = round(total_draft_acc / total_draft_n, 4) if total_draft_n > 0 else None

    avg_gen_tps = round((cases["essay"]["gen_tps"] + cases["code"]["gen_tps"]) / 2.0, 2)
    prompt_tps = cases["1k_pp"]["prompt_tps"]

    quant = args.quant or model_cfg.get("default_quant", "Q4_K_M")
    drafter = (args.drafter_name or model_cfg.get("drafter_name") or os.path.basename(args.draft_path)) if use_drafter else "none"

    record = {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "model": args.model,
        "quant": quant,
        "drafter": drafter,
        "node": args.node,
        "isa": node_cfg["isa"],
        "backend": args.backend,
        "prompt_tps": prompt_tps,
        "gen_tps": avg_gen_tps,
        "draft_acceptance_rate": overall_acc,
        "peak_ram_mb": telem["peak_ram_mb"],
        "watts": telem["watts"],
        "meta": {
            "mode": "llama-server",
            "llama_build": build_num,
            "llama_version": build_str,
            "ctx": args.ctx or node_cfg.get("default_ctx", 4096),
            "spec_type": (args.spec_type or model_cfg.get("spec_type")) if use_drafter else "none",
            "spec_draft_n_max": compute_spec_n_max(args, node_cfg, model_cfg, quant) if use_drafter else 0,
            "load_s": load_s,
            "essay_tps": cases["essay"]["gen_tps"],
            "code_tps": cases["code"]["gen_tps"],
            "essay_ttft_ms": cases["essay"]["ttft_ms"],
            "code_ttft_ms": cases["code"]["ttft_ms"],
            "1k_pp_tps": cases["1k_pp"]["prompt_tps"],
            "draft_n": total_draft_n or None,
            "draft_n_accepted": total_draft_acc if total_draft_n else None,
            "max_vram_mb": telem["max_vram_mb"],
            "max_gtt_mb": telem["max_gtt_mb"],
            "peak_rss_mb": telem["peak_rss_mb"],
        },
    }
    return record


def run_llama_bench_mode(args, node_cfg, backend_cfg, model_cfg, env, build_num, build_str):
    bin_path = resolve_bin(backend_cfg["llama_bench"])
    cmd = [
        bin_path,
        "-m", os.path.abspath(args.model_path),
        "-p", "512", "-n", "128", "-r", "3", "-o", "json",
    ]
    # Translate compatible flags from backend extra_args
    extra = backend_cfg.get("extra_args") or []
    i = 0
    while i < len(extra):
        if extra[i] in ("-ngl", "-t", "-dev") and i + 1 < len(extra):
            cmd.extend([extra[i], extra[i + 1]])
            i += 2
        elif extra[i] == "-fa" and i + 1 < len(extra):
            cmd.extend(["-fa", "1" if extra[i + 1] in ("on", "1", "auto") else "0"])
            i += 2
        elif extra[i] == "--no-repack":
            cmd.extend(["--repack", "0"])
            i += 1
        else:
            i += 1

    print(f"[bench] {' '.join(cmd)}", flush=True)
    proc = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    sampler = CrossISASampler(
        telemetry_cfg=node_cfg.get("telemetry"),
        pid=proc.pid,
        watts_override=args.watts_override,
    ).start()
    out, err = proc.communicate(timeout=600)
    telem = sampler.stop()
    if proc.returncode != 0:
        raise RuntimeError(f"llama-bench failed ({proc.returncode}): {err[-500:]}")
    rows = json.loads(out)
    pp_tps = None
    gen_tps = None
    for r in rows:
        if r.get("n_prompt", 0) > 0 and r.get("n_gen", 0) == 0:
            pp_tps = round(float(r["avg_ts"]), 2)
        elif r.get("n_gen", 0) > 0 and r.get("n_prompt", 0) == 0:
            gen_tps = round(float(r["avg_ts"]), 2)

    quant = args.quant or model_cfg.get("default_quant", "Q4_K_M")
    return {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "model": args.model,
        "quant": quant,
        "drafter": "none",
        "node": args.node,
        "isa": node_cfg["isa"],
        "backend": args.backend,
        "prompt_tps": pp_tps,
        "gen_tps": gen_tps,
        "draft_acceptance_rate": None,
        "peak_ram_mb": telem["peak_ram_mb"],
        "watts": telem["watts"],
        "meta": {
            "mode": "llama-bench",
            "llama_build": build_num,
            "llama_version": build_str,
            "max_vram_mb": telem["max_vram_mb"],
            "max_gtt_mb": telem["max_gtt_mb"],
            "peak_rss_mb": telem["peak_rss_mb"],
        },
    }


def append_jsonl(path, record):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "a") as f:
        f.write(json.dumps(record) + "\n")
        f.flush()
        os.fsync(f.fileno())


def main():
    p = argparse.ArgumentParser(description="Cross-ISA llama-bench / llama-server JSONL benchmark harness")
    p.add_argument("--node", required=True, help="Node key in nodes.json")
    p.add_argument("--model", required=True, help="Model key in roster.json")
    p.add_argument("--model-path", required=True, help="Path to target GGUF")
    p.add_argument("--draft-path", default=None, help="Path to drafter GGUF (omit for non-speculative)")
    p.add_argument("--drafter-name", default=None, help="Override drafter label in JSONL")
    p.add_argument("--spec-type", default=None, help="Override --spec-type (e.g. draft-dflash, draft-mtp, draft-dflash2, draft-dspark)")
    p.add_argument("--spec-draft-n-max", type=int, default=None, help="Override --spec-draft-n-max")
    p.add_argument("--backend", default=None, help="Backend key in node profile (e.g. rocm, vulkan, cpu-neon)")
    p.add_argument("--mode", choices=["llama-server", "llama-bench"], default="llama-server")
    p.add_argument("--quant", default=None, help="Quant label (e.g. Q4_K_M, IQ3_XXS, Q8_0)")
    p.add_argument("--ctx", type=int, default=None, help="Context size override")
    p.add_argument("--kv-quant", default=None, help="KV cache quant (q8_0, q4_0, none)")
    p.add_argument("--max-tokens", type=int, default=256, help="Max generation tokens for essay/code")
    p.add_argument("--pp-tokens", type=int, default=1000, help="Prompt word count for prefill test (default 1000)")
    p.add_argument("--port", type=int, default=18090, help="Local llama-server port")
    p.add_argument("--load-timeout", type=int, default=240)
    p.add_argument("--watts-override", type=float, default=None, help="Manual wattmeter reading (e.g. USB-C meter on RV2)")
    p.add_argument("--output", default=os.path.join(SCRIPT_DIR, "results.jsonl"), help="Output JSONL file path")
    args = p.parse_args()

    nodes = load_json("nodes.json")["nodes"]
    roster = load_json("roster.json")["models"]
    if args.node not in nodes:
        sys.exit(f"Unknown node '{args.node}'. Valid: {list(nodes.keys())}")
    if args.model not in roster:
        sys.exit(f"Unknown model '{args.model}'. Valid: {list(roster.keys())}")

    node_cfg = nodes[args.node]
    model_cfg = roster[args.model]
    args.backend = args.backend or node_cfg["default_backend"]
    if args.backend not in node_cfg["backends"]:
        sys.exit(f"Unknown backend '{args.backend}' for node '{args.node}'. Valid: {list(node_cfg['backends'].keys())}")
    backend_cfg = node_cfg["backends"][args.backend]
    env = build_env(backend_cfg)

    bin_key = "llama_bench" if args.mode == "llama-bench" else "llama_server"
    bin_path = resolve_bin(backend_cfg[bin_key])
    build_num, build_str = get_llama_build(bin_path, env)

    min_build = model_cfg.get("min_llama_build")
    if min_build and build_num is not None and build_num > 1 and build_num < min_build:
        sys.exit(f"ERROR: {args.model} requires llama.cpp >= b{min_build}, found b{build_num} ({bin_path})")
    elif min_build and (build_num is None or build_num <= 1):
        print(f"[warn] shallow/unversioned llama.cpp build ({build_num}) for {args.model}; continuing", flush=True)

    if args.mode == "llama-bench":
        rec = run_llama_bench_mode(args, node_cfg, backend_cfg, model_cfg, env, build_num, build_str)
    else:
        rec = run_llama_server_bench(args, node_cfg, backend_cfg, model_cfg, env, build_num, build_str)

    append_jsonl(args.output, rec)
    print(f"[saved] {args.output} -> {json.dumps({k: rec[k] for k in ('model','quant','drafter','node','backend','prompt_tps','gen_tps','draft_acceptance_rate','peak_ram_mb','watts')})}", flush=True)


if __name__ == "__main__":
    main()
