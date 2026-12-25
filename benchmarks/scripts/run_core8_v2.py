#!/usr/bin/env python3
# =============================================================================
# Teaching File: run_core8_v2.py
# Purpose: Run bench_v2.py across all Core 8 models (Loom + llama.cpp), merge
#          the new v2 metrics into each model's results.json, update each
#          BENCHMARKS.md report, and regenerate the README SVG decode chart.
# Plain-English Terms:
#   - Manifest (CORE8 list): A table of settings for each model to test.
#   - Merge: Add new v2 keys while keeping older v1 benchmark numbers intact.
#   - --only: Optional filter to run just one or a few models (example: --only 07).
# =============================================================================

"""Run the Unified v2 benchmark suite across all 8 Core models and update results.json + BENCHMARKS.md."""
import argparse
import json
import os
import pathlib
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import ppl_probe  # noqa: E402
import render_readme_chart  # noqa: E402

EXTRA_DIR = os.environ.get("LEMONADE_EXTRA_MODELS_DIR", "/var/tmp/lemonade-extra-models")

CORE8 = [
    {
        "slot": "01",
        "key": "gpt-oss-20b",
        "label": "gpt-oss-20b (`Q4_K_M`)",
        "snap": "models--local--gpt-oss-20b-q4_k_m-loom",
        "model_id": "openai/gpt-oss-20b",
        "ctx": 38912, "rows": 4, "pf": 1024, "depth": None,
        "thinking": "omit", "reasoning_effort": "low",
        "gguf": "gpt-oss-20b-Q4_K_M.gguf", "draft_gguf": None,
        "bench_dir": "gpt-oss-20b",
    },
    {
        "slot": "02",
        "key": "gemma-4-12b-it-mtp",
        "label": "Gemma 4 12B MTP (`d=3`)",
        "snap": "models--local--gemma-4-12B-it-mtp-loom",
        "model_id": "google/gemma-4-12B-it",
        "ctx": 12288, "rows": 4, "pf": 1024, "depth": 3,
        "thinking": "false", "reasoning_effort": None,
        "gguf": "gemma-4-12b-it-Q4_K_M.gguf", "draft_gguf": "mtp-gemma-4-12b-it.gguf",
        "bench_dir": "gemma-4-12b-it-mtp",
    },
    {
        "slot": "03",
        "key": "ministral-3-14b",
        "label": "Ministral 3 14B (`Q4_K_M`)",
        "snap": "models--local--ministral-3-14b-q4_k_m-loom",
        "model_id": "mistralai/Ministral-3-14B-Instruct-2512",
        "ctx": 32768, "rows": 4, "pf": 1024, "depth": None,
        "thinking": "omit", "reasoning_effort": None,
        "gguf": "Ministral-3-14B-Instruct-2512-Q4_K_M.gguf", "draft_gguf": None,
        "bench_dir": "ministral-3-14b",
    },
    {
        "slot": "04",
        "key": "hermes-4-14b",
        "label": "Hermes 4 14B (`Q4_K_M`)",
        "snap": "models--local--hermes-4-14b-q4_k_m-loom",
        "model_id": "NousResearch/Hermes-4-14B",
        "ctx": 27648, "rows": 4, "pf": 1024, "depth": None,
        "thinking": "omit", "reasoning_effort": None,
        "gguf": "NousResearch_Hermes-4-14B-Q4_K_M.gguf", "draft_gguf": None,
        "bench_dir": "hermes-4-14b",
    },
    {
        "slot": "05",
        "key": "qwen3.5-9b",
        "label": "Qwen3.5 9B (`Q6_K`)",
        "snap": "models--local--qwen3.5-9b-q6_k-loom",
        "model_id": "Qwen/Qwen3.5-9B",
        "ctx": 65536, "rows": 4, "pf": 1024, "depth": None,
        "thinking": "false", "reasoning_effort": None,
        "gguf": "Qwen3.5-9B-Q6_K.gguf", "draft_gguf": None,
        "bench_dir": "qwen3.5-9b",
    },
    {
        "slot": "06",
        "key": "gemma-4-e4b-it-mtp",
        "label": "Gemma 4 E4B MTP + Vision (`d=3`)",
        "snap": "models--local--gemma-4-e4b-it-mtp-q4_k_m-loom",
        "model_id": "google/gemma-4-E4B-it",
        "ctx": 32768, "rows": 4, "pf": 1024, "depth": 3,
        "thinking": "false", "reasoning_effort": None,
        "gguf": "gemma-4-E4B-it-Q4_K_M.gguf", "draft_gguf": "mtp-gemma-4-E4B-it.gguf",
        "bench_dir": "gemma-4-e4b-it-mtp",
    },
    {
        "slot": "07",
        "key": "qwen3.5-4b",
        "label": "Qwen3.5 4B (`Q8_0`)",
        "snap": "models--local--qwen3.5-4b-q8_0-loom",
        "model_id": "Qwen/Qwen3.5-4B",
        "ctx": 65536, "rows": 4, "pf": 1024, "depth": None,
        "thinking": "false", "reasoning_effort": None,
        "gguf": "Qwen3.5-4B-Q8_0.gguf", "draft_gguf": None,
        "bench_dir": "qwen3.5-4b-q8_0",
    },
    {
        "slot": "08",
        "key": "mellum2.1-instruct",
        "label": "Mellum2.1 Instruct (`MXFP4_MOE`, `d=3`)",
        "snap": "models--local--mellum2.1-12b-a2.5b-instruct-mxfp4-mtp-loom",
        "model_id": "JetBrains/Mellum2.1-12B-A2.5B-Instruct",
        "ctx": 65536, "rows": 4, "pf": 1024, "depth": 3,
        "thinking": "omit", "reasoning_effort": None,
        "gguf": "Mellum2.1-12B-A2.5B-Instruct-MTP-MXFP4_MOE.gguf", "draft_gguf": None,
        "bench_dir": "mellum2.1-12b-a2.5b-instruct",
    },
]


