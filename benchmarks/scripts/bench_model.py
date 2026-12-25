#!/usr/bin/env python3
# =============================================================================
# Teaching File: bench_model.py (v1 baseline benchmark harness)
# Purpose: Measure cold server load time, TTFT (Time To First Token), decode
#          speed (tok/s), and prefill speed (pp_tok_s) for Loom vs llama.cpp.
# Plain-English Terms:
#   - Prefill: Reading the user's input prompt into GPU memory (before replying).
#   - Decode: Generating output tokens one step at a time.
#   - Warmup: One short throwaway request so GPU kernels compile/load first.
#   - temperature=0: Deterministic greedy output so runs are repeatable.
# Note: Legacy v1 direct-binary script (spawns loom-serve / llama-server directly).
#       For the official Lemonade Server harness (all 3 runtimes), use bench_v2.py.
# =============================================================================

"""Reusable Loom vs llama.cpp ROCm b12973 benchmark harness for RX 9070 XT (gfx1201)."""
import argparse
import json
import os
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.request

LOOM_SERVE = os.environ.get("LOOM_SERVE") or shutil.which("loom-serve") or "/var/cache/lemonade/bin/loom/releases/v0.3.0/loom-serve"
LLAMA_SERVER = "/var/cache/lemonade/bin/llamacpp/rocm-stable/llama-b12973/llama-server"
ROCM_PATHS_FILE = "/var/cache/lemonade/bin/therock-wheels/gfx1201-10.2.0/runtime_paths.txt"

WORDS = [
    "apple", "river", "mountain", "forest", "planet", "engine", "silver", "bridge",
    "garden", "window", "market", "harbor", "shadow", "lantern", "desert", "copper",
]

# Repeat simple words to create a predictable prompt of about n tokens.
def make_prompt(n):
    return " ".join(WORDS[i % len(WORDS)] for i in range(n))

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
    t0 = time.time()
    ttft = None
    first_any = None
    usage = None
    timings = None
    chunks = []
    rchunks = []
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
            if d.get("timings"):
                timings = d["timings"]
            ch = d.get("choices") or []
            if ch:
                delta = ch[0].get("delta", {})
                rc = delta.get("reasoning_content")
                if rc:
                    if first_any is None:
                        first_any = time.time() - t0
                    rchunks.append(rc)
                ctext = delta.get("content")
                if ctext:
                    if first_any is None:
                        first_any = time.time() - t0
                    if ttft is None:
                        ttft = time.time() - t0
                    chunks.append(ctext)
    total = time.time() - t0
    eff_ttft = first_any if first_any is not None else (ttft or 0.0)
    ct = usage["completion_tokens"] if usage else (len(chunks) + len(rchunks))
    pt = usage["prompt_tokens"] if usage else 0
    gen_s = max(total - eff_ttft, 1e-6)
    tps = (ct - 1) / gen_s if ct > 1 else 0.0
    pp_tps = pt / max(eff_ttft, 1e-6) if pt > 0 else 0.0
    return {
        "pt": pt,
        "ct": ct,
        "ttft_ms": round(eff_ttft * 1000, 1),
        "content_ttft_ms": round((ttft or 0.0) * 1000, 1),
        "total_s": round(total, 2),
        "tok_s": round(tps, 1),
        "pp_tok_s": round(pp_tps, 1),
        "timings": timings,
        "text": "".join(chunks),
        "reasoning": "".join(rchunks),
    }

