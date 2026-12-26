#!/usr/bin/env python3
# =============================================================================
# Teaching File: run_core8_v2.py
# Purpose: Run bench_v2.py end-to-end through Lemonade Server across all Core 8
#          models and all three runtimes (Loom, llama.cpp ROCm, llama.cpp
#          Vulkan), write fresh metrics into each results.json, update each
#          BENCHMARKS.md report, and regenerate the README SVG decode chart.
# Plain-English Terms:
#   - Manifest (CORE8 list): A table of settings and Lemonade model IDs.
#   - Harness: The server running the test (here Lemonade Server port 13305).
#   - --backends: Choose which runtimes to run (default: loom,llama,vulkan).
#   - --only: Optional filter to run just one or a few models by key.
# =============================================================================

"""Run the Unified v2 benchmark suite end-to-end through Lemonade Server."""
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

# Each entry maps a Core model to its exact registered Lemonade Server IDs.
CORE8 = [
    {
        "key": "gpt-oss-20b",
        "label": "gpt-oss-20b (`Q4_K_M`)",
        "model_id": "openai/gpt-oss-20b",
        "loom_model": "gpt-oss-20b-Q4_K_M-Loom",
        "gguf_model": "Core8-gpt-oss-20b-GGUF",
        "ctx": 38912, "rows": 4, "pf": 1024, "depth": None,
        "thinking": "omit", "reasoning_effort": "low",
        "bench_dir": "gpt-oss-20b",
    },
    {
        "key": "gemma-4-12b-it-mtp",
        "label": "Gemma 4 12B MTP (`d=3`)",
        "model_id": "google/gemma-4-12B-it",
        "loom_model": "Gemma-4-12B-it-MTP-Loom",
        "gguf_model": "Core8-Gemma-4-12B-it-MTP-GGUF",
        "ctx": 12288, "rows": 4, "pf": 1024, "depth": 3,
        "thinking": "false", "reasoning_effort": None,
        "bench_dir": "gemma-4-12b-it-mtp",
    },
    {
        "key": "ministral-3-14b",
        "label": "Ministral 3 14B (`Q4_K_M`)",
        "model_id": "mistralai/Ministral-3-14B-Instruct-2512",
        "loom_model": "Ministral-3-14B-Q4_K_M-Loom",
        "gguf_model": "Core8-Ministral-3-14B-GGUF",
        "ctx": 32768, "rows": 4, "pf": 1024, "depth": None,
        "thinking": "omit", "reasoning_effort": None,
        "bench_dir": "ministral-3-14b",
    },
    {
        "key": "hermes-4-14b",
        "label": "Hermes 4 14B (`Q4_K_M`)",
        "model_id": "NousResearch/Hermes-4-14B",
        "loom_model": "Hermes-4-14B-Q4_K_M-Loom",
        "gguf_model": "Core8-Hermes-4-14B-GGUF",
        "ctx": 27648, "rows": 4, "pf": 1024, "depth": None,
        "thinking": "omit", "reasoning_effort": None,
        "bench_dir": "hermes-4-14b",
    },
    {
        "key": "qwen3.5-9b",
        "label": "Qwen3.5 9B (`Q6_K`)",
        "model_id": "Qwen/Qwen3.5-9B",
        "loom_model": "Qwen3.5-9B-Q6_K-Loom",
        "gguf_model": "Core8-Qwen3.5-9B-GGUF",
        "ctx": 65536, "rows": 4, "pf": 1024, "depth": None,
        "thinking": "false", "reasoning_effort": None,
        "bench_dir": "qwen3.5-9b",
    },
    {
        "key": "gemma-4-e4b-it-mtp",
        "label": "Gemma 4 E4B MTP + Vision (`d=3`)",
        "model_id": "google/gemma-4-E4B-it",
        "loom_model": "Gemma-4-E4B-it-MTP-Loom",
        "gguf_model": "Core8-Gemma-4-E4B-it-MTP-GGUF",
        "ctx": 32768, "rows": 4, "pf": 1024, "depth": 3,
        "thinking": "false", "reasoning_effort": None,
        "bench_dir": "gemma-4-e4b-it-mtp",
    },
    {
        "key": "qwen3.5-4b",
        "label": "Qwen3.5 4B (`Q8_0`)",
        "model_id": "Qwen/Qwen3.5-4B",
        "loom_model": "Qwen3.5-4B-Q8_0-Loom",
        "gguf_model": "Core8-Qwen3.5-4B-GGUF",
        "ctx": 65536, "rows": 4, "pf": 1024, "depth": None,
        "thinking": "false", "reasoning_effort": None,
        "bench_dir": "qwen3.5-4b-q8_0",
    },
    {
        "key": "mellum2.1-instruct",
        "label": "Mellum2.1 Instruct (`MXFP4_MOE`, `d=3`)",
        "model_id": "JetBrains/Mellum2.1-12B-A2.5B-Instruct",
        "loom_model": "Mellum2.1-12B-A2.5B-Instruct-MTP-Loom",
        "gguf_model": "Core8-Mellum2.1-Instruct-GGUF",
        "ctx": 65536, "rows": 4, "pf": 1024, "depth": 3,
        "thinking": "omit", "reasoning_effort": None,
        "bench_dir": "mellum2.1-12b-a2.5b-instruct",
    },
    {
        "key": "qwen3-coder-reap-25b-a3b",
        "label": "Qwen3-Coder-REAP-25B-A3B (`IQ4_XS`)",
        "model_id": "cerebras/Qwen3-Coder-REAP-25B-A3B",
        "loom_model": "Qwen3-Coder-REAP-25B-A3B-IQ4_XS-Loom",
        "gguf_model": "REAP-Qwen3-Coder-25B-A3B-GGUF",
        "ctx": 8192, "rows": 1, "pf": 512, "depth": None,
        "thinking": "omit", "reasoning_effort": None,
        "bench_dir": "qwen3-coder-reap-25b-a3b",
    },
    {
        "key": "ling-mini-2.0",
        "label": "Ling-mini-2.0 (`Q4_K_M`, 16B-A1.4B)",
        "model_id": "inclusionAI/Ling-mini-2.0",
        "loom_model": "Ling-mini-2.0-Q4_K_M-Loom",
        "gguf_model": "Ling-mini-2.0-Q4_K_M-GGUF",
        "ctx": 32768, "rows": 4, "pf": 512, "depth": None,
        "thinking": "omit", "reasoning_effort": None,
        "bench_dir": "ling-mini-2.0",
    },
]