# Replace or add the v2 summary table inside the model's BENCHMARKS.md.
def _append_v2_md(md_path: pathlib.Path, lo_v2: dict, ll_v2: dict):
    marker = "## v2 Serving, Integrity & Efficiency"
    text = md_path.read_text() if md_path.exists() else ""
    if marker in text:
        text = text.split(marker)[0].rstrip() + "\n"
    itl = lo_v2.get("itl_summary") or {}
    ll_itl = ll_v2.get("itl_summary") or {}
    conc = lo_v2.get("concurrency") or {}
    ll_conc = ll_v2.get("concurrency") or {}
    pc = lo_v2.get("prefix_cache") or {}
    ll_pc = ll_v2.get("prefix_cache") or {}
    niah = lo_v2.get("niah") or {}
    pw = lo_v2.get("power") or {}
    ll_pw = ll_v2.get("power") or {}
    ppl = lo_v2.get("ppl") or {}
    ll_ppl = ll_v2.get("ppl") or {}
    us = lo_v2.get("usability") or {}

    lines = [
        "",
        marker,
        "",
        "| Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` |",
        "| :--- | :--- | :--- |",
        f"| **ITL (p50 / p95 / p99 ms)** | {itl.get('p50_ms')} / {itl.get('p95_ms')} / {itl.get('p99_ms')} | {ll_itl.get('p50_ms')} / {ll_itl.get('p95_ms')} / {ll_itl.get('p99_ms')} |",
        f"| **Concurrency `N=1` agg / user** | {(conc.get('1') or {}).get('agg_tok_s')} / {(conc.get('1') or {}).get('per_user_tok_s')} tok/s | {(ll_conc.get('1') or {}).get('agg_tok_s')} / {(ll_conc.get('1') or {}).get('per_user_tok_s')} tok/s |",
        f"| **Concurrency `N=2` agg / user** | {(conc.get('2') or {}).get('agg_tok_s')} / {(conc.get('2') or {}).get('per_user_tok_s')} tok/s (`eff={(conc.get('2') or {}).get('scaling_eff')}`) | {(ll_conc.get('2') or {}).get('agg_tok_s')} / {(ll_conc.get('2') or {}).get('per_user_tok_s')} tok/s (`eff={(ll_conc.get('2') or {}).get('scaling_eff')}`) |",
        f"| **Concurrency `N=4` agg / user** | {(conc.get('4') or {}).get('agg_tok_s')} / {(conc.get('4') or {}).get('per_user_tok_s')} tok/s (`eff={(conc.get('4') or {}).get('scaling_eff')}`) | {(ll_conc.get('4') or {}).get('agg_tok_s')} / {(ll_conc.get('4') or {}).get('per_user_tok_s')} tok/s (`eff={(ll_conc.get('4') or {}).get('scaling_eff')}`) |",
        f"| **8K Prefix Cache (Cold → Warm TTFT)** | {pc.get('cold_ttft_ms')} → **{pc.get('warm_ttft_ms')} ms** (`{pc.get('speedup_x')}×`, cached=`{pc.get('cached_tokens_reported')}`) | {ll_pc.get('cold_ttft_ms')} → **{ll_pc.get('warm_ttft_ms')} ms** (`{ll_pc.get('speedup_x')}×`) |",
        f"| **Mini-NIAH (Passkey 2×3)** | **{niah.get('passed')}/{niah.get('total')}** (`lengths={niah.get('lengths')}`) | — |",
        f"| **Power (`tok/s/W` · `J/tok` · Avg W)** | **{pw.get('tok_per_watt')}** · {pw.get('j_per_tok')} · {pw.get('decode_avg_w')}W (peak {pw.get('decode_peak_w')}W) | {ll_pw.get('tok_per_watt')} · {ll_pw.get('j_per_tok')} · {ll_pw.get('decode_avg_w')}W |",
        f"| **Peak VRAM** | **{pw.get('peak_vram_gib')} GiB** / {pw.get('total_vram_gib')} GiB | {ll_pw.get('peak_vram_gib')} GiB / {ll_pw.get('total_vram_gib')} GiB |",
        f"| **PPL / Greedy Parity** | `{ppl.get('status')}` (greedy prefix match `{ppl.get('greedy_match_pct')}%`, exact `{ppl.get('greedy_exact')}`) | PPL `{ll_ppl.get('ppl')}` (`{ll_ppl.get('status')}`) |",
        f"| **Usability Smoke (18 prompts)** | **{us.get('passed')}/{us.get('total')}** (JSON/Tool `{us.get('json_tool')}`, IFEval `{us.get('ifeval')}`, think leaks `{us.get('think_leaks')}`) | — |",
        "",
    ]
    md_path.write_text(text + "\n".join(lines))


