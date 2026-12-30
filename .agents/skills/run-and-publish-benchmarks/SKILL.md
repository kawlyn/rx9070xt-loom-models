---
name: run-and-publish-benchmarks
description: Run the AMD consumer GPU benchmark suite (HRX Loom v0.3.0, llama.cpp ROCm b12973, Vulkan RADV) across RX 9070 XT, RX 9060 XT (8 GB), Radeon 780M, and Legion Go Z1E, verify usability/NIAH parity, and publish results to the LemonCream Astro site (lemoncream.paniclab.org).
---

# Run & Publish AMD GPU Benchmarks

Use this workflow whenever benchmarking a new model, speculative drafter (MTP / DFlash2), or KV cache quantization sweep and publishing results to `lemoncream.paniclab.org`.

## 1. Fleet & Shell Rules

| GPU | Arch | Host / Device | Notes |
| :--- | :--- | :--- | :--- |
| **RX 9070 XT (16 GB)** | `RDNA4` (`gfx1201`) | Local: `amdgpu://0`, `Vulkan0`, `HIP_VISIBLE_DEVICES=0` | `card1` telemetry |
| **Radeon 780M iGPU** | `RDNA3` (`gfx1103`) | Local: `amdgpu://1`, `Vulkan1` | Shared DDR5 |
| **Legion Go Z1E (12 GB GTT)** | `RDNA3` (`gfx1103`) | `mora.local` (`~/loom-venv/bin/loom-serve`, `--device=amdgpu://0`) | **Fish shell** over SSH |
| **RX 9060 XT (8 GB)** | `RDNA4` (`gfx1200`) | `izanami.local` (`~/loom-venv/bin/loom-serve`, `Vulkan0`, `ROCm0`) | **Fish shell** over SSH; `7.95 GiB` VRAM ceiling |

- **Remote SSH guardrail:** `mora.local` and `izanami.local` use **Fish** — do not send bash heredocs or `VAR=...` prefixes. Copy a Python script with `scp` and run `python3 /tmp/<script>.py`.
- **Ask before running GPU benchmarks on `mora.local` or `izanami.local`** if the user may be actively using them.
- **Compatibility:** Avoid `\"` inside inline Python f-string expressions (`python3 -c`) for compatibility with Python < 3.12.

## 2. Standard Runtime Commands

- **HRX Loom (`v0.3.0`)** — *FP16 KV cache only*:
  ```bash
  loom-serve --listen=127.0.0.1:PORT --model=/path/to/model.json --preset=chat \
    --device=amdgpu://0 --memory_bytes=BUDGET --state_slab_bytes=4mib --weight_slab_bytes=64mib
  ```
  Poll `/v1/status` until `data[0].loom.registration == "ready"`.
- **`llama.cpp` ROCm `b12973`:**
  Load `LD_LIBRARY_PATH` from `/var/cache/lemonade/bin/therock-wheels/<gfx>-10.2.0/runtime_paths.txt`, set `HIP_VISIBLE_DEVICES=0`, pass `-ngl 999 -fa auto --jinja`.
- **`llama.cpp` Vulkan RADV:**
  Set `MANGOHUD=0` and `VK_LOADER_LAYERS_DISABLE=~implicit~` and pass `-ngl 999 -dev Vulkan0|Vulkan1 -fa auto --jinja`.
- **DFlash2 on `llama-server b12973`:**
  ```bash
  -md <drafter.gguf> --spec-type draft-dflash2 --spec-draft-n-max 15 --spec-draft-p-min 0
  ```
- **KV cache quantization rule (verified across Vision + Qwen vs Qwen rounds):**
  - Test **`FP16`** (`-ctk f16 -ctv f16`) and **`8/8`** (`-ctk q8_0 -ctv q8_0`).
  - **Skip `8/4` (`q8_0/q4_0`)** unless specifically re-checking regressions: it repeatedly hits `17/18` (`if_keyword_twice`) and causes Vulkan prefill cliffs while saving minimal VRAM over `8/8`.

## 3. Known Fix: RDNA3 `AMDGPU/052` (`k=17408`)

If a 14B Qwen/Hermes-style Loom bundle fails compilation on `gfx1103` with:
`AMDGPU/052 ... g_mv_q4_k_k17408_t16_q8_r32 ... VGPRs=207`:
1. Redirect launches of `@g_mv_q4_k_k17408_t16_q8_r32[` → `@g_mv_q4_k_k17408_t8_q8[` (and `q6_k` equivalent) in `pkg/program/llm.loom`.
2. Remove **both** `{...}` blocks (config + `launch(...)`) of both unused `t16_q8_r32` `kernel.def` definitions.
3. Re-run `loom-serve` and verify `18/18` usability.

## 4. Required Test Suite Order

Always run **in this order** on every new model/bundle:
1. **Greedy parity check** (`temperature=0.0`, `enable_thinking=False`) against `llama-server` baseline — catches chat-template & `<think>` bugs early.
2. **Streaming throughput & latency:** `essay` (256 tok), `code` (256 tok), `1k_pp` (~1K prompt tokens, 32 tok gen). Record `load_s`, `tok_s`, `pp_tok_s`, `ttft_ms`, and VRAM (`mem_info_vram_used`).
3. **Canonical Usability Suite (18 cases):**
   ```python
   import sys
   sys.path.insert(0, "benchmarks/scripts")
   import usability_suite
   res = usability_suite.run_usability(PORT, MODEL_NAME, thinking=False)
   ```
   Check `passed/total`, `json_tool` (`8/8`), `ifeval` (`10/10`), and `think_leaks == 0`.
4. **Needle-in-a-Haystack (`niah_suite.py`):**
   ```python
   import niah_suite
   res = niah_suite.run_niah(PORT, MODEL_NAME, max_ctx, thinking=False)
   ```

## 5. Publishing to LemonCream (`lemoncream.paniclab.org`)

The site is a static **Astro** app in `site/` whose built output is committed to `docs/` (with `.nojekyll` so `_astro/` CSS serves cleanly on GitHub Pages).

1. Update data files under `site/src/data/`:
   - `dashboard.json` (and copy to `site/public/data/dashboard.json`) for Core Lineup changes.
   - `head_to_head.json` for Head to Head comparisons.
   - `retired.json` & `timeline.json` when swapping/retiring a Core Lineup model (update sidebar badge counts in `site/src/layouts/BaseLayout.astro`).
2. Regenerate the 5 downloadable CSVs in `site/public/downloads/` and `site/src/data/downloads.json`.
3. Rebuild and verify locally:
   ```bash
   node --check site/public/scripts/dashboard.js
   ASTRO_TELEMETRY_DISABLED=1 npm --prefix site run build
   ```
4. Sync built output to `docs/` and ensure `.nojekyll` exists:
   ```bash
   rm -rf docs/_astro docs/data docs/didnt-make-it docs/downloads docs/gpus docs/head-to-head docs/retired docs/scripts docs/timeline docs/vision docs/watch-list
   cp -r site/dist/* docs/
   touch docs/.nojekyll
   ```
5. Review `git status`, commit only inside the repo (never commit `site/node_modules/`, `site/dist/`, `site/.astro/`, or `/home/kawlyn` paths), and push to `origin main`.