# Map CLI backend names to the top-level JSON keys stored in results.json.
RESULT_KEYS = {
    "loom": "loom",
    "llama": "llamacpp",
    "vulkan": "llamacpp_vulkan",
}


# Replace or add the v2 summary table inside the model's BENCHMARKS.md.
def _append_v2_md(md_path: pathlib.Path, lo_v2: dict, ll_v2: dict, vk_v2: dict, harness: str):
    marker = "## v2 Serving, Integrity & Efficiency"
    text = md_path.read_text() if md_path.exists() else ""
    if marker in text:
        text = text.split(marker)[0].rstrip() + "\n"
    itl = lo_v2.get("itl_summary") or {}
    ll_itl = ll_v2.get("itl_summary") or {}
    vk_itl = (vk_v2 or {}).get("itl_summary") or {}
    conc = lo_v2.get("concurrency") or {}
    ll_conc = ll_v2.get("concurrency") or {}
    vk_conc = (vk_v2 or {}).get("concurrency") or {}
    pc = lo_v2.get("prefix_cache") or {}
    ll_pc = ll_v2.get("prefix_cache") or {}
    vk_pc = (vk_v2 or {}).get("prefix_cache") or {}
    niah = lo_v2.get("niah") or {}
    pw = lo_v2.get("power") or {}
    ll_pw = ll_v2.get("power") or {}
    vk_pw = (vk_v2 or {}).get("power") or {}
    ppl = lo_v2.get("ppl") or {}
    ll_ppl = ll_v2.get("ppl") or {}
    us = lo_v2.get("usability") or {}

    def _fmt_conc(d, k):
        x = d.get(k) or {}
        if not x:
            return "—"
        eff = f" (`eff={x.get('scaling_eff')}`)" if k != "1" else ""
        return f"{x.get('agg_tok_s')} / {x.get('per_user_tok_s')} tok/s{eff}"

    def _fmt_itl(d):
        return f"{d.get('p50_ms')} / {d.get('p95_ms')} / {d.get('p99_ms')}" if d else "—"

    def _fmt_pc(d, show_cached=False):
        if not d:
            return "—"
        extra = f", cached=`{d.get('cached_tokens_reported')}`" if show_cached else ""
        return f"{d.get('cold_ttft_ms')} → **{d.get('warm_ttft_ms')} ms** (`{d.get('speedup_x')}×`{extra})"

    def _fmt_pw(d):
        if not d:
            return "—"
        return f"**{d.get('tok_per_watt')}** · {d.get('j_per_tok')} · {d.get('decode_avg_w')}W"

    def _fmt_vr(d):
        if not d:
            return "—"
        return f"{d.get('peak_vram_gib')} GiB / {d.get('total_vram_gib')} GiB"

    lines = [
        "",
        marker,
        "",
        f"Measured end-to-end via **`{harness}`** (`http://127.0.0.1:13305`).",
        "",
        "| Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |",
        "| :--- | :--- | :--- | :--- |",
        f"| **ITL (p50 / p95 / p99 ms)** | {_fmt_itl(itl)} | {_fmt_itl(ll_itl)} | {_fmt_itl(vk_itl)} |",
        f"| **Concurrency `N=1` agg / user** | {_fmt_conc(conc, '1')} | {_fmt_conc(ll_conc, '1')} | {_fmt_conc(vk_conc, '1')} |",
        f"| **Concurrency `N=2` agg / user** | {_fmt_conc(conc, '2')} | {_fmt_conc(ll_conc, '2')} | {_fmt_conc(vk_conc, '2')} |",
        f"| **Concurrency `N=4` agg / user** | {_fmt_conc(conc, '4')} | {_fmt_conc(ll_conc, '4')} | {_fmt_conc(vk_conc, '4')} |",
        f"| **8K Prefix Cache (Cold → Warm TTFT)** | {_fmt_pc(pc, True)} | {_fmt_pc(ll_pc)} | {_fmt_pc(vk_pc)} |",
        f"| **Mini-NIAH (Passkey 2×3)** | **{niah.get('passed')}/{niah.get('total')}** (`lengths={niah.get('lengths')}`) | — | — |",
        f"| **Power (`tok/s/W` · `J/tok` · Avg W)** | {_fmt_pw(pw)} (peak {pw.get('decode_peak_w')}W) | {_fmt_pw(ll_pw)} | {_fmt_pw(vk_pw)} |",
        f"| **Peak VRAM** | **{_fmt_vr(pw)}** | {_fmt_vr(ll_pw)} | {_fmt_vr(vk_pw)} |",
        f"| **PPL / Greedy Parity** | `{ppl.get('status')}` (greedy prefix match `{ppl.get('greedy_match_pct')}%`, exact `{ppl.get('greedy_exact')}`) | PPL `{ll_ppl.get('ppl')}` (`{ll_ppl.get('status')}`) | — |",
        f"| **Usability Smoke (18 prompts)** | **{us.get('passed')}/{us.get('total')}** (JSON/Tool `{us.get('json_tool')}`, IFEval `{us.get('ifeval')}`, think leaks `{us.get('think_leaks')}`) | — | — |",
        "",
    ]
    md_path.write_text(text + "\n".join(lines))


