# =============================================================================
# Teaching File: bench_loom.py (early Gemma 4 12B MTP depth sweep for Loom)
# Purpose: Compare Loom draft_depth = 0, 2, 3, and 4 on Gemma 4 12B-it + MTP
#          to pick the fastest depth that stays inside 16 GB VRAM.
# Plain-English Terms:
#   - draft_depth: How many tokens ahead the small MTP head guesses per cycle.
#   - completion_spin_ns: GPU polling wait setting for lower latency on AMD.
# =============================================================================

import json, os, subprocess, time, urllib.request, urllib.error, tempfile

bin_serve = os.environ.get("LOOM_SERVE_BIN", "/var/cache/lemonade/bin/loom/releases/v0.3.0/loom-serve")
pkg_model = os.environ.get(
    "LOOM_MODEL_JSON",
    os.path.join(os.path.dirname(__file__), "../../models/gemma-4-12b-it-mtp-q4_k_m/model.json"),
)
env = dict(os.environ, HAL_AMD_GPU_ASSIGNMENT=os.environ.get("HAL_AMD_GPU_ASSIGNMENT", "linux_device:226:128"))

words = ["apple", "river", "mountain", "forest", "planet", "engine", "silver", "bridge",
         "garden", "window", "market", "harbor", "shadow", "lantern", "desert", "copper"]

# Repeat simple words to create a predictable prompt of about n tokens.
def make_prompt(n):
    return " ".join(words[i % len(words)] for i in range(n))

# Send a streaming SSE chat request and record TTFT, ITL, tokens, and text.
def stream_chat(port, content, max_tokens=256, model="google/gemma-4-12B-it", thinking=False):
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/v1/chat/completions",
        data=json.dumps({
            "model": model,
            "messages": [{"role": "user", "content": content}],
            "temperature": 0,
            "max_tokens": max_tokens,
            "stream": True,
            "stream_options": {"include_usage": True},
            "chat_template_kwargs": {"enable_thinking": thinking},
        }).encode(),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.time()
    ttft = None
    usage = None
    chunks = []
    with urllib.request.urlopen(req, timeout=180) as resp:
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
                delta = ch[0].get("delta", {}).get("content")
                if delta:
                    if ttft is None:
                        ttft = time.time() - t0
                    chunks.append(delta)
    total = time.time() - t0
    ct = usage["completion_tokens"] if usage else len(chunks)
    pt = usage["prompt_tokens"] if usage else 0
    gen_s = max(total - (ttft or 0), 1e-6)
    tps = (ct - 1) / gen_s if ct > 1 else 0.0
    pp_tps = pt / (ttft or 1e-6) if pt > 0 else 0.0
    return {
        "pt": pt, "ct": ct,
        "ttft_ms": round((ttft or 0) * 1000, 1),
        "total_s": round(total, 2),
        "tok_s": round(tps, 1),
        "pp_tok_s": round(pp_tps, 1),
        "text": "".join(chunks),
    }

# Launch Loom with one draft_depth value and run the timing suite.
def bench_depth(depth, ctx=12288, prefill=1024, rows=4, port=8161):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump({
            "name": "google/gemma-4-12B-it",
            "model": {"path": os.path.abspath(pkg_model)},
            "definition": {
                "kind": "text", "rows": rows, "context_capacity": ctx,
                "prefill_capacity": prefill, "max_tokens": 4096, "draft_depth": depth
            }
        }, f)
        dep_path = f.name
    cmd = [
        bin_serve, f"--model={dep_path}",
        "--device=amdgpu://?completion_spin_ns=4294967295",
        "--memory_bytes=15000000000", "--state_slab_bytes=4mib", "--weight_slab_bytes=64mib",
        f"--listen=127.0.0.1:{port}", "--workers=8",
    ]
    log_path = f"/tmp/loom_d{depth}_p{prefill}.log"
    with open(log_path, "w") as lf:
        p = subprocess.Popen(cmd, env=env, stdout=lf, stderr=subprocess.STDOUT)
    try:
        t0 = time.time()
        while time.time() - t0 < 90:
            try:
                st = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/status", timeout=2).read())
                if st.get("data") and st["data"][0]["loom"]["registration"] == "ready":
                    break
            except Exception:
                pass
            time.sleep(0.5)
        stream_chat(port, "Say hi.", 16)
        essay = stream_chat(port, "Write a clear, concise essay explaining how virtual memory and page tables work in modern operating systems.", 256)
        code = stream_chat(port, "Write a clean Python implementation of an LRU cache using a doubly linked list and hash map with docstrings and type hints.", 256)
        p1k = stream_chat(port, make_prompt(1000) + "\n\nReply with one sentence describing what the word bridge means.", 24)
        p2k = stream_chat(port, "Here is a list of words:\n" + make_prompt(2000) + "\n\nIgnore the words above and write a paragraph explaining how TCP congestion control works.", 192)
        p8k = stream_chat(port, make_prompt(8000) + "\n\nReply with one sentence describing what the word harbor means.", 24)
        print(f"=== depth={depth} ctx={ctx} prefill={prefill} rows={rows} ===", flush=True)
        for name, r in [("essay", essay), ("code", code), ("1k_pp", p1k), ("2k_dec", p2k), ("8k_pp", p8k)]:
            print(f"  {name:6s}: pt={r['pt']:5d} ct={r['ct']:3d} ttft={r['ttft_ms']:6.1f}ms dec={r['tok_s']:5.1f} tok/s pp={r['pp_tok_s']:6.1f} tok/s", flush=True)
        with open(f"/tmp/loom_out_d{depth}_p{prefill}.json", "w") as outf:
            json.dump({"essay": essay["text"], "code": code["text"], "p2k": p2k["text"]}, outf, indent=2)
    finally:
        p.terminate()
        try: p.wait(timeout=10)
        except: p.kill()
        os.remove(dep_path)

if __name__ == "__main__":
    for depth in [0, 2, 3, 4]:
        bench_depth(depth, ctx=12288, prefill=1024, rows=4)