# Benchmark one Core model on both Loom and llama.cpp, then merge results.
def run_one(m, repo_root: pathlib.Path, log_dir: pathlib.Path, port: int):
    snap = pathlib.Path(EXTRA_DIR) / m["snap"] / "snapshots" / "local-v1"
    model_json = snap / "model.json"
    gguf_path = snap / "parameter" / m["gguf"]
    lo_out = log_dir / f"{m['key']}_loom_v2.json"
    ll_out = log_dir / f"{m['key']}_llama_v2.json"
    lo_log = log_dir / f"{m['key']}_loom_v2.log"
    ll_log = log_dir / f"{m['key']}_llama_v2.log"

    bench_py = os.path.join(HERE, "bench_v2.py")
    cmd_lo = [
        sys.executable, bench_py,
        "--backend", "loom",
        "--model-path", str(model_json),
        "--model-name", m["model_id"],
        "--ctx", str(m["ctx"]),
        "--rows", str(m["rows"]),
        "--prefill", str(m["pf"]),
        "--preset", "chat-16gb",
        "--thinking", m["thinking"],
        "--port", str(port),
        "--out", str(lo_out),
        "--log", str(lo_log),
    ]
    if m["depth"] is not None:
        cmd_lo += ["--draft-depth", str(m["depth"])]
    if m["reasoning_effort"] is not None:
        cmd_lo += ["--reasoning-effort", m["reasoning_effort"]]

    print(f"\n########## [{m['slot']}] {m['key']} (LOOM) ##########", flush=True)
    subprocess.run(cmd_lo, check=True)

    cmd_ll = [
        sys.executable, bench_py,
        "--backend", "llama",
        "--model-path", str(gguf_path),
        "--model-name", m["model_id"],
        "--ctx", str(m["ctx"]),
        "--rows", str(m["rows"]),
        "--prefill", str(m["pf"]),
        "--thinking", m["thinking"],
        "--skip-niah", "--skip-usability",
        "--port", str(port + 10),
        "--out", str(ll_out),
        "--log", str(ll_log),
    ]
    if m["draft_gguf"]:
        cmd_ll += ["--draft-gguf", str(snap / "parameter" / m["draft_gguf"])]
    if m["reasoning_effort"] is not None:
        cmd_ll += ["--reasoning-effort", m["reasoning_effort"]]

    print(f"\n########## [{m['slot']}] {m['key']} (LLAMA) ##########", flush=True)
    subprocess.run(cmd_ll, check=True)

    lo = json.loads(lo_out.read_text())
    ll = json.loads(ll_out.read_text())

    # Compute greedy continuation parity between Loom & llama.cpp
    lo_ppl = lo["v2"].get("ppl") or {}
    ll_ppl = ll["v2"].get("ppl") or {}
    pct, exact = ppl_probe.compute_greedy_match(lo_ppl.get("continuations"), ll_ppl.get("continuations"))
    lo_ppl["greedy_match_pct"] = pct
    lo_ppl["greedy_exact"] = exact
    lo_ppl.pop("continuations", None)
    ll_ppl.pop("continuations", None)
    lo["v2"]["ppl"] = lo_ppl
    ll["v2"]["ppl"] = ll_ppl

    # Merge into github/benchmarks/<bench_dir>/results.json while preserving existing v1 keys.
    bdir = repo_root / "benchmarks" / m["bench_dir"]
    bdir.mkdir(parents=True, exist_ok=True)
    res_path = bdir / "results.json"
    existing = json.loads(res_path.read_text()) if res_path.exists() else {}
    existing["model"] = m["model_id"]
    existing["ctx"] = m["ctx"]
    existing["rows"] = m["rows"]
    existing["prefill"] = m["pf"]
    if m["depth"] is not None:
        existing["depth"] = m["depth"]

    for side, fresh in (("loom", lo), ("llamacpp", ll)):
        slot_obj = existing.setdefault(side, {})
        # Preserve original v1 metrics and attach ITL (or populate if missing).
        metrics_dst = slot_obj.setdefault("metrics", {})
        for cname, cdata in fresh.get("metrics", {}).items():
            if cname in metrics_dst:
                metrics_dst[cname]["itl_ms"] = cdata.get("itl_ms")
            else:
                metrics_dst[cname] = cdata
        slot_obj["v2"] = fresh["v2"]
        if slot_obj.get("load_s") is None:
            slot_obj["load_s"] = fresh.get("load_s")

    res_path.write_text(json.dumps(existing, indent=2) + "\n")
    _append_v2_md(bdir / "BENCHMARKS.md", lo["v2"], ll["v2"])
    print(f"MERGED {res_path}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="", help="Comma-separated model keys or slots (e.g. 07 or qwen3.5-4b)")
    ap.add_argument("--log-dir", default="/tmp/bench_v2_logs")
    ap.add_argument("--port", type=int, default=8210)
    args = ap.parse_args()

    repo_root = pathlib.Path(__file__).resolve().parents[2]
    log_dir = pathlib.Path(args.log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)

    filt = set(x.strip() for x in args.only.split(",") if x.strip())
    targets = [m for m in CORE8 if not filt or m["slot"] in filt or m["key"] in filt]
    if not targets:
        raise SystemExit(f"No matching Core 8 targets for --only={args.only!r}")

    for m in targets:
        run_one(m, repo_root, log_dir, args.port)

    render_readme_chart.render(repo_root, repo_root / "docs" / "assets" / "core8-decode-speed.svg")


if __name__ == "__main__":
    main()