# Update the v1 core speed table at the top of BENCHMARKS.md so it matches fresh results.json.
def _write_core_md_table(md_path: pathlib.Path, m: dict, existing: dict, harness: str):
    lo = existing.get("loom") or {}
    ll = existing.get("llamacpp") or {}
    vk = existing.get("llamacpp_vulkan") or {}
    lm, llm, vkm = lo.get("metrics") or {}, ll.get("metrics") or {}, vk.get("metrics") or {}
    lines = [
        f"# Benchmarks — {m['label']}",
        "",
        f"Measured end-to-end via **`{harness}`** on **AMD Radeon RX 9070 XT** (`gfx1201`, 16 GB VRAM) at `ctx={m['ctx']}`, `rows={m['rows']}`, `prefill={m['pf']}`.",
        "",
        "| Case | Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |",
        "| :--- | :--- | :--- | :--- | :--- |",
        f"| Cold Load | `load_s` | **{lo.get('load_s', '—')} s** | {ll.get('load_s', '—')} s | {vk.get('load_s', '—')} s |",
    ]
    for case, metric, label in (
        ("short", "ttft_ms", "Short TTFT (`ms`)"),
        ("essay", "tok_s", "Essay Decode (`tok/s`)"),
        ("code", "tok_s", "Code Decode (`tok/s`)"),
        ("1k_pp", "pp_tok_s", "1K Prefill (`tok/s`)"),
        ("2k_dec", "tok_s", "2K Decode (`tok/s`)"),
        ("8k_pp", "pp_tok_s", "8K Prefill (`tok/s`)"),
        ("8k_dec", "tok_s", "8K Decode (`tok/s`)"),
    ):
        lv = (lm.get(case) or {}).get(metric, "—")
        rv = (llm.get(case) or {}).get(metric, "—")
        vv = (vkm.get(case) or {}).get(metric, "—")
        if lv == "—" and rv == "—" and vv == "—":
            continue
        lines.append(f"| `{case}` | {label} | **{lv}** | {rv} | {vv} |")
    lines.append("")
    md_path.write_text("\n".join(lines))


