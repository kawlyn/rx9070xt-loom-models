#!/usr/bin/env python3
"""Run full canonical verification suite on a model (+ optional speculative drafter):
  1. Greedy token parity check (Base vs. Speculative)
  2. Canonical 18-case Usability Suite (8 JSON/Tools + 10 IFEval + think-leak)
  3. Canonical 6-case NIAH Suite (8K + near-max ctx x 10%/50%/90%)
  4. Saves structured report JSON
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request

# Ensure 127.0.0.1 requests bypass any proxy env vars
for _k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "all_proxy", "ALL_PROXY"):
    os.environ.pop(_k, None)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPTS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", "scripts"))
sys.path.insert(0, SCRIPT_DIR)
sys.path.insert(0, SCRIPTS_DIR)

import bench_cross_isa as bci
import usability_suite
import niah_suite

PARITY_PROMPTS = [
    "Explain the difference between a mutex and a semaphore in three concise bullet points.",
    "Write a Python function `is_prime(n: int) -> bool` with type hints and handle edge cases.",
    "Return a JSON object with keys `city`, `country`, and `continent` for Tokyo. Output raw JSON only.",
]


def query_greedy(port, prompt, max_tokens=160, thinking=False):
    body = {
        "model": "local",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.0,
        "seed": 42,
        "max_tokens": max_tokens,
    }
    if thinking is not None:
        body["chat_template_kwargs"] = {"enable_thinking": thinking}
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        d = json.loads(resp.read())
    msg = d["choices"][0]["message"]
    return (msg.get("content") or "").strip(), d.get("timings")


def start_server(cmd, env, log_path, port, timeout=180):
    lf = open(log_path, "w")
    proc = subprocess.Popen(cmd, env=env, stdout=lf, stderr=subprocess.STDOUT)
    ok, load_s = bci.wait_server_ready(port, proc, timeout=timeout)
    if not ok:
        proc.terminate()
        lf.close()
        tail = open(log_path).read()[-600:]
        raise RuntimeError(f"Server failed to start ({load_s}s): {tail}")
    return proc, lf, load_s


def stop_server(proc, lf):
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
    if not lf.closed:
        lf.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--node", default="gibson-9070xt")
    ap.add_argument("--backend", default="rocm")
    ap.add_argument("--model", required=True)
    ap.add_argument("--model-path", required=True)
    ap.add_argument("--draft-path", default=None)
    ap.add_argument("--ctx", type=int, default=32768)
    ap.add_argument("--port", type=int, default=18095)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    nodes = bci.load_json("nodes.json")["nodes"]
    roster = bci.load_json("roster.json")["models"]
    node_cfg = nodes[args.node]
    model_cfg = roster[args.model]
    backend_cfg = node_cfg["backends"][args.backend]
    env = bci.build_env(backend_cfg)
    bin_path = bci.resolve_bin(backend_cfg["llama_server"])
    thinking = model_cfg.get("thinking")

    class DummyArgs:
        model_path = args.model_path
        draft_path = args.draft_path
        ctx = args.ctx
        kv_quant = None
        spec_type = None
        spec_draft_n_max = None
        quant = model_cfg.get("default_quant")

    report = {
        "model": args.model,
        "node": args.node,
        "backend": args.backend,
        "ctx": args.ctx,
        "drafter": model_cfg.get("drafter_name") if args.draft_path else "none",
    }

    # 1. Base greedy outputs (for parity comparison if draft_path is given)
    base_outputs = []
    if args.draft_path:
        print("=== [1/3] Base Greedy Outputs (for parity check) ===", flush=True)
        cmd_base = bci.build_server_cmd(bin_path, backend_cfg, node_cfg, model_cfg, DummyArgs, args.port, use_drafter=False)
        proc, lf, load_s = start_server(cmd_base, env, "/tmp/verify_base.log", args.port)
        try:
            for i, pr in enumerate(PARITY_PROMPTS):
                txt, _ = query_greedy(args.port, pr, thinking=thinking)
                base_outputs.append(txt)
                print(f"  base[{i}] len={len(txt)}: {txt[:70]!r}", flush=True)
        finally:
            stop_server(proc, lf)

    # 2. Speculative (or base if no draft) server: Parity + 18-case Usability + 6-case NIAH
    print("=== [2/3] Speculative Server: Parity + 18-case Usability + 6-case NIAH ===", flush=True)
    cmd_spec = bci.build_server_cmd(bin_path, backend_cfg, node_cfg, model_cfg, DummyArgs, args.port, use_drafter=bool(args.draft_path))
    proc, lf, load_s = start_server(cmd_spec, env, "/tmp/verify_spec.log", args.port)
    try:
        if args.draft_path:
            parity_cases = []
            exact_matches = 0
            for i, pr in enumerate(PARITY_PROMPTS):
                txt, tim = query_greedy(args.port, pr, thinking=thinking)
                match = (txt == base_outputs[i])
                if match:
                    exact_matches += 1
                parity_cases.append({"prompt_idx": i, "exact_match": match, "base_len": len(base_outputs[i]), "spec_len": len(txt)})
                print(f"  parity[{i}] exact={match} (base={len(base_outputs[i])} spec={len(txt)})", flush=True)
            report["parity"] = {"exact_matches": exact_matches, "total": len(PARITY_PROMPTS), "cases": parity_cases}

        print("--- Running 18-case Usability Suite ---", flush=True)
        u = usability_suite.run_usability(args.port, "local", thinking=thinking)
        print(f"  USABILITY: {u['passed']}/{u['total']} (JSON/Tool={u['json_tool']}, IFEval={u['ifeval']}, think_leaks={u['think_leaks']})", flush=True)
        for c in u["cases"]:
            if not c["pass"]:
                print(f"    FAIL {c['name']}: {c['detail']}", flush=True)
        report["usability"] = u

        print(f"--- Running NIAH Suite (max_ctx={args.ctx}) ---", flush=True)
        n = niah_suite.run_niah(args.port, "local", max_ctx=args.ctx, thinking=thinking)
        print(f"  NIAH: {n['passed']}/{n['total']} across lengths={n['lengths']}", flush=True)
        for g in n["grid"]:
            print(f"    ctx={g['ctx']} depth={g['depth']} pt={g['pt']} pass={g['pass']} ms={g['total_ms']} reply={g['reply']!r}", flush=True)
        report["niah"] = n
    finally:
        stop_server(proc, lf)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w") as f:
        json.dump(report, f, indent=2)
    print(f"[saved] {args.out}", flush=True)


if __name__ == "__main__":
    main()
