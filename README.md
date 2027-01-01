# LemonCream — AMD Consumer GPU & HRX Loom Benchmarks

### **[Live Interactive Dashboard → lemoncream.paniclab.org](https://lemoncream.paniclab.org/)**

Benchmarking **HRX Loom (`v0.3.0`)**, **`llama.cpp` ROCm (`b12973`)**, and **`llama.cpp` Vulkan RADV (`b12973`)** across **4 consumer AMD GPUs** — desktop discrete, 8 GB mainstream, integrated APU, and handheld — plus **Cross-ISA edge nodes** (`aarch64` & `riscv64`) and native **`amdgpu` embeddings**.

[![RX 9070 XT — ~16 GB VRAM Lineup Code Decode Throughput (Loom vs ROCm vs Vulkan)](docs/assets/core8-decode-speed.svg)](https://lemoncream.paniclab.org/)

> **Dashboard Features:** Multi-page Astro site organized into **The Lineup** (`~16 GB VRAM`, synthesized `~12 GB UMA`, `~8 GB VRAM`), **The GPUs**, **The Models** (**20 dedicated per-model pages** with Speeds / Scatter / Usability tabs & Runtime Release History), **Lineup Changes** (`Qwen vs Qwen`, `E4B vs Bolt`), and **Experiments** (`One-Off Weirdness`, **`EmbeddingGemma-2`**, `Vision`). Built output lives in [`docs/`](docs/).

> **Highlights (Dec 2026):**
> - **All-Green Lineups:** **10/10** on `~16 GB VRAM`, **10/10** on `~8 GB VRAM`, and **17 models** synthesized on `~12 GB UMA`.
> - **EmbeddingGemma-2 on Loom:** First native `amdgpu` text embedding bundles — **`31.8×`** (BF16, `31,036 tok/s`) and **`34.6×`** (Q8_0, `28,601 tok/s`) faster than `llama-server` ROCm on 4-row batches with `>0.99985` cosine parity ([live report](https://lemoncream.paniclab.org/experiments/embedding-gemma/)).
> - **NVIDIA Dory 2.0-4B (`dory2`):** Track 1 (`ACT_Q8` + precomputed conditioner) looped hybrid (`2.69 GB` `Q4_K_M`) — **`6.2×` decode** (`78.2` vs `12.6 tok/s`, `18/18` `last_loop` on all 4 GPUs) and **`7.96×` lossless self-spec** (`100.3 tok/s`, `12/12` exact parity vs plain `k=4`) over the custom `llama.cpp-dory` Vulkan fork ([HF bundle](https://huggingface.co/Kawlyn/dory2-4b-q4_k_m-loom)).
> - **Cross-ISA Matrix:** **170 passing runs** across **10 models × 8 devices × 3 ISAs** (`x86_64`, `aarch64`, `riscv64`).

---

## Hardware & Runtime Fleet

| GPU | Arch | Memory | Runtimes Benchmarked |
| :--- | :--- | :--- | :--- |
| **Radeon RX 9070 XT** | `gfx1201` (Navi 48, 64 CUs) | 15.92 GiB GDDR6 | Loom `@rdna4`, ROCm `b12973`, Vulkan RADV |
| **Radeon RX 9060 XT** | `gfx1200` (Navi 44) | 7.95 GiB GDDR6 | Loom `@rdna4`, ROCm `b12973`, Vulkan RADV |
| **Radeon 780M iGPU** | `gfx1103` (12 CUs) | 2 GB UMA + 14.6 GB GTT (DDR5) | Loom `@rdna3`, Vulkan RADV |
| **Legion Go Z1 Extreme** | `gfx1103` (headless perf mode) | 12.5 GB Dynamic GTT (LPDDR5X) | Loom `@rdna3`, ROCm `b12973`, Vulkan RADV |

---

## `~16 GB VRAM` Lineup (10 Models · RX 9070 XT)

<!-- CORE_TABLE:START -->
| Model | Quant / Size | Architecture | RX 9070 XT Load (s)<br>Loom / ROCm / Vk | RX 9070 XT Code (tok/s)<br>Loom / ROCm / Vk | RX 9070 XT 1K Prefill<br>Loom / ROCm / Vk | Hugging Face Bundle |
| :--- | :--- | :--- | ---: | ---: | ---: | :--- |
| **Ling-mini-2.0** | `Q4_K_M` · 9.91 GB | bailingmoe2 · 256-exp MoE (1.4B act) | **1.77** / 6.93 / 5.83 | **286.4** / 226.2 / 251.7 | **13,544** / 10,130 / 3,047 | [Kawlyn/ling-mini-2.0-q4_k_m-loom](https://huggingface.co/Kawlyn/ling-mini-2.0-q4_k_m-loom) |
| **Gemma 4 E4B MTP** | `Q4_K_M` · 6.07 GB | PLE Streaming + MTP (d=3) + Vision | **3.82** / 5.13 / 4.67 | **273.0** / 152.4 / 168.8 | **8,517** / 5,504 / 3,251 | [Kawlyn/gemma-4-e4b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-e4b-it-mtp-q4_k_m-loom) |
| **Mellum2.1 Instruct** | `MXFP4_MOE` · 7.27 GB | 64-exp MoE + MTP (d=3) | **2.67** / 7.28 / 4.87 | **256.4** / 198.9 / 178.5 | **9,163** / 5,000 / 2,220 | [Kawlyn/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp-loom](https://huggingface.co/Kawlyn/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp-loom) |
| **Qwen3.5 9B Vision** | `Q4_K_M` · 7.48 GB | Gated DeltaNet Hybrid + DFlash2 (d=3) + Vision | 3.02 / 3.02 / **3.01** | **219.6** / 80.7 / 89.4 | **5,721** / 2,992 / 2,510 | [Kawlyn/qwen3.5-9b-vision-dflash-q4_k_m-loom](https://huggingface.co/Kawlyn/qwen3.5-9b-vision-dflash-q4_k_m-loom) |
| **IBM Granite-4.0-H-Tiny** | `Q4_K_M` · 4.21 GB | Mamba2 + NoPE GQA + 64-exp MoE (1B act) | **2.14** / 2.15 / 2.16 | **214.5** / 127.0 / 192.9 | **8,943** / 3,156 / 2,387 | [Kawlyn/granite-4.0-h-tiny-q4_k_m-loom](https://huggingface.co/Kawlyn/granite-4.0-h-tiny-q4_k_m-loom) |
| **gpt-oss-20b** | `Q4_K_M` · 11.62 GB | Harmony MoE (3.6B act) | **2.17** / 10.59 / 7.63 | **181.9** / 132.9 / 169.7 | **5,150** / 4,354 / 2,334 | [Kawlyn/gpt-oss-20b-q4_k_m-loom](https://huggingface.co/Kawlyn/gpt-oss-20b-q4_k_m-loom) |
| **Gemma 4 12B MTP** | `Q4_K_M` · 7.59 GB | Dense + MTP (d=3) | **3.87** / 9.23 / 8.78 | **177.0** / 121.7 / 141.9 | **3,729** / 1,103 / 994 | [Kawlyn/gemma-4-12b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-12b-it-mtp-q4_k_m-loom) |
| **MiniCPM5-15B-A2.5B** | `Q4_K_M` · 8.49 GB | 160-exp MoE (2.5B act) | **2.02** / 7.13 / 6.03 | 160.2 / 108.0 / **218.1** | **10,292** / 5,397 / 5,227 | [Kawlyn/minicpm5-15b-a2.5b-q4_k_m-loom](https://huggingface.co/Kawlyn/minicpm5-15b-a2.5b-q4_k_m-loom) |
| **Qwen3-Coder-REAP-25B** | `IQ4_XS` · 13.44 GB | REAP-Pruned 25B MoE (3B act) | **1.67** / 10.74 / 8.58 | 155.7 / 98.4 / **177.1** | **5,298** / 4,790 / 2,243 | [Kawlyn/qwen3-coder-reap-25b-a3b-iq4_xs-loom](https://huggingface.co/Kawlyn/qwen3-coder-reap-25b-a3b-iq4_xs-loom) |
| **Qwen3-14B DFlash2** | `Q4_K_M` · 9.4 GB | Dense 14B + DFlash2 (d=3) | **2.54** / 6.70 / 5.70 | **115.3** / 101.6 / 68.2 | **3,459** / 1,732 / 1,274 | [Kawlyn/qwen3-14b-dflash2-q4_k_m-loom](https://huggingface.co/Kawlyn/qwen3-14b-dflash2-q4_k_m-loom) |
<!-- CORE_TABLE:END -->

---

## `~8 GB VRAM` Lineup (10 Models · RX 9060 XT `gfx1200`)

<!-- 8GB_TABLE:START -->
| Model | Quant / Size | RX 9060 XT Code (tok/s)<br>Loom / ROCm / Vk | Usability | NIAH | Hugging Face Bundle |
| :--- | :--- | ---: | :---: | :---: | :--- |
| **Gemma 4 E2B MTP** | `Q4_K_M` · 3.3 GB | **288.6** / 108.2 / 156.1 | 17/18 | 3/3 | [Kawlyn/gemma-4-e2b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-e2b-it-mtp-q4_k_m-loom) |
| **LFM2 8B-A1B** | `Q4_K_M` · 5.14 GB | 241.2 / 198.7 / **254.8** | 15/18 | 3/3 | [Kawlyn/lfm2-8b-a1b-q4_k_m-loom](https://huggingface.co/Kawlyn/lfm2-8b-a1b-q4_k_m-loom) |
| **Nemotron 3.5 Bolt E4B DFlash** | `Q4_K_M + DFlash Q8_0` · 6.15 GB | **198.0** / 135.7 / 130.9 | **18/18** | 3/3 | [Kawlyn/Nemotron-3.5-Bolt-E4B-DFlash-Q8_0-GGUF](https://huggingface.co/Kawlyn/Nemotron-3.5-Bolt-E4B-DFlash-Q8_0-GGUF) |
| **IBM Granite-4.0-H-Tiny** | `Q4_K_M` · 4.21 GB | 165.6 / 108.0 / **186.7** | 17/18 | 3/3 | [Kawlyn/granite-4.0-h-tiny-q4_k_m-loom](https://huggingface.co/Kawlyn/granite-4.0-h-tiny-q4_k_m-loom) |
| **Qwen3.5 4B** | `Q8_0` · 4.48 GB | **63.7** / 54.2 / 61.2 | 17/18 | 3/3 | [Kawlyn/qwen3.5-4b-q8_0-loom](https://huggingface.co/Kawlyn/qwen3.5-4b-q8_0-loom) |
| **Llama 3.1 8B Instruct** | `Q4_K_M` · 4.92 GB | 62.4 / 59.7 / **63.0** | 16/18 | 3/3 | — |
| **Qwen3 8B** | `Q4_K_M` · 5.03 GB | 61.5 / 58.1 / **62.0** | 17/18 | 3/3 | [Kawlyn/qwen3-8b-q4_k_m-loom](https://huggingface.co/Kawlyn/qwen3-8b-q4_k_m-loom) |
| **Ministral 3 8B** | `Q4_K_M` · 5.2 GB | **59.3** / 54.3 / 55.2 | 13/18 | 3/3 | — |
| **NVIDIA Dory 2.0-4B** | `Q4_K_M` · 2.69 GB | **47.3** *(60.0 spec)* / — / — | **18/18** | 3/3 | [Kawlyn/dory2-4b-q4_k_m-loom](https://huggingface.co/Kawlyn/dory2-4b-q4_k_m-loom) |
| **Qwen3.5 9B** | `Q4_K_M` · 5.68 GB | — / — / — | **18/18** | 6/6 | [Kawlyn/qwen3.5-9b-q4_k_m-loom](https://huggingface.co/Kawlyn/qwen3.5-9b-q4_k_m-loom) |
<!-- 8GB_TABLE:END -->

> **Synthesized `~12 GB UMA` Overlap (17 Models):** Derived automatically from `~8 GB VRAM` + `~16 GB VRAM` for Legion Go Z1E — see **[lemoncream.paniclab.org/lineups/12gb-uma/](https://lemoncream.paniclab.org/lineups/12gb-uma/)**.

---

## Retired & Superseded Hugging Face Bundles

Bundles still hosted on the Hub for reproducibility/archive, with their gate status and why they are no longer in the active lineups (full archive at **[lemoncream.paniclab.org/retired/](https://lemoncream.paniclab.org/retired/)**):

| Hugging Face Bundle | Status | Gate / Notes |
| :--- | :--- | :--- |
| [Kawlyn/qwen2.5-coder-7b-instruct-q4_k_m-loom](https://huggingface.co/Kawlyn/qwen2.5-coder-7b-instruct-q4_k_m-loom) | **Retired** | Cut from the 8 GB lineup after scoring `10/18` usability (`2/8` JSON/Tool) reproducibly across RX 9070 XT, Z1E, and 780M; required RDNA3 `AMDGPU/052` `k18944` patch on `gfx1103`. |
| [Kawlyn/granite-4.2-8b-q4_k_m-loom](https://huggingface.co/Kawlyn/granite-4.2-8b-q4_k_m-loom) | **Retired** | Dense Granite 4.2 8B superseded in both lineups by hybrid Mamba2+MoE [Kawlyn/granite-4.0-h-tiny-q4_k_m-loom](https://huggingface.co/Kawlyn/granite-4.0-h-tiny-q4_k_m-loom) (`17/18` usability, `3/3` NIAH, faster decode & smaller footprint). |
| [Kawlyn/qwen3.5-9b-vision-q4_k_m-loom](https://huggingface.co/Kawlyn/qwen3.5-9b-vision-q4_k_m-loom) | **Superseded** | Replaced in the 16 GB lineup by [Kawlyn/qwen3.5-9b-vision-dflash-q4_k_m-loom](https://huggingface.co/Kawlyn/qwen3.5-9b-vision-dflash-q4_k_m-loom) (adds DFlash2 `d=3` speculative decoding). |
| [Kawlyn/qwen3-14b-q4_k_m-loom](https://huggingface.co/Kawlyn/qwen3-14b-q4_k_m-loom) | **Superseded** | Base 14B dense floor (`18/18`, `6/6` NIAH) promoted to [Kawlyn/qwen3-14b-dflash2-q4_k_m-loom](https://huggingface.co/Kawlyn/qwen3-14b-dflash2-q4_k_m-loom) (`+107.9%` / `2.08×` code decode at `18/18`). |
| [Kawlyn/MiniCPM5-15B-A2.5B-DSpark-Q8_0-GGUF](https://huggingface.co/Kawlyn/MiniCPM5-15B-A2.5B-DSpark-Q8_0-GGUF) | **Experimental** | Standalone DSpark speculative drafter experiment; active 16 GB lineup uses [Kawlyn/minicpm5-15b-a2.5b-q4_k_m-loom](https://huggingface.co/Kawlyn/minicpm5-15b-a2.5b-q4_k_m-loom). |

---

## Repository Layout

- `site/` — Astro source for the multi-page dashboard (`src/data/`, `src/pages/`, `src/layouts/`).
- `docs/` — Built static site served via GitHub Pages at `lemoncream.paniclab.org` (includes `docs/assets/core8-decode-speed.svg` & downloadable CSVs under `docs/downloads/`).
- `benchmarks/<model>/results.json` — Per-model RX 9070 XT results + `v2.usability` & `v2.niah`.
- `benchmarks/rx9060xt-8gb/`, `benchmarks/igpu-780m/`, `benchmarks/legion-go-z1e/` — Fleet GPU matrices.
- `benchmarks/cross-isa/` — 170-row Cross-ISA Edge Matrix (`results.jsonl` + harness scripts).
- `benchmarks/scripts/` — Reusable benchmark, usability (`usability_suite.py`), NIAH (`niah_suite.py`), and README chart (`render_readme_chart.py`) scripts.
