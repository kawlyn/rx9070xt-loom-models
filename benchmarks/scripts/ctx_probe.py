#!/usr/bin/env python3
# =============================================================================
# Teaching File: ctx_probe.py
# Purpose: Verify that a Loom model fits inside a strict VRAM budget at its
#          advertised maximum context length, and safely rejects oversized input.
# 4-step test order:
#   1. Send a near-full prompt (context - reply margin) -> must return HTTP 200.
#   2. Send a short sanity check ("Paris") -> confirms normal replies still work.
#   3. Send an over-limit prompt (context + 512) -> must return HTTP 400 error.
#   4. Send another sanity check ("Paris") -> confirms clean error recovery.
# =============================================================================

"""Test Loom context admission inside a VRAM budget: full prompt -> sanity -> over-limit HTTP 400 -> sanity."""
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
WORDS = [
    "apple", "river", "mountain", "forest", "planet", "engine", "silver", "bridge",
    "garden", "window", "market", "harbor", "shadow", "lantern", "desert", "copper",
]

# Repeat simple words to create a predictable prompt of about n tokens.
def make_prompt(n):
    return " ".join(WORDS[i % len(WORDS)] for i in range(n))

def chat(port, model_name, content, max_tokens=64, thinking=False):
    body = {
        "model": model_name,
        "messages": [{"role": "user", "content": content}],
        "temperature": 0,
        "max_tokens": max_tokens,
    }
    if thinking is not None:
        body["chat_template_kwargs"] = {"enable_thinking": thinking}
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-path", required=True)
    ap.add_argument("--model-name", required=True)
    ap.add_argument("--ctx", type=int, required=True)
    ap.add_argument("--rows", type=int, default=4)
    ap.add_argument("--prefill", type=int, default=1024)
    ap.add_argument("--max-tokens", type=int, default=4096)
    ap.add_argument("--memory-bytes", type=int, default=15000000000)
    ap.add_argument("--thinking", choices=["true", "false", "omit"], default="false")
    ap.add_argument("--short-max-tokens", type=int, default=64)
    ap.add_argument("--preset", default="chat-16gb")
    ap.add_argument("--use-definition", action="store_true", help="Send explicit definition override instead of relying on preset alone")
    ap.add_argument("--port", type=int, default=8166)
    ap.add_argument("--log", required=True)
    args = ap.parse_args()

    thinking = {"true": True, "false": False, "omit": None}[args.thinking]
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
    with open(args.log, "w") as lf:
        p = subprocess.Popen(cmd, env=env, stdout=lf, stderr=subprocess.STDOUT)
    try:
        t0 = time.time()
        ok = False
        while time.time() - t0 < 120:
            if p.poll() is not None:
                break
            try:
                st = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{args.port}/v1/status", timeout=2).read())
                if st.get("data"):
                    reg = st["data"][0]["loom"]["registration"]
                    if reg == "ready":
                        ok = True
                        break
                    if reg == "failed":
                        print(f"FAIL_REGISTER ctx={args.ctx} error={json.dumps(st['data'][0]['loom'].get('error'))}", flush=True)
                        raise SystemExit(2)
            except Exception:
                pass
            time.sleep(0.5)
        if not ok:
            print(f"FAIL_LOAD ctx={args.ctx} rc={p.poll()}")
            print(open(args.log).read()[-1500:])
            raise SystemExit(2)
        print(f"READY ctx={args.ctx} rows={args.rows} prefill={args.prefill} in {time.time()-t0:.2f}s", flush=True)

        # 1. Near-full prompt (leave margin for template + reply)
        n_full = max(256, args.ctx - args.short_max_tokens - 256)
        r_full = chat(args.port, args.model_name, make_prompt(n_full) + "\n\nReply with the word OK.", max_tokens=args.short_max_tokens, thinking=thinking)
        print(f"  FULL_CTX: pt={r_full['usage']['prompt_tokens']} ct={r_full['usage']['completion_tokens']} content={r_full['choices'][0]['message'].get('content')!r}", flush=True)

        # 2. Sanity ("Paris")
        r_san = chat(args.port, args.model_name, "What is the capital of France? Answer in one word.", max_tokens=args.short_max_tokens, thinking=thinking)
        print(f"  SANITY_1: {r_san['choices'][0]['message'].get('content')!r}", flush=True)

        # 3. Over-limit prompt -> expect HTTP 400
        try:
            chat(args.port, args.model_name, make_prompt(args.ctx + 512) + "\n\nSay OK.", max_tokens=16, thinking=thinking)
            print("  OVER_LIMIT: UNEXPECTED 200", flush=True)
            raise SystemExit(3)
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="ignore")[:200]
            print(f"  OVER_LIMIT: HTTP {e.code} ({err_body})", flush=True)
            if e.code != 400:
                raise SystemExit(3)

        # 4. Recovery sanity ("Paris")
        r_san2 = chat(args.port, args.model_name, "What is the capital of France? Answer in one word.", max_tokens=args.short_max_tokens, thinking=thinking)
        print(f"  SANITY_2: {r_san2['choices'][0]['message'].get('content')!r}", flush=True)
        print("PASS", flush=True)
    finally:
        p.terminate()
        try:
            p.wait(timeout=10)
        except Exception:
            p.kill()
        os.remove(dep_path)

if __name__ == "__main__":
    main()