# Benchmark one Core model across requested backends through Lemonade Server.
def run_one(m, backends, repo_root: pathlib.Path, log_dir: pathlib.Path, port: int):
    bench_py = os.path.join(HERE, "bench_v2.py")
    bdir = repo_root / "benchmarks" / m["bench_dir"]
    bdir.mkdir(parents=True, exist_ok=True)
    res_path = bdir / "results.json"

    fresh_runs = {}
    for backend in backends:
        lem_model = m["loom_model"] if backend == "loom" else m["gguf_model"]
        out_path = log_dir / f"{m['key']}_{backend}_v2.json"
        log_path = log_dir / f"{m['key']}_{backend}_v2.log"
        cmd = [
            sys.executable, bench_py,
            "--backend", backend,
            "--lemonade-model", lem_model,
            "--model-name", m["model_id"],
            "--ctx", str(m["ctx"]),
            "--rows", str(m["rows"]),
            "--prefill", str(m["pf"]),
            "--thinking", m["thinking"],
            "--port", str(port),
            "--out", str(out_path),
            "--log", str(log_path),
        ]
        if backend == "loom" and m["depth"] is not None:
            cmd += ["--draft-depth", str(m["depth"])]
        if backend == "llama":
            cmd += ["--skip-niah", "--skip-usability"]
        elif backend == "vulkan":
            cmd += ["--skip-niah", "--skip-usability", "--skip-ppl"]
        if m["reasoning_effort"] is not None:
            cmd += ["--reasoning-effort", m["reasoning_effort"]]

        print(f"\n########## {m['key']} ({backend.upper()} via Lemonade: {lem_model}) ##########", flush=True)
        subprocess.run(cmd, check=True)
        fresh_runs[backend] = json.loads(out_path.read_text())

    existing = json.loads(res_path.read_text()) if res_path.exists() else {}
    existing["model"] = m["model_id"]
    existing["ctx"] = m["ctx"]
    existing["rows"] = m["rows"]
    existing["prefill"] = m["pf"]
    if m["depth"] is not None:
        existing["depth"] = m["depth"]

    harness = "lemonade-server"
    for b, data in fresh_runs.items():
        if data.get("harness"):
            harness = data["harness"]
            break
    existing["harness"] = harness

    # Compute greedy continuation parity when both Loom and ROCm ran.
    if "loom" in fresh_runs and "llama" in fresh_runs:
        lo_ppl = fresh_runs["loom"]["v2"].get("ppl") or {}
        ll_ppl = fresh_runs["llama"]["v2"].get("ppl") or {}
        pct, exact = ppl_probe.compute_greedy_match(lo_ppl.get("continuations"), ll_ppl.get("continuations"))
        lo_ppl["greedy_match_pct"] = pct
        lo_ppl["greedy_exact"] = exact
        lo_ppl.pop("continuations", None)
        ll_ppl.pop("continuations", None)
        fresh_runs["loom"]["v2"]["ppl"] = lo_ppl
        fresh_runs["llama"]["v2"]["ppl"] = ll_ppl
    else:
        for data in fresh_runs.values():
            ppl_d = data["v2"].get("ppl") or {}
            ppl_d.pop("continuations", None)

    # Overwrite each backend section that just ran with fresh Lemonade-measured numbers.
    for backend, data in fresh_runs.items():
        rkey = RESULT_KEYS[backend]
        existing[rkey] = {
            "harness": data.get("harness", harness),
            "backend": backend,
            "lemonade_model": data.get("lemonade_model"),
            "model": m["model_id"],
            "ctx": m["ctx"],
            "rows": m["rows"],
            "prefill": m["pf"],
            "load_s": data.get("load_s"),
            "metrics": data.get("metrics", {}),
            "outputs": data.get("outputs", {}),
            "v2": data.get("v2", {}),
        }

    res_path.write_text(json.dumps(existing, indent=2) + "\n")
    _write_core_md_table(bdir / "BENCHMARKS.md", m, existing, harness)
    _append_v2_md(
        bdir / "BENCHMARKS.md",
        (existing.get("loom") or {}).get("v2") or {},
        (existing.get("llamacpp") or {}).get("v2") or {},
        (existing.get("llamacpp_vulkan") or {}).get("v2") or {},
        harness,
    )
    print(f"SAVED {res_path}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="", help="Comma-separated model keys (e.g. qwen3.5-4b)")
    ap.add_argument("--backends", default="loom,llama,vulkan", help="Comma-separated backends: loom,llama,vulkan")
    ap.add_argument("--log-dir", default="/tmp/bench_v2_logs")
    ap.add_argument("--port", type=int, default=13305, help="Lemonade Server HTTP port (default: 13305)")
    args = ap.parse_args()

    repo_root = pathlib.Path(__file__).resolve().parents[2]
    log_dir = pathlib.Path(args.log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)

    valid_backends = {"loom", "llama", "vulkan"}
    backends = [b.strip().lower() for b in args.backends.split(",") if b.strip()]
    if not backends or any(b not in valid_backends for b in backends):
        raise SystemExit(f"Invalid --backends={args.backends!r}; expected comma list from {sorted(valid_backends)}")

    filt = set(x.strip() for x in args.only.split(",") if x.strip())
    targets = [m for m in CORE8 if not filt or m["key"] in filt]
    if not targets:
        raise SystemExit(f"No matching Core 8 targets for --only={args.only!r}")

    for m in targets:
        run_one(m, backends, repo_root, log_dir, args.port)

    render_readme_chart.render(repo_root, repo_root / "docs" / "assets" / "core8-decode-speed.svg")


if __name__ == "__main__":
    main()
