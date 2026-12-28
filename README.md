# Lemonade Runtime Benchmarks — AMD Consumer GPUs & HRX Loom

### **[Live Interactive Dashboard → lemoncream.paniclab.org](https://lemoncream.paniclab.org/)**

Benchmarking **HRX Loom (`v0.3.0`)**, **`llama.cpp` ROCm (`b12973`)**, and **`llama.cpp` Vulkan RADV (`b12973`)** across **4 consumer AMD GPUs** — desktop discrete, 8 GB mainstream, integrated APU, and handheld — using custom in-house `.loom` bundles compiled with dual **`@rdna4` + `@rdna3`** kernels.

[![Lemonade Backends on RX 9070 XT — Code Decode Throughput (Loom vs ROCm vs Vulkan)](docs/assets/core8-decode-speed.svg)](https://lemoncream.paniclab.org/)

> **Dashboard Features:** Overview KPIs scoped to models tested on **all 4 GPUs**, per-GPU **Speed & Feeds | Usability** views (stacked JSON/Tools + IFEval bars, log-Y Pareto scatter, sortable tables), hover **mini model cards** across every chart and table, clickable Hugging Face bundle links, and 5 color themes (Christmas, Tokyo Night, Tealdeer, Dracula, Cappuccino). Self-contained source lives in [`docs/index.html`](docs/index.html).

> **Built In-House:** All **25 `Kawlyn/*-loom` repos** on Hugging Face were compiled, parity-checked, and verified on consumer AMD hardware — including custom **Mamba2 SSD kernels** for `granitehybrid` ([loom-skills PR #2419](https://github.com/loom-fun/loom-skills/pull/2419)), custom **Wave32 8-group top-4 MoE routing** for `bailingmoe2` (`Ling-mini-2.0`), wired `gemma4v` vision encoders, and `chat-8gb` / `chat-12gb` / `chat-16gb` memory presets. See [`docs/conversion-guide.md`](docs/conversion-guide.md) for the build workflow.

---

## Hardware & Runtime Fleet

| GPU | Arch | Memory | Runtimes Benchmarked |
| :--- | :--- | :--- | :--- |
| **Radeon RX 9070 XT** | `gfx1201` (Navi 48, 64 CUs) | 15.92 GiB GDDR6 | Loom `@rdna4`, ROCm `b12973`, Vulkan RADV |
| **Radeon RX 9060 XT** | `gfx1200` (Navi 44) | 7.95 GiB GDDR6 | Loom `@rdna4`, ROCm `b12973`, Vulkan RADV |
| **Radeon 780M iGPU** | `gfx1103` (12 CUs) | 2 GB UMA + 14.6 GB GTT (DDR5) | Loom `@rdna3`, Vulkan RADV |
| **Legion Go Z1 Extreme** | `gfx1103` (headless perf mode) | 12.5 GB Dynamic GTT (LPDDR5X) | Loom `@rdna3`, ROCm `b12973`, Vulkan RADV (+ `q8_0` / `q4_0` KV quant) |

---

## Core Roster (10 Models · 16 GB / APU / Handheld)

<!-- CORE_TABLE:START -->
| Model | Quant / Size | Architecture | RX 9070 XT Load (s)<br>Loom / ROCm / Vk | RX 9070 XT Code (tok/s)<br>Loom / ROCm / Vk | RX 9070 XT 1K Prefill<br>Loom / ROCm / Vk | Hugging Face Bundle |
| :--- | :--- | :--- | ---: | ---: | ---: | :--- |
| **Ling-mini-2.0** | `Q4_K_M` · 9.91 GB | `bailingmoe2` 256-exp MoE (1.4B act) | **1.77** / 6.93 / 5.83 | **286.4** / 226.2 / 251.7 | **13,544** / 10,130 / 3,047 | [Kawlyn/ling-mini-2.0-q4_k_m-loom](https://huggingface.co/Kawlyn/ling-mini-2.0-q4_k_m-loom) |
| **Gemma 4 E4B MTP** | `Q4_K_M` · 6.07 GB | PLE + MTP (`d=3`) + Vision | **3.82** / 5.13 / 4.67 | **273.0** / 152.4 / 168.8 | **8,517** / 5,504 / 3,251 | [Kawlyn/gemma-4-e4b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-e4b-it-mtp-q4_k_m-loom) |
| **Mellum2.1 Instruct** | `MXFP4_MOE` · 7.27 GB | 64-exp MoE + MTP (`d=3`) | **2.67** / 7.28 / 4.87 | **256.4** / 198.9 / 178.5 | **9,163** / 5,000 / 2,220 | [Kawlyn/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp-loom](https://huggingface.co/Kawlyn/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp-loom) |
| **MiniCPM5-15B-A2.5B** | `Q4_K_M` · 8.49 GB | 160-exp MoE (2.5B act) | **2.02** / 7.13 / 6.03 | 160.2 / 108.0 / **218.1** | **10,292** / 5,397 / 5,227 | [Kawlyn/minicpm5-15b-a2.5b-q4_k_m-loom](https://huggingface.co/Kawlyn/minicpm5-15b-a2.5b-q4_k_m-loom) |
| **IBM Granite-4.0-H-Tiny** | `Q4_K_M` · 4.21 GB | Mamba2 + NoPE GQA + 64-exp MoE (1B act) | **2.14** / 2.15 / 2.16 | **214.5** / 127.0 / 192.9 | **8,943** / 3,156 / 2,387 | [Kawlyn/granite-4.0-h-tiny-q4_k_m-loom](https://huggingface.co/Kawlyn/granite-4.0-h-tiny-q4_k_m-loom) |
| **gpt-oss-20b** | `Q4_K_M` · 11.62 GB | Harmony MoE (3.6B act) | **2.17** / 10.59 / 7.63 | **181.9** / 132.9 / 169.7 | **5,150** / 4,354 / 2,334 | [Kawlyn/gpt-oss-20b-q4_k_m-loom](https://huggingface.co/Kawlyn/gpt-oss-20b-q4_k_m-loom) |
| **Qwen3-Coder-REAP-25B** | `IQ4_XS` · 13.44 GB | Pruned 25B MoE (3B act) | **1.67** / 10.74 / 8.58 | 155.7 / 98.4 / **177.1** | **5,298** / 4,790 / 2,243 | [Kawlyn/qwen3-coder-reap-25b-a3b-iq4_xs-loom](https://huggingface.co/Kawlyn/qwen3-coder-reap-25b-a3b-iq4_xs-loom) |
| **Gemma 4 12B MTP** | `Q4_K_M` · 7.59 GB | Dense + MTP (`d=3`) | **3.87** / 9.23 / 8.78 | **177.0** / 121.7 / 141.9 | **3,729** / 1,103 / 994 | [Kawlyn/gemma-4-12b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-12b-it-mtp-q4_k_m-loom) |
| **Qwen3.5 9B Vision** | `Q4_K_M` · 7.48 GB | Gated DeltaNet Hybrid + DFlash2 (`d=3`) + Vision | 3.02 / 3.02 / **3.01** | **219.6** / 80.7 / 89.4 | **5,721** / 2,992 / 2,510 | [Kawlyn/qwen3.5-9b-vision-dflash-q4_k_m-loom](https://huggingface.co/Kawlyn/qwen3.5-9b-vision-dflash-q4_k_m-loom) |
| **Qwen3-14B** | `Q4_K_M` · 9.00 GB | Classic 14B Dense | **2.22** / 8.08 / 6.28 | **62.8** / 55.7 / 62.4 | **3,597** / 2,248 / 1,990 | [Kawlyn/qwen3-14b-q4_k_m-loom](https://huggingface.co/Kawlyn/qwen3-14b-q4_k_m-loom) |
<!-- CORE_TABLE:END -->

---

## 8 GB Roster (10 Models · RX 9060 XT `gfx1200`)

<!-- 8GB_TABLE:START -->
| Model | Quant / Size | RX 9060 XT Code (tok/s)<br>Loom / ROCm / Vk | Usability | NIAH | Hugging Face Bundle |
| :--- | :--- | ---: | :---: | :---: | :--- |
| **Gemma 4 E2B MTP** | `Q4_K_M` · 3.30 GB | **288.6** / 108.2 / 156.1 | 17/18 | 3/3 | [Kawlyn/gemma-4-e2b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-e2b-it-mtp-q4_k_m-loom) |
| **IBM Granite-4.0-H-Tiny** | `Q4_K_M` · 4.21 GB | 165.6 / 108.0 / **186.7** | 17/18 | 3/3 | [Kawlyn/granite-4.0-h-tiny-q4_k_m-loom](https://huggingface.co/Kawlyn/granite-4.0-h-tiny-q4_k_m-loom) |
| **Qwen3.5 4B** | `Q8_0` · 4.48 GB | **63.7** / 54.2 / 61.2 | 17/18 | 6/6 | [Kawlyn/qwen3.5-4b-q8_0-loom](https://huggingface.co/Kawlyn/qwen3.5-4b-q8_0-loom) |
| **Qwen2.5-Coder 7B** | `Q4_K_M` · 4.68 GB | 65.5 / 62.8 / **66.9** | 10/18 | 3/3 | [Kawlyn/qwen2.5-coder-7b-instruct-q4_k_m-loom](https://huggingface.co/Kawlyn/qwen2.5-coder-7b-instruct-q4_k_m-loom) |
| **Qwen3 8B** | `Q4_K_M` · 5.03 GB | 61.5 / 58.1 / **62.0** | 17/18 | 3/3 | [Kawlyn/qwen3-8b-q4_k_m-loom](https://huggingface.co/Kawlyn/qwen3-8b-q4_k_m-loom) |
| **LFM2 8B-A1B** | `Q4_K_M` · 5.14 GB | 241.2 / 198.7 / **254.8** | 15/18 | 3/3 | [Kawlyn/lfm2-8b-a1b-q4_k_m-loom](https://huggingface.co/Kawlyn/lfm2-8b-a1b-q4_k_m-loom) |
| **Qwen3.5 9B Vision** | `Q4_K_M` · 6.20 GB | **55.6** / 51.1 / 54.2 | **18/18** | 3/3 | [Kawlyn/qwen3.5-9b-vision-q4_k_m-loom](https://huggingface.co/Kawlyn/qwen3.5-9b-vision-q4_k_m-loom) |
| **Gemma 4 E4B MTP** | `Q4_K_M` · 6.07 GB | **198.8** / 71.3 / 85.1 | **18/18** | 6/6 | [Kawlyn/gemma-4-e4b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-e4b-it-mtp-q4_k_m-loom) |
| **Mellum2.1 Instruct** | `MXFP4_MOE` · 7.27 GB | — / 119.6 / **145.3** | 16/18 | 6/6 | [Kawlyn/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp-loom](https://huggingface.co/Kawlyn/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp-loom) |
| **Gemma 4 12B MTP** | `Q4_K_M` · 7.59 GB | — / **37.5** / 37.3 | **18/18** | 6/6 | [Kawlyn/gemma-4-12b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-12b-it-mtp-q4_k_m-loom) |
<!-- 8GB_TABLE:END -->

> Full RX 9060 XT, Radeon 780M, and Legion Go Z1E tables (including KV-cache quant sweeps, power efficiency `tok/s/W`, and interactive Pareto charts) are live at **[lemoncream.paniclab.org](https://lemoncream.paniclab.org/)**.

---

## Repository Layout

- `docs/index.html` — Live interactive 4-GPU dashboard (served via GitHub Pages at `lemoncream.paniclab.org`).
- `docs/CNAME` — Custom domain configuration (`lemoncream.paniclab.org`).
- `docs/conversion-guide.md` — Build workflow for porting GGUF models to dual-target HRX Loom bundles.
- `benchmarks/<model>/results.json` — Per-model RX 9070 XT results + `v2.usability` & `v2.niah`.
- `benchmarks/rx9060xt-8gb/results.json` — RX 9060 XT (8 GB) 10-model matrix (Loom, ROCm, Vulkan, v2).
- `benchmarks/igpu-780m/results.json` — Radeon 780M iGPU matrix (Loom `@rdna3`, Vulkan).
- `benchmarks/legion-go-z1e/` — Legion Go Z1E matrix (`FP16`, `q8_0`, and `q4_0` KV quant).
- `benchmarks/scripts/` — Reusable benchmark, usability (`usability_suite.py`, 18 deterministic cases), and NIAH (`niah_suite.py`) suites.
