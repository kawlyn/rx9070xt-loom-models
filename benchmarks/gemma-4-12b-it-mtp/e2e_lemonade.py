# =============================================================================
# Teaching File: e2e_lemonade.py (early Gemma 4 12B Lemonade smoke test)
# Purpose: Run 5 simple end-to-end tests against Lemonade Server:
#   1. Non-streaming chat   2. Streaming SSE chat   3. Thinking mode enabled
#   4. Tool calling         5. Multi-turn conversation memory
# Optional env vars: LEMONADE_URL, LEMONADE_MODEL.
# =============================================================================

import json, os, time, urllib.request

URL = os.environ.get("LEMONADE_URL", "http://127.0.0.1:13305/v1/chat/completions")
MODEL = os.environ.get("LEMONADE_MODEL", "Gemma-4-12B-it-MTP-Loom")

# Helper function to send a JSON HTTP POST request and measure elapsed time.
def post(body):
    req = urllib.request.Request(
        URL,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.time()
    r = json.loads(urllib.request.urlopen(req, timeout=180).read())
    return r, round(time.time() - t0, 2)

# 1. Standard non-streaming chat (thinking off)
r1, dt1 = post({
    "model": MODEL,
    "messages": [{"role": "user", "content": "What is the capital of France? Answer in one word."}],
    "temperature": 0,
    "max_tokens": 32,
    "chat_template_kwargs": {"enable_thinking": False},
})
print("1. CHAT (cold):", dt1, "s ->", repr(r1["choices"][0]["message"]["content"]), "model=", r1["model"], "usage=", r1.get("usage"))

# 2. Streaming SSE chat (thinking off) + live throughput
req = urllib.request.Request(
    URL,
    data=json.dumps({
        "model": MODEL,
        "messages": [{"role": "user", "content": "Explain how DNS resolution works in 3 crisp sentences."}],
        "temperature": 0,
        "max_tokens": 160,
        "stream": True,
        "stream_options": {"include_usage": True},
        "chat_template_kwargs": {"enable_thinking": False},
    }).encode(),
    headers={"Content-Type": "application/json"},
)
t0 = time.time()
ttft = None
text = []
usage = None
with urllib.request.urlopen(req, timeout=180) as resp:
    for raw in resp:
        line = raw.decode("utf-8", errors="ignore").strip()
        if not line.startswith("data: "):
            continue
        p = line[6:]
        if p == "[DONE]":
            break
        d = json.loads(p)
        if d.get("usage"):
            usage = d["usage"]
        ch = d.get("choices") or []
        if ch:
            delta = ch[0].get("delta", {}).get("content")
            if delta:
                if ttft is None:
                    ttft = time.time() - t0
                text.append(delta)
total = time.time() - t0
ct = usage["completion_tokens"] if usage else len(text)
tps = (ct - 1) / max(total - (ttft or 0), 1e-6) if ct > 1 else 0.0
print(f"2. STREAM: ttft={(ttft or 0)*1000:.1f}ms total={total:.2f}s ct={ct} tok/s={tps:.1f} -> {''.join(text)[:180]!r}")

# 3. Thinking enabled
r3, dt3 = post({
    "model": MODEL,
    "messages": [{"role": "user", "content": "How many r letters are in strawberry? Answer concisely."}],
    "temperature": 0,
    "max_tokens": 512,
    "chat_template_kwargs": {"enable_thinking": True},
})
m3 = r3["choices"][0]["message"]
print("3. THINKING:", dt3, "s -> reasoning_len=", len(m3.get("reasoning_content") or ""), "content=", repr((m3.get("content") or "")[:160]), "finish=", r3["choices"][0].get("finish_reason"))

# 4. Structured tool calling
tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get current weather for a city",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {"type": "string"},
                "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]},
            },
            "required": ["city"],
        },
    },
}]
r4, dt4 = post({
    "model": MODEL,
    "messages": [{"role": "user", "content": "What is the weather in Winnipeg in celsius?"}],
    "tools": tools,
    "temperature": 0,
    "max_tokens": 128,
    "chat_template_kwargs": {"enable_thinking": False},
})
m4 = r4["choices"][0]["message"]
print("4. TOOL_CALL:", dt4, "s -> tool_calls=", json.dumps(m4.get("tool_calls")), "content=", repr(m4.get("content")))

# 5. Multi-turn follow-up
r5, dt5 = post({
    "model": MODEL,
    "messages": [
        {"role": "user", "content": "My favorite color is teal."},
        {"role": "assistant", "content": "Got it, teal is a great color!"},
        {"role": "user", "content": "What is my favorite color? One word."},
    ],
    "temperature": 0,
    "max_tokens": 16,
    "chat_template_kwargs": {"enable_thinking": False},
})
print("5. MULTI_TURN:", dt5, "s ->", repr(r5["choices"][0]["message"]["content"]))
