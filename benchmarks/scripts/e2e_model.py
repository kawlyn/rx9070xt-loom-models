#!/usr/bin/env python3
# =============================================================================
# Teaching File: e2e_model.py (End-to-End Lemonade Server test)
# Purpose: Verify a deployed model works through Lemonade's HTTP API
#          (http://127.0.0.1:13305/v1/chat/completions) across 6 checks:
#   1. Cold non-streaming chat ("Paris")
#   2. Streaming SSE chat (TTFT and live tok/s)
#   3. Thinking/reasoning mode (when supported)
#   4. Structured tool call (get_weather)
#   5. Multi-turn memory ("teal")
#   6. Server statistics endpoint (/v1/stats)
# =============================================================================

"""Reusable Lemonade Server E2E verification script (chat, stream, thinking, tool call, multi-turn)."""
import argparse
import json
import time
import urllib.request

URL = "http://127.0.0.1:13305/v1/chat/completions"

# Helper function to send a JSON HTTP POST request and measure elapsed time.
def post(body):
    req = urllib.request.Request(
        URL,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.time()
    r = json.loads(urllib.request.urlopen(req, timeout=240).read())
    return r, round(time.time() - t0, 2)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--thinking-mode", choices=["toggle", "always", "none"], default="toggle")
    ap.add_argument("--short-max-tokens", type=int, default=64)
    ap.add_argument("--stream-max-tokens", type=int, default=160)
    ap.add_argument("--think-max-tokens", type=int, default=512)
    ap.add_argument("--tool-max-tokens", type=int, default=256)
    args = ap.parse_args()

    def kw(think_bool):
        if args.thinking_mode == "toggle":
            return {"chat_template_kwargs": {"enable_thinking": think_bool}}
        return {}

    # 1. Cold chat
    b1 = {
        "model": args.model,
        "messages": [{"role": "user", "content": "What is the capital of France? Answer in one word."}],
        "temperature": 0,
        "max_tokens": args.short_max_tokens,
    }
    b1.update(kw(False))
    r1, dt1 = post(b1)
    m1 = r1["choices"][0]["message"]
    print("1. CHAT (cold):", dt1, "s -> content=", repr(m1.get("content")), "reasoning_len=", len(m1.get("reasoning_content") or ""), "model=", r1["model"], "usage=", r1.get("usage"))

    # 2. Streaming SSE chat
    b2 = {
        "model": args.model,
        "messages": [{"role": "user", "content": "Explain how DNS resolution works in 3 crisp sentences."}],
        "temperature": 0,
        "max_tokens": args.stream_max_tokens,
        "stream": True,
        "stream_options": {"include_usage": True},
    }
    b2.update(kw(False))
    req = urllib.request.Request(URL, data=json.dumps(b2).encode(), headers={"Content-Type": "application/json"})
    t0 = time.time()
    ttft = None
    first_any = None
    text = []
    rtext = []
    usage = None
    with urllib.request.urlopen(req, timeout=240) as resp:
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
                delta = ch[0].get("delta", {})
                if delta.get("reasoning_content"):
                    if first_any is None:
                        first_any = time.time() - t0
                    rtext.append(delta["reasoning_content"])
                if delta.get("content"):
                    if first_any is None:
                        first_any = time.time() - t0
                    if ttft is None:
                        ttft = time.time() - t0
                    text.append(delta["content"])
    total = time.time() - t0
    eff = first_any if first_any is not None else (ttft or 0.0)
    ct = usage["completion_tokens"] if usage else (len(text) + len(rtext))
    tps = (ct - 1) / max(total - eff, 1e-6) if ct > 1 else 0.0
    print(f"2. STREAM: ttft={eff*1000:.1f}ms total={total:.2f}s ct={ct} tok/s={tps:.1f} rlen={len(''.join(rtext))} -> {''.join(text)[:180]!r}")

    # 3. Thinking / reasoning
    if args.thinking_mode != "none":
        b3 = {
            "model": args.model,
            "messages": [{"role": "user", "content": "How many r letters are in strawberry? Answer concisely."}],
            "temperature": 0,
            "max_tokens": args.think_max_tokens,
        }
        b3.update(kw(True))
        r3, dt3 = post(b3)
        m3 = r3["choices"][0]["message"]
        rc3 = m3.get("reasoning_content") or ""
        print("3. THINKING:", dt3, "s -> reasoning_len=", len(rc3), "content=", repr((m3.get("content") or "")[:180]), "finish=", r3["choices"][0].get("finish_reason"))
    else:
        print("3. THINKING: SKIP (thinking_mode=none)")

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
    b4 = {
        "model": args.model,
        "messages": [{"role": "user", "content": "What is the weather in Winnipeg in celsius?"}],
        "tools": tools,
        "temperature": 0,
        "max_tokens": args.tool_max_tokens,
    }
    b4.update(kw(False))
    r4, dt4 = post(b4)
    m4 = r4["choices"][0]["message"]
    print("4. TOOL_CALL:", dt4, "s -> tool_calls=", json.dumps(m4.get("tool_calls")), "content=", repr(m4.get("content")))

    # 5. Multi-turn follow-up
    b5 = {
        "model": args.model,
        "messages": [
            {"role": "user", "content": "My favorite color is teal."},
            {"role": "assistant", "content": "Got it, teal is a great color!"},
            {"role": "user", "content": "What is my favorite color? One word."},
        ],
        "temperature": 0,
        "max_tokens": args.short_max_tokens,
    }
    b5.update(kw(False))
    r5, dt5 = post(b5)
    m5 = r5["choices"][0]["message"]
    print("5. MULTI_TURN:", dt5, "s ->", repr(m5.get("content")), "reasoning_len=", len(m5.get("reasoning_content") or ""))

    # 6. /v1/stats
    stats = json.loads(urllib.request.urlopen("http://127.0.0.1:13305/v1/stats", timeout=5).read())
    print("6. STATS:", json.dumps(stats))

if __name__ == "__main__":
    main()
