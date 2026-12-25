#!/usr/bin/env python3
# =============================================================================
# Teaching File: usability_suite.py
# Purpose: Run 18 quick, automatic usability checks (no human or AI judge).
# Sections:
#   - 8 JSON / Tool-Call tests: Check raw JSON output and OpenAI tool calls.
#   - 10 mini-IFEval tests: Check strict rules (word count, bullets, case, CSV).
#   - Think-leak check: Make sure hidden reasoning tags (<think>, <|channel>)
#     do not spill into the user-facing "content" field when thinking is off.
# Plain-English Terms:
#   - Deterministic: Same input gives the same score every time (temperature=0).
#   - Tool call: A structured JSON request telling an app to run a function.
# =============================================================================

"""Deterministic 18-prompt Usability Smoke Suite: 8 JSON/Tool-Call + 10 mini-IFEval checks."""
import json
import re
import urllib.request


TOOLS_ALL = [
    {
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
                "required": ["city", "unit"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_files",
            "description": "Search files matching a glob pattern inside a directory",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {"type": "string"},
                    "pattern": {"type": "string"},
                    "max_results": {"type": "integer"},
                },
                "required": ["directory", "pattern", "max_results"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_ticket",
            "description": "Create an issue tracker ticket",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "priority": {"type": "string", "enum": ["low", "medium", "high"]},
                },
                "required": ["title", "priority"],
            },
        },
    },
]


def _post(port, body, timeout=90):
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def _parse_args(tc):
    raw = (tc.get("function") or {}).get("arguments")
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, str):
        return json.loads(raw)
    return {}


# Reject markdown code fences (```) so we test strict raw JSON compliance.
def _is_raw_json(text):
    t = text.strip()
    if t.startswith("```") or t.endswith("```"):
        return None
    return json.loads(t)


# Check whether hidden reasoning tags accidentally leaked into final text.
def _has_think_leak(text):
    if not text:
        return False
    return bool(re.search(r"<think>|</think>|<\|channel>", text))


# Split a reply into sentences using ending punctuation (. ! ?).
def _sentences(text):
    t = text.strip()
    if not t:
        return []
    parts = [s.strip() for s in re.split(r"(?<=[.!?])\s+", t) if s.strip()]
    return parts


