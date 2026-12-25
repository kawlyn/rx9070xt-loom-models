# =============================================================================
# Teaching File: bench_llama.py (early Gemma 4 12B MTP sweep for llama.cpp)
# Purpose: Test llama.cpp ROCm with draft-MTP sizes n_max = 0, 3, and 4 to
#          compare speculative decoding acceptance rates and tok/s speed.
# Plain-English Terms:
#   - n_max: Maximum number of draft tokens proposed ahead per step (0 = off).
#   - acc (acceptance rate): Share of guessed draft tokens kept by the main model.
# Environment variables: MODEL_GGUF and DRAFT_GGUF must point to local files.
# =============================================================================

import json, os, subprocess, time, urllib.request

llama_bin = os.environ.get("LLAMA_SERVER_BIN", "/var/cache/lemonade/bin/llamacpp/rocm-stable/llama-b12973/llama-server")
model_gguf = os.environ["MODEL_GGUF"]
draft_gguf = os.environ["DRAFT_GGUF"]
therock_paths_file = os.environ.get("THEROCK_RUNTIME_PATHS", "/var/cache/lemonade/bin/therock-wheels/gfx1201-10.2.0/runtime_paths.txt")
rocm_paths = [l.strip() for l in open(therock_paths_file) if l.strip()] if os.path.exists(therock_paths_file) else []
ld_path = ":".join(rocm_paths + [os.path.dirname(llama_bin)])
env = dict(os.environ, HIP_VISIBLE_DEVICES=os.environ.get("HIP_VISIBLE_DEVICES", "0"), LD_LIBRARY_PATH=ld_path)
port = int(os.environ.get("LLAMA_PORT", "8130"))

words = ["apple", "river", "mountain", "forest", "planet", "engine", "silver", "bridge",
         "garden", "window", "market", "harbor", "shadow", "lantern", "desert", "copper"]

# Repeat simple words to create a predictable prompt of about n tokens.
def make_prompt(n):
    return " ".join(words[i % len(words)] for i in range(n))

# Send a streaming SSE chat request and record TTFT, ITL, tokens, and text.
def stream_chat(content, max_tokens=256):
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/v1/chat/completions",
        data=json.dumps({
            "model": "gemma-4-12b-it",
            "messages": [{"role": "user", "content": content}],
            "temperature": 0,
            "max_tokens": max_tokens,
            "stream": True,
            "stream_options": {"include_usage": True},
            "chat_template_kwargs": {"enable_thinking": False},
        }).encode(),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.time()
    ttft = None
    usage = None
    timings = None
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
            if d.get("timings"):
                timings = d["timings"]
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
        "tok_s": round(tps, 1),
        "pp_tok_s": round(pp_tps, 1),
        "timings": timings,
        "text": "".join(chunks),
    }

if __name__ == "__main__":
    for n_max in [0, 3, 4]:
        args = [llama_bin, "-m", model_gguf, "-ngl", "999", "-fa", "on", "-c", "12288", "-np", "1", "--host", "127.0.0.1", "--port", str(port)]
        if n_max > 0:
            args += ["--model-draft", draft_gguf, "-ngld", "999", "--spec-type", "draft-mtp", "--spec-draft-n-max", str(n_max)]
        log_path = f"/tmp/llama_n{n_max}.log"
        with open(log_path, "w") as lf:
            p = subprocess.Popen(args, env=env, stdout=lf, stderr=subprocess.STDOUT)
        try:
            t0 = time.time()
            ok = False
            while time.time() - t0 < 120:
                if p.poll() is not None:
                    break
                try:
                    if urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2).status == 200:
                        ok = True
                        break
                except Exception:
                    pass
                time.sleep(0.5)
            if not ok:
                print(f"llama n_max={n_max} FAILED TO START", flush=True)
                continue
            stream_chat("Say hi.", 16)
            essay = stream_chat("Write a clear, concise essay explaining how virtual memory and page tables work in modern operating systems.", 256)
            code = stream_chat("Write a clean Python implementation of an LRU cache using a doubly linked list and hash map with docstrings and type hints.", 256)
            p1k = stream_chat(make_prompt(1000) + "\n\nReply with one sentence describing what the word bridge means.", 24)
            p2k = stream_chat("Here is a list of words:\n" + make_prompt(2000) + "\n\nIgnore the words above and write a paragraph explaining how TCP congestion control works.", 192)
            p8k = stream_chat(make_prompt(8000) + "\n\nReply with one sentence describing what the word harbor means.", 24)
            print(f"=== llama.cpp ROCm n_max={n_max} ===", flush=True)
            for name, r in [("essay", essay), ("code", code), ("1k_pp", p1k), ("2k_dec", p2k), ("8k_pp", p8k)]:
                tm = r.get("timings") or {}
                dn, da = tm.get("draft_n"), tm.get("draft_n_accepted")
                acc = f" acc={da}/{dn} ({100*da/dn:.0f}%)" if dn else ""
                print(f"  {name:6s}: pt={r['pt']:5d} ct={r['ct']:3d} ttft={r['ttft_ms']:6.1f}ms dec={r['tok_s']:5.1f} tok/s pp={r['pp_tok_s']:6.1f} tok/s{acc}", flush=True)
        finally:
            p.terminate()
            try: p.wait(timeout=10)
            except: p.kill()