# Run the standard v1 prompt set: short, essay, code, 1k, 2k, and 8k.
def run_suite(port, model_name, ctx, thinking, reasoning_effort, long_max_tokens=256, short_max_tokens=64):
    # Warmup
    stream_chat(port, model_name, "Say hi.", max_tokens=short_max_tokens, thinking=thinking, reasoning_effort=reasoning_effort)
    short = stream_chat(port, model_name, "What is the capital of France? Answer in one word.", max_tokens=short_max_tokens, thinking=thinking, reasoning_effort=reasoning_effort)
    essay = stream_chat(port, model_name, "Write a clear, concise essay explaining how virtual memory and page tables work in modern operating systems.", max_tokens=long_max_tokens, thinking=thinking, reasoning_effort=reasoning_effort)
    code = stream_chat(port, model_name, "Write a clean Python implementation of an LRU cache using a doubly linked list and hash map with docstrings and type hints.", max_tokens=long_max_tokens, thinking=thinking, reasoning_effort=reasoning_effort)
    p1k = stream_chat(port, model_name, make_prompt(1000) + "\n\nReply with one sentence describing what the word bridge means.", max_tokens=short_max_tokens, thinking=thinking, reasoning_effort=reasoning_effort)
    p2k = stream_chat(port, model_name, "Here is a list of words:\n" + make_prompt(2000) + "\n\nIgnore the words above and write a paragraph explaining how TCP congestion control works.", max_tokens=max(192, long_max_tokens), thinking=thinking, reasoning_effort=reasoning_effort)
    cases = [("short", short), ("essay", essay), ("code", code), ("1k_pp", p1k), ("2k_dec", p2k)]
    if ctx >= 10240:
        p8k = stream_chat(port, model_name, make_prompt(8000) + "\n\nReply with one sentence describing what the word harbor means.", max_tokens=short_max_tokens, thinking=thinking, reasoning_effort=reasoning_effort)
        cases.append(("8k_pp", p8k))
    if ctx >= 12288:
        p8kd = stream_chat(port, model_name, "Here is a list of words:\n" + make_prompt(8000) + "\n\nIgnore the words above and explain how TLS 1.3 handshakes work.", max_tokens=max(192, long_max_tokens), thinking=thinking, reasoning_effort=reasoning_effort)
        cases.append(("8k_dec", p8kd))
    return cases

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=["loom", "llama"], required=True)
    ap.add_argument("--model-path", required=True, help="model.json for loom, .gguf for llama")
    ap.add_argument("--model-name", required=True)
    ap.add_argument("--ctx", type=int, required=True)
    ap.add_argument("--rows", type=int, default=4)
    ap.add_argument("--prefill", type=int, default=1024)
    ap.add_argument("--max-tokens", type=int, default=4096)
    ap.add_argument("--memory-bytes", type=int, default=15000000000)
    ap.add_argument("--thinking", choices=["true", "false", "omit"], default="false")
    ap.add_argument("--reasoning-effort", default=None)
    ap.add_argument("--long-max-tokens", type=int, default=256)
    ap.add_argument("--short-max-tokens", type=int, default=64)
    ap.add_argument("--preset", default="chat-16gb")
    ap.add_argument("--use-definition", action="store_true")
    ap.add_argument("--port", type=int, default=8165)
    ap.add_argument("--out", required=True)
    ap.add_argument("--log", required=True)
    args = ap.parse_args()

    thinking = {"true": True, "false": False, "omit": None}[args.thinking]
    dep_path = None
    if args.backend == "loom":
        env = dict(os.environ, HAL_AMD_GPU_ASSIGNMENT="linux_device:226:128")
        model_spec = {"path": args.model_path}
        if args.preset:
            model_spec["preset"] = args.preset
        dep = {"name": args.model_name, "model": model_spec}
        if args.use_definition or not args.preset:
            dep["definition"] = {
                "kind": "text",
                "rows": args.rows,
                "context_capacity": args.ctx,
                "prefill_capacity": args.prefill,
                "max_tokens": args.max_tokens,
            }
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(dep, f)
            dep_path = f.name
        cmd = [
            LOOM_SERVE, f"--model={dep_path}",
            "--device=amdgpu://?completion_spin_ns=4294967295",
            f"--memory_bytes={args.memory_bytes}",
            "--state_slab_bytes=4mib",
            "--weight_slab_bytes=64mib",
            f"--listen=127.0.0.1:{args.port}",
            "--workers=8",
        ]
    else:
        rocm_paths = [l.strip() for l in open(ROCM_PATHS_FILE) if l.strip()]
        ld_path = ":".join(rocm_paths + [os.path.dirname(LLAMA_SERVER)])
        env = dict(os.environ, HIP_VISIBLE_DEVICES="0", LD_LIBRARY_PATH=ld_path)
        cmd = [
            LLAMA_SERVER, "-m", args.model_path,
            "-ngl", "999", "-fa", "on",
            "-c", str(args.ctx), "-np", "1",
            "--host", "127.0.0.1", "--port", str(args.port),
        ]

    with open(args.log, "w") as lf:
        p = subprocess.Popen(cmd, env=env, stdout=lf, stderr=subprocess.STDOUT)
    try:
        t0 = time.time()
        ok = False
        while time.time() - t0 < 150:
            if p.poll() is not None:
                break
            try:
                if args.backend == "loom":
                    st = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{args.port}/v1/status", timeout=2).read())
                    if st.get("data"):
                        reg = st["data"][0]["loom"]["registration"]
                        if reg == "ready":
                            ok = True
                            break
                        if reg == "failed":
                            raise RuntimeError(f"loom registration failed: {json.dumps(st['data'][0]['loom'].get('error'))}")
                else:
                    h = urllib.request.urlopen(f"http://127.0.0.1:{args.port}/health", timeout=2)
                    if h.status == 200:
                        ok = True
                        break
            except Exception:
                pass
            time.sleep(0.5)
        if not ok:
            tail = open(args.log).read()[-2000:] if os.path.exists(args.log) else ""
            raise RuntimeError(f"{args.backend} failed to become ready (rc={p.poll()}):\n{tail}")
        load_s = round(time.time() - t0, 2)
        cases = run_suite(
            args.port, args.model_name, args.ctx,
            thinking=thinking, reasoning_effort=args.reasoning_effort,
            long_max_tokens=args.long_max_tokens, short_max_tokens=args.short_max_tokens,
        )
        print(f"=== {args.backend} {args.model_name} ctx={args.ctx} load={load_s}s ===", flush=True)
        out = {"backend": args.backend, "model": args.model_name, "ctx": args.ctx, "rows": args.rows, "prefill": args.prefill, "load_s": load_s, "metrics": {}, "outputs": {}}
        for name, r in cases:
            print(f"  {name:7s}: pt={r['pt']:5d} ct={r['ct']:3d} ttft={r['ttft_ms']:6.1f}ms dec={r['tok_s']:5.1f} tok/s pp={r['pp_tok_s']:6.1f} tok/s", flush=True)
            out["metrics"][name] = {k: r[k] for k in ("pt", "ct", "ttft_ms", "content_ttft_ms", "total_s", "tok_s", "pp_tok_s")}
            out["outputs"][name] = r["text"]
            if r["reasoning"]:
                out["outputs"][name + "_reasoning"] = r["reasoning"][:500]
        with open(args.out, "w") as outf:
            json.dump(out, outf, indent=2)
    finally:
        p.terminate()
        try:
            p.wait(timeout=10)
        except Exception:
            p.kill()
        if dep_path and os.path.exists(dep_path):
            os.remove(dep_path)

if __name__ == "__main__":
    main()