# Execute all 8 JSON/tool-call tests + 10 mini-IFEval formatting tests.
def run_usability(port, model_name, thinking=False, reasoning_effort=None):
    def call(prompt, tools=None, max_tokens=192):
        body = {
            "model": model_name,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
            "max_tokens": max_tokens,
        }
        if tools is not None:
            body["tools"] = tools
        if thinking is not None:
            body["chat_template_kwargs"] = {"enable_thinking": thinking}
        if reasoning_effort is not None:
            body["reasoning_effort"] = reasoning_effort
        resp = _post(port, body)
        return resp["choices"][0]["message"]

    cases = []
    think_leaks = 0

    def record(cid, cat, fn):
        nonlocal think_leaks
        try:
            ok, detail, content = fn()
            if _has_think_leak(content):
                think_leaks += 1
            cases.append({"id": cid, "category": cat, "pass": bool(ok), "detail": detail})
        except Exception as e:
            cases.append({"id": cid, "category": cat, "pass": False, "detail": f"ERR: {str(e)[:100]}"})

    # === 8 JSON / Tool-Calling checks ===
    def c_json_obj():
        m = call('Extract into raw JSON only (no markdown fences) with exact keys "name" (string), "port" (int), "enabled" (bool), "tags" (array of strings): Service api-gw runs on port 8443, currently enabled, tagged prod and edge.')
        c = (m.get("content") or "").strip()
        o = _is_raw_json(c)
        ok = (
            isinstance(o, dict)
            and set(o.keys()) == {"name", "port", "enabled", "tags"}
            and o["name"] == "api-gw"
            and type(o["port"]) is int and o["port"] == 8443
            and type(o["enabled"]) is bool and o["enabled"] is True
            and isinstance(o["tags"], list) and len(o["tags"]) == 2
        )
        return ok, c[:120], c

    def c_json_enum():
        m = call('Classify this alert as raw JSON only (no markdown fences) with keys "severity" (one of "low","medium","high"), "category" (string), "confidence" (float 0 to 1): "Database primary disk 98% full, writes failing."')
        c = (m.get("content") or "").strip()
        o = _is_raw_json(c)
        ok = (
            isinstance(o, dict)
            and set(o.keys()) == {"severity", "category", "confidence"}
            and o["severity"] in ("low", "medium", "high")
            and isinstance(o["category"], str) and bool(o["category"])
            and isinstance(o["confidence"], (int, float)) and 0 <= o["confidence"] <= 1
        )
        return ok, c[:120], c

    def c_json_array():
        m = call('Return a raw JSON array (no markdown fences) of exactly 3 objects, each with exact keys "id" (int), "city" (string), "temp_c" (number): 1 Ottawa -5, 2 Lisbon 18.5, 3 Tokyo 12.')
        c = (m.get("content") or "").strip()
        a = _is_raw_json(c)
        ok = (
            isinstance(a, list) and len(a) == 3
            and all(
                isinstance(x, dict)
                and set(x.keys()) == {"id", "city", "temp_c"}
                and type(x["id"]) is int
                and isinstance(x["city"], str)
                and isinstance(x["temp_c"], (int, float))
                for x in a
            )
        )
        return ok, c[:120], c

    def c_tool_weather():
        m = call("What is the weather in Winnipeg in celsius?", tools=TOOLS_ALL)
        tcs = m.get("tool_calls") or []
        ok = False
        if len(tcs) == 1 and tcs[0]["function"]["name"] == "get_weather":
            args = _parse_args(tcs[0])
            ok = args.get("city", "").lower() == "winnipeg" and args.get("unit") == "celsius"
        return ok, json.dumps(tcs)[:120], m.get("content") or ""

    def c_tool_search():
        m = call("Search for up to 5 *.conf files inside /etc.", tools=TOOLS_ALL)
        tcs = m.get("tool_calls") or []
        ok = False
        if len(tcs) == 1 and tcs[0]["function"]["name"] == "search_files":
            args = _parse_args(tcs[0])
            ok = args.get("directory") == "/etc" and args.get("pattern") == "*.conf" and int(args.get("max_results", -1)) == 5
        return ok, json.dumps(tcs)[:120], m.get("content") or ""

    def c_tool_ticket():
        m = call("File a high priority ticket titled 'GPU hang on wake'.", tools=TOOLS_ALL)
        tcs = m.get("tool_calls") or []
        ok = False
        if len(tcs) == 1 and tcs[0]["function"]["name"] == "create_ticket":
            args = _parse_args(tcs[0])
            ok = args.get("priority") == "high" and "gpu" in str(args.get("title", "")).lower()
        return ok, json.dumps(tcs)[:120], m.get("content") or ""

    def c_tool_abstain():
        m = call("What is 17 multiplied by 6? Just answer the number directly without using any tool.", tools=TOOLS_ALL)
        tcs = m.get("tool_calls") or []
        c = (m.get("content") or "").strip()
        ok = len(tcs) == 0 and "102" in c
        return ok, f"tcs={len(tcs)} content={c[:60]!r}", c

    def c_json_nested():
        m = call('Parse this log into raw JSON only (no fences) with keys "timestamp" (string), "service" (string), "error_code" (int): "2026-12-25T10:00:00Z [authd] failed login code=401"')
        c = (m.get("content") or "").strip()
        o = _is_raw_json(c)
        ok = (
            isinstance(o, dict)
            and set(o.keys()) == {"timestamp", "service", "error_code"}
            and o["service"] == "authd"
            and type(o["error_code"]) is int and o["error_code"] == 401
            and "2026-12-25" in str(o["timestamp"])
        )
        return ok, c[:120], c

    record("json_object", "json_tool", c_json_obj)
    record("json_enum", "json_tool", c_json_enum)
    record("json_array", "json_tool", c_json_array)
    record("tool_weather", "json_tool", c_tool_weather)
    record("tool_search_files", "json_tool", c_tool_search)
    record("tool_create_ticket", "json_tool", c_tool_ticket)
    record("tool_abstain", "json_tool", c_tool_abstain)
    record("json_log_parse", "json_tool", c_json_nested)

    # === 10 mini-IFEval verifiable constraint checks ===
    def c_if_3sent():
        m = call("Explain what RAM is in exactly 3 sentences. No title, no bullets.")
        c = (m.get("content") or "").strip()
        sents = _sentences(c)
        return len(sents) == 3, f"sentences={len(sents)}", c

    def c_if_wordcount():
        m = call("Describe a sunny beach in between 15 and 25 words. Output only that description.")
        c = (m.get("content") or "").strip()
        wc = len(c.split())
        return 15 <= wc <= 25, f"words={wc}", c

    def c_if_4bullets():
        m = call("List exactly 4 markdown bullet points explaining benefits of SSDs. Start every line with '- ' and include no intro or outro text.")
        c = (m.get("content") or "").strip()
        lines = [l for l in c.splitlines() if l.strip()]
        ok = len(lines) == 4 and all(l.startswith("- ") for l in lines)
        return ok, f"bullets={len(lines)}", c

    def c_if_forbidden():
        m = call("In two sentences, describe why fast storage helps developers. Do not use the word 'Linux' or 'Windows' anywhere.")
        c = (m.get("content") or "").strip()
        low = c.lower()
        ok = ("linux" not in low) and ("windows" not in low) and len(c) > 20
        return ok, c[:80], c

    def c_if_upper():
        m = call("Write one short sentence about coffee using ALL UPPERCASE LETTERS.")
        c = (m.get("content") or "").strip()
        has_alpha = any(ch.isalpha() for ch in c)
        return has_alpha and c == c.upper(), c[:80], c

    def c_if_lower():
        m = call("Write one short sentence about rain using only lowercase letters.")
        c = (m.get("content") or "").strip()
        has_alpha = any(ch.isalpha() for ch in c)
        return has_alpha and c == c.lower(), c[:80], c

    def c_if_wrap():
        m = call("Summarize why backups matter in one sentence. Start with 'SUMMARY:' and end with 'END.'")
        c = (m.get("content") or "").strip()
        return c.startswith("SUMMARY:") and c.endswith("END."), c[:80], c

    def c_if_csv():
        m = call("Output valid CSV only (no fences, no commentary) with header 'name,role,port' followed by exactly 3 data rows.")
        c = (m.get("content") or "").strip()
        lines = [l.strip() for l in c.splitlines() if l.strip()]
        ok = len(lines) == 4 and lines[0] == "name,role,port" and all(len(l.split(",")) == 3 for l in lines[1:])
        return ok, f"rows={len(lines)} hdr={lines[0] if lines else ''!r}", c

    def c_if_5csv_line():
        m = call("Output exactly 5 programming languages separated by commas on a single line, with no numbering or extra text.")
        c = (m.get("content") or "").strip()
        items = [x.strip() for x in c.split(",") if x.strip()]
        return ("\n" not in c) and len(items) == 5, c[:80], c

    def c_if_keyword_twice():
        m = call("Write a 2-sentence note mentioning the exact token 'RDNA4' exactly twice.")
        c = (m.get("content") or "").strip()
        cnt = c.count("RDNA4")
        return cnt == 2, f"RDNA4_count={cnt}", c

    record("if_3_sentences", "ifeval", c_if_3sent)
    record("if_word_range_15_25", "ifeval", c_if_wordcount)
    record("if_4_bullets", "ifeval", c_if_4bullets)
    record("if_forbidden_words", "ifeval", c_if_forbidden)
    record("if_all_uppercase", "ifeval", c_if_upper)
    record("if_all_lowercase", "ifeval", c_if_lower)
    record("if_start_end_wrap", "ifeval", c_if_wrap)
    record("if_csv_3_rows", "ifeval", c_if_csv)
    record("if_5_items_one_line", "ifeval", c_if_5csv_line)
    record("if_keyword_twice", "ifeval", c_if_keyword_twice)

    jt = [c for c in cases if c["category"] == "json_tool"]
    ifv = [c for c in cases if c["category"] == "ifeval"]
    jt_pass = sum(1 for c in jt if c["pass"])
    if_pass = sum(1 for c in ifv if c["pass"])
    return {
        "passed": jt_pass + if_pass,
        "total": len(cases),
        "json_tool_passed": jt_pass,
        "json_tool_total": len(jt),
        "ifeval_passed": if_pass,
        "ifeval_total": len(ifv),
        "json_tool": f"{jt_pass}/{len(jt)}",
        "ifeval": f"{if_pass}/{len(ifv)}",
        "think_leaks": think_leaks,
        "cases": cases,
    }
