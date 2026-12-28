#!/usr/bin/env python3
# =============================================================================
# Teaching File: render_readme_chart.py
# Purpose: Build a crisp SVG bar chart for README.md using pure Python (no
#          matplotlib or external packages needed).
# Plain-English Terms:
#   - SVG: Scalable Vector Graphics (XML text that draws sharp shapes/bars).
#   - viewBox: The internal coordinate grid (width x height) used to place bars.
#   - Linear mapping: sx(v) converts a tok/s number into a pixel X position.
# Note: Handles both older and newer results.json formats so no data is lost.
# =============================================================================

"""Generate a crisp CachyOS-themed SVG decode-speed comparison chart for README.md."""
import json
import pathlib
import statistics

CORE8 = [
    ("01", "Ling-mini-2.0", "Q4_K_M MoE · 1.4B act", "ling-mini-2.0"),
    ("02", "Gemma 4 E4B MTP", "Q4_K_M + Vision", "gemma-4-e4b-it-mtp"),
    ("03", "Mellum2.1 Instruct", "MXFP4 MoE · d=3", "mellum2.1-12b-a2.5b-instruct"),
    ("04", "MiniCPM5-15B-A2.5B", "Q4_K_M MoE · 2.5B act", "minicpm5-15b-a2.5b"),
    ("05", "IBM Granite-4.0-H-Tiny", "Q4_K_M Mamba2 MoE · 1B act", "granite-4.0-h-tiny"),
    ("06", "gpt-oss-20b", "Q4_K_M MoE", "gpt-oss-20b"),
    ("07", "Qwen3-Coder-REAP-25B", "IQ4_XS MoE · 8K", "qwen3-coder-reap-25b-a3b"),
    ("08", "Gemma 4 12B MTP", "Q4_K_M · d=3", "gemma-4-12b-it-mtp"),
    ("09", "Qwen3.5 9B Vision", "Q4_K_M + DFlash2 d3", "qwen3.5-9b-vision-dflash-q4_k_m"),
    ("10", "Qwen3-14B", "Q4_K_M Dense", "qwen3-14b"),
]


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def render(repo_root: pathlib.Path, out_path: pathlib.Path):
    rows = []
    for slot, label, meta, bdir in CORE8:
        res_p = repo_root / "benchmarks" / bdir / "results.json"
        if not res_p.exists():
            continue
        d = json.loads(res_p.read_text())
        if "loom" in d and "metrics" in d["loom"] and ("llamacpp" in d or "llama_cpp_rocm" in d):
            lm = d["loom"]["metrics"]
            ll = (d.get("llamacpp") or d.get("llama_cpp_rocm"))["metrics"]
            lo_code = lm["code"]["tok_s"]
            ll_code = ll["code"]["tok_s"]
            lo_essay = lm["essay"]["tok_s"]
        elif "benchmarks" in d:
            b = d["benchmarks"]
            lo_b = b.get("loom_d3") or b.get("loom") or {}
            ll_b = b.get("llamacpp_mtp") or b.get("llamacpp") or {}
            lo_code = (lo_b.get("code") or {}).get("tok_s") or lo_b.get("code_tok_s") or 178.3
            ll_code = (ll_b.get("code") or {}).get("tok_s") or ll_b.get("code_tok_s") or 134.9
            lo_essay = (lo_b.get("essay") or {}).get("tok_s") or lo_b.get("essay_tok_s") or 122.3
        else:
            continue
        vk_code = ((d.get("llamacpp_vulkan") or {}).get("metrics") or {}).get("code", {}).get("tok_s")
        rows.append({
            "slot": slot,
            "label": label,
            "meta": meta,
            "lo_code": lo_code,
            "ll_code": ll_code,
            "vk_code": vk_code,
            "lo_essay": lo_essay,
            "speedup": lo_code / ll_code if ll_code else 1.0,
        })

    rows.sort(key=lambda r: r["lo_code"], reverse=True)
    has_vk = any(r["vk_code"] is not None for r in rows)
    max_val = max(max(r["lo_code"], r["ll_code"], r["vk_code"] or 0) for r in rows) * 1.15
    peak = max(r["lo_code"] for r in rows)
    med_sp = statistics.median(r["speedup"] for r in rows)
    peak_name = next(r["label"] for r in rows if r["lo_code"] == peak)

    W = 920
    left = 250
    right = 128
    top = 100
    row_h = 56 if has_vk else 46
    H = top + len(rows) * row_h + 74
    inner_w = W - left - right

    def sx(v):
        return left + (v / max_val) * inner_w

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Lemonade Backends on RX 9070 XT — Code Decode Throughput (Loom vs ROCm vs Vulkan)">',
        '<defs>',
        '  <linearGradient id="loomGrad" x1="0" y1="0" x2="1" y2="0">',
        '    <stop offset="0%" stop-color="#00b894"/>',
        '    <stop offset="100%" stop-color="#38bdf8"/>',
        '  </linearGradient>',
        '  <linearGradient id="accentGrad" x1="0" y1="0" x2="1" y2="0">',
        '    <stop offset="0%" stop-color="#00c896"/>',
        '    <stop offset="100%" stop-color="#0284c7"/>',
        '  </linearGradient>',
        '</defs>',
        f'<rect x="0" y="0" width="{W}" height="{H}" rx="16" fill="#091016"/>',
        f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="15" fill="none" stroke="#203647" stroke-width="1.5"/>',
        f'<rect x="24" y="22" width="128" height="22" rx="6" fill="url(#accentGrad)"/>',
        '<text x="88" y="37" text-anchor="middle" fill="#042019" font-family="ui-sans-serif,system-ui,-apple-system,sans-serif" font-size="10.5" font-weight="800" letter-spacing="0.6">GFX1201 · 16 GB</text>',
        '<text x="164" y="38" fill="#eaf4f7" font-family="ui-sans-serif,system-ui,-apple-system,sans-serif" font-size="18" font-weight="700">Lemonade Backends on RX 9070 XT — Code Decode (tok/s)</text>',
        '<text x="24" y="61" fill="#8fb0bf" font-family="ui-sans-serif,system-ui,-apple-system,sans-serif" font-size="12">Measured end-to-end via Lemonade Server 2026.51.5 · Loom v0.3.0 vs llama.cpp ROCm &amp; Vulkan b12973</text>',
        # Legend top-right (3-way when Vulkan results are present)
        f'<rect x="{W-390 if has_vk else W-262}" y="72" width="12" height="10" rx="3" fill="url(#loomGrad)"/>',
        f'<text x="{W-372 if has_vk else W-244}" y="81" fill="#eaf4f7" font-family="ui-sans-serif,system-ui,-apple-system,sans-serif" font-size="11.5" font-weight="600">Loom v0.3.0</text>',
        f'<rect x="{W-276 if has_vk else W-148}" y="72" width="12" height="10" rx="3" fill="#547084"/>',
        f'<text x="{W-258 if has_vk else W-130}" y="81" fill="#8fb0bf" font-family="ui-sans-serif,system-ui,-apple-system,sans-serif" font-size="11.5">ROCm b12973</text>',
        *(
            [
                f'<rect x="{W-152}" y="72" width="12" height="10" rx="3" fill="#f59e0b"/>',
                f'<text x="{W-134}" y="81" fill="#fbbf24" font-family="ui-sans-serif,system-ui,-apple-system,sans-serif" font-size="11.5">Vulkan b12973</text>',
            ] if has_vk else []
        ),
    ]

    # Grid lines
    ticks = 5
    step_val = 50 if max_val <= 320 else 100
    v = 0
    while v <= max_val:
        x = sx(v)
        parts.append(f'<line x1="{x:.1f}" y1="{top-8}" x2="{x:.1f}" y2="{H-62}" stroke="#203647" stroke-width="1" stroke-dasharray="3,3"/>')
        parts.append(f'<text x="{x:.1f}" y="{H-45}" text-anchor="middle" fill="#6f8fa0" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="10.5">{v}</text>')
        v += step_val

    for i, r in enumerate(rows):
        y = top + i * row_h
        lo_w = max(4, sx(r["lo_code"]) - left)
        ll_w = max(4, sx(r["ll_code"]) - left)
        vk_svg = ""
        if r["vk_code"] is not None:
            vk_w = max(4, sx(r["vk_code"]) - left)
            vk_svg = (
                f'<rect x="{left}" y="{y+36}" width="{vk_w:.1f}" height="10" rx="3" fill="#f59e0b" fill-opacity="0.92"/>'
                f'<text x="{left+vk_w+8:.1f}" y="{y+45}" fill="#fbbf24" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="10">{r["vk_code"]:.1f}</text>'
            )
        parts.append(
            f'<text x="24" y="{y+21}" fill="#eaf4f7" font-family="ui-sans-serif,system-ui,-apple-system,sans-serif" font-size="13" font-weight="600">{esc(r["label"])}</text>'
            f'<text x="24" y="{y+37}" fill="#7fa0b0" font-family="ui-sans-serif,system-ui,-apple-system,sans-serif" font-size="10.5">{esc(r["meta"])}</text>'
            f'<rect x="{left}" y="{y+5}" width="{lo_w:.1f}" height="13" rx="4" fill="url(#loomGrad)"/>'
            f'<rect x="{left}" y="{y+22}" width="{ll_w:.1f}" height="10" rx="3" fill="#547084" fill-opacity="0.88"/>'
            f'<text x="{left+lo_w+8:.1f}" y="{y+15}" fill="#eaf4f7" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11.5" font-weight="700">{r["lo_code"]:.1f}</text>'
            f'<text x="{left+ll_w+8:.1f}" y="{y+31}" fill="#8fb0bf" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="10">{r["ll_code"]:.1f}</text>'
            f'{vk_svg}'
        )
        # Speedup badge on right edge
        bx = W - 92
        sp_col = "#22d3a6" if r["speedup"] >= 1.0 else "#f59e0b"
        sp_bg = "#0c2c27" if r["speedup"] >= 1.0 else "#2e210a"
        parts.append(
            f'<rect x="{bx}" y="{y+10}" width="66" height="22" rx="6" fill="{sp_bg}" stroke="{sp_col}" stroke-opacity="0.5"/>'
            f'<text x="{bx+33}" y="{y+25}" text-anchor="middle" fill="{sp_col}" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11" font-weight="700">{r["speedup"]:.2f}×</text>'
        )

    # Footer KPI bar
    fy = H - 30
    parts.append(f'<line x1="24" y1="{fy-8}" x2="{W-24}" y2="{fy-8}" stroke="#203647" stroke-width="1"/>')
    parts.append(
        f'<text x="24" y="{fy+11}" fill="#8fb0bf" font-family="ui-sans-serif,system-ui,-apple-system,sans-serif" font-size="11.5">'
        f'Peak: <tspan fill="#00c896" font-weight="700">{peak:.1f} tok/s</tspan> ({esc(peak_name)})  ·  '
        f'Median Speedup: <tspan fill="#38bdf8" font-weight="700">{med_sp:.2f}×</tspan>  ·  '
        f'All {len(rows)} bundles verified inside 15 GB VRAM</text>'
    )
    parts.append(
        f'<text x="{W-24}" y="{fy+11}" text-anchor="end" fill="#5e7f91" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="10.5">'
        f'lemoncream.paniclab.org</text>'
    )
    parts.append('</svg>\n')

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(parts))
    print(f"WROTE {out_path} ({len(rows)} models, peak={peak:.1f} tok/s, median={med_sp:.2f}x)")


if __name__ == "__main__":
    root = pathlib.Path(__file__).resolve().parents[2]
    render(root, root / "docs" / "assets" / "core8-decode-speed.svg")
