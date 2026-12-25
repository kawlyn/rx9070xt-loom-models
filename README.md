# Lemonade Server on RX 9070 XT (16 GB) — Multi-Backend Model Benchmarks

Using **Lemonade Server** on off-the-shelf AMD gaming hardware (**AMD Radeon RX 9070 XT**, `gfx1201`, 16 GB VRAM — plus verified `chat-8gb` presets on `Gemma 4 E4B-it` and `Qwen3.5 4B` for 8 GB RX 9060 cards) to run a curated Core 8 roster across three backends: **Loom (`hrx-loom v0.3.0`)**, **`llama.cpp` ROCm (`b12973`)**, and **`llama.cpp` Vulkan (`b12973`, Mesa RADV)**.

**[Interactive Multi-Backend Dashboard (Core 8 + v2 Tabs + Archive Drawer)](https://kawlyn.github.io/rx9070xt-loom-models/)** · Self-contained source in [`docs/index.html`](docs/index.html)

[![Lemonade Backends on RX 9070 XT — Code Decode Throughput (Loom vs ROCm vs Vulkan)](docs/assets/core8-decode-speed.svg)](https://kawlyn.github.io/rx9070xt-loom-models/)

> Large `*.gguf` model weights are **not** committed to git; exact Hugging Face repositories, commit SHAs, file sizes, and SHA-256 digests are pinned in each model's `model.json` and `model.json.lock`. All 8 earlier experimental Hugging Face repos remain live and untouched — see the [Archived Hugging Face Experiments](#archived-hugging-face-experiments) table below (and the collapsible drawer on the dashboard).

---

## Hardware & Runtime Baseline

- **GPU:** AMD Radeon RX 9070 XT (`gfx1201`, Navi 48, 64 CUs, 15.92 GiB VRAM)
- **Host:** CachyOS Linux (`7.3.10-1-cachyos`), AMD Ryzen 7 255 w/ Radeon 780M iGPU (`gfx1103`), 29.15 GB RAM
- **Lemonade Server:** `lemonade-server 2026.51.5` (unified model server & multi-backend launcher)
- **Backend 1 (`Loom`):** `hrx-loom 0.3.0` (commit `e2c41a720363911c04606ce0f4417e2d55630352`)
- **Backend 2 (`ROCm`):** `llama.cpp` ROCm `b12973` (commit `59b716523`, TheRock `10.2.0` `gfx1201` runtime)
- **Backend 3 (`Vulkan`):** `llama.cpp` Vulkan `b12973` (commit `59b716523`, Mesa `26.3.2-arch3.3` RADV `GFX1201`, implicit layers disabled)

---

## Core 8 Roster (Lemonade Server · 16 GB VRAM)

| Model | Family & Architecture | Quant / Size | Verified `chat-16gb` | Role | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **gpt-oss-20b** | OpenAI · Harmony MoE | `Q4_K_M` · 11.62 GB | `38,912 ctx · rows=4 · pf=1024` | Flagship coder & tool agent | Verified |
| **Gemma 4 12B-it + MTP** | Google · Dense + MTP | `Q4_K_M` · 7.59 GB | `12,288 ctx · rows=4 · d=3` | Daily driver *(text-only; see note)* | Verified · Text-only |
| **Ministral 3 14B** | Mistral · Dense (`mistral3`) | `Q4_K_M` · 8.24 GB | `32,768 ctx · rows=4 · pf=1024` | Predictable fast non-thinking instruct | Verified |
| **Hermes 4 14B** | Nous / Qwen3 · Dense ChatML | `Q4_K_M` · 9.00 GB | `27,648 ctx · rows=4 · pf=1024` | Low-refusal personal agent & hybrid `<think>` | Verified |
| **Qwen3.5 9B** | Alibaba · Gated DeltaNet | `Q6_K` · 7.46 GB | `65,536 ctx · rows=4 · pf=1024` | High-precision `Q6_K` & 64K long-context docs | Verified |
| **Gemma 4 E4B-it + MTP + Vision** | Google · PLE Streaming + MTP + `gemma4v` | `Q4_K_M` · 6.07 GB *(incl. `mmproj`)* | `32,768 ctx · d=3` *(+`chat-8gb`: `8K`)* | Ultra-fast vision edge router & 8 GB crossover | **Verified · +Vision** |
| **Qwen3.5 4B** | Alibaba · Pure `Q8_0` Hybrid | `Q8_0` · 4.48 GB | `65,536 ctx · rows=4` *(+`chat-8gb`: `32K`)* | Pure 8-bit precision & 8 GB 32K champ | Verified |
| **Mellum2.1-12B-A2.5B-Instruct** | JetBrains · 64-Exp MoE + MTP | `MXFP4_MOE` · 7.27 GB | `65,536 ctx · rows=4 · d=3` | Dedicated fast local coder (no-think) | Verified |

> **Vision Note:** Upstream `hrx-loom v0.3.0`'s `vision/add_vision.py` supports Gemma 4 vision **only** for `hidden in (1536, 2560)` (`E2B`/`E4B`), because 12B/26B/31B require bidirectional (non-causal) attention over image tokens on sliding-window layers. **`Gemma 4 12B-it`** stays text-only for now, while **`Gemma 4 E4B-it`** ships with full **`gemma4v` Vision (`mmproj-F16.gguf`)** verified on both `chat-16gb` (`0.74s`) and `chat-8gb` (`0.73s`).

> **Mellum2.1 Note:** The roster keeps **`Mellum2.1-12B-A2.5B-Instruct`** for peak non-reasoning coding speed (**258.0 tok/s** code decode vs `207.1 tok/s` for Thinking). The `Thinking` flavor remains live on Hugging Face in the Archived table below.

---

## 3-Way Backend Speed (Loom / `ROCm` / `Vulkan` `b12973`)

> Explore interactively with 3-way charts, `Compare vs: ROCm | Vulkan` toggle, and an **Archived History drawer** at **[kawlyn.github.io/rx9070xt-loom-models](https://kawlyn.github.io/rx9070xt-loom-models/)**.

| Model | Load (s) | Essay dec (tok/s) | Code dec (tok/s) | 1k pp (tok/s) | 2k pp (tok/s) | 8k pp (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **gpt-oss-20b (`Q4_K_M`)**\* | **1.52** / 8.52 / 11.14 | **180.9** / 98.2 / 150.0 | **180.4** / 123.1 / 164.6 | **5,171** / 1,841 / 2,112 | **5,390** / 2,704 / 3,442 | **7,506** / 3,763 / 4,966 |
| **Gemma 4 12B MTP (`d=3`)** | **3.99** / 6.97 / 15.98 | **122.3** / 81.6 / 100.8 | **178.3** / 134.9 / 120.4 | **3,721** / 1,519 / 539 | **3,831** / 1,603 / 1,013 | **3,528** / 1,951 / 1,884 |
| **Ministral 3 14B (`Q4_K_M`)** | **2.03** / 4.67 / 7.24 | **66.1** / 55.5 / 52.5 | **66.0** / 55.7 / 51.9 | **3,905** / 3,794\*\* / 2,486 | **3,905** / 2,778 / 1,715 | **3,465** / 2,516 / 2,145 |
| **Hermes 4 14B (`Q4_K_M`)** | **2.55** / 64.1 / 9.35 | **61.7** / 50.7 / 61.5 | 61.3 / 54.4 / **61.9** | **3,295** / 2,229 / 1,965 | **3,594** / 2,168 / 1,560 | **3,127** / 2,140 / 1,913 |
| **Qwen3.5 9B (`Q6_K`)** | **2.54** / 5.02 / 8.76 | **74.2** / 66.6 / 70.4 | **73.7** / 68.1 / 71.9 | **5,885** / 1,897 / 1,895 | **5,967** / 2,130 / 2,236 | **5,705** / 2,616 / 2,895 |
| **Gemma 4 E4B MTP + Vision (`d=3`)** | **3.66** / 4.04 / 10.91 | **198.7** / 93.7 / 120.5 | **280.5** / 147.7 / 178.5 | **8,469** / 5,523 / 2,390 | **9,123** / 6,025 / 4,735 | **8,500** / 6,558 / 6,303 |
| **Qwen3.5 4B (`Q8_0`)** | **2.02** / 3.61 / 3.16 | **112.4** / 81.8 / 96.2 | **111.5** / 85.2 / 97.4 | **9,835** / 4,484 / 1,299 | **10,066** / 5,464 / 2,665 | **9,274** / 6,413 / 5,046 |
| **Mellum2.1 Instruct (`MXFP4_MOE`, `d=3`)**\*\*\* | **2.67** / 4.12 / 6.34 | **218.2** / 124.8 / 167.6 | **258.0** / 138.8 / 183.4 | **9,589** / 4,820 / 2,462 | **10,018** / 5,507 / 3,347 | **10,243** / 7,133 / 5,435 |

\* `gpt-oss-20b` benchmarked with `reasoning_effort=low`.
\*\* `llama.cpp` prepended the 533-token default Jinja system prompt for Ministral 3.
\*\*\* `Mellum2.1-12B-A2.5B-Instruct` compared against non-MTP `llama.cpp` ROCm & Vulkan `b12973`.

---

## Serving, Integrity & Efficiency Across Backends

Format: **Loom / ROCm / Vulkan** (where applicable), measured with `amdgpu` sysfs power/VRAM polling:

| Model | `N=4` Agg tok/s | Warm 8K TTFT (ms) | Power `tok/s/W` | Peak VRAM (GiB) | NIAH (2×3) | Usability (18) |
| :--- | ---: | ---: | ---: | ---: | :---: | :---: |
| **gpt-oss-20b** | **248.9** / 214.8 / 196.0 | 1,103 / 137 / **116** | 0.647 / 0.614 / **1.046** | 14.63 / **13.37** / 14.01 | **6/6** (`8K/38K`) | **18/18** |
| **Gemma 4 12B MTP** | **165.6** / 84.9 / 70.9 | 2,070 / **545** / 741 | 0.487 / 0.446 / **0.671** | 14.86 / **9.96** / 10.49 | **6/6** (`8K/11K`) | **18/18** |
| **Ministral 3 14B** | **170.0** / 111.4 / 111.3 | 2,159 / **62** / 76 | 0.217 / 0.187 / **0.326** | **12.67** / 14.43 / 15.10 | **6/6** (`8K/32K`) | 12/18 (`4/8` JT) |
| **Hermes 4 14B** | **142.5** / 97.5 / 129.2 | 2,320 / **56** / 70 | 0.198 / 0.182 / **0.229** | **13.59** / 14.49 / 15.00 | **6/6** (`8K/27K`) | **17/18** |
| **Qwen3.5 9B** | **205.5** / 129.9 / 126.1 | 1,259 / 376 / **323** | 0.242 / 0.256 / **0.279** | **10.30** / 10.64 / 10.94 | **6/6** (`8K/64K`) | **18/18** |
| **Gemma 4 E4B MTP + Vision** | **347.9** / 180.0 / 153.4 | 830 / 88 / **80** | 0.925 / 0.613 / **1.311** | 7.62 / **5.95** / 6.23 | **6/6** (`8K/32K`) | **18/18** |
| **Qwen3.5 4B** | **311.0** / 183.5 / 179.9 | 768 / **219** / 290 | 0.463 / 0.386 / **0.529** | **7.81** / 8.92 / 8.92 | **6/6** (`8K/64K`) | **17/18** |
| **Mellum2.1 Instruct** | 241.7 / **272.5** / 220.0 | 795 / **100** / 143 | 0.728 / 0.702 / **1.462** | 10.76 / **9.65** / 9.98 | **6/6** (`8K/64K`) | **16/18** (`8/8` JT) |

> **3-Way Takeaways on RX 9070 XT (`gfx1201`):**
> - **Where Loom wins:** Cold load (`1.5–4.0s`), prompt prefill (**`2×–4×` faster**, up to `10.2K tok/s`), single-user peak decode (`MTP` **`280.5 tok/s`**), and `N=4` concurrency (**7/8 models**, up to **`347.9 tok/s`**).
> - **Where Vulkan (`Mesa 26.3.2 RADV`) wins:** **Power efficiency (`tok/s/W`) on ALL 8 models** — hitting **`1.462 tok/s/W` (`115.5W`)** on `Mellum2.1`, **`1.311` (`101.2W`)** on `E4B`, and **`1.046` (`151.3W`)** on `gpt-oss-20b` — and beats ROCm HIP decode speed on 6 of 8 models! *(Note: disable implicit Vulkan layers like MangoHud via `VK_LOADER_LAYERS_DISABLE=~implicit~` for headless `llama-server`.)*
> - **Where ROCm & Vulkan both beat Loom `v0.3.0`:** Full 8K KV prefix caching (`6.5×–90.5×` warm speedup vs Loom's current `1,024t` chunk cap at `1.12–1.14×`).
> - **Integrity:** **48/48 Mini-NIAH Passkey Retrieval** (`8K` to `64K-1K`) and **0/144 `<think>` leaks**.

---

## Quick Start: Pull Models into Lemonade Server

```bash
lemonade pull Kawlyn/gpt-oss-20b-q4_k_m-loom
lemonade pull Kawlyn/gemma-4-12b-it-mtp-q4_k_m-loom
lemonade pull Kawlyn/ministral-3-14b-q4_k_m-loom
lemonade pull Kawlyn/hermes-4-14b-q4_k_m-loom
lemonade pull Kawlyn/qwen3.5-9b-q6_k-loom
lemonade pull Kawlyn/gemma-4-e4b-it-mtp-q4_k_m-loom
lemonade pull Kawlyn/qwen3.5-4b-q8_0-loom
lemonade pull Kawlyn/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp-loom
```

| Model | Hugging Face Bundle |
| :--- | :--- |
| **gpt-oss-20b** | [Kawlyn/gpt-oss-20b-q4_k_m-loom](https://huggingface.co/Kawlyn/gpt-oss-20b-q4_k_m-loom) |
| **Gemma 4 12B-it + MTP** | [Kawlyn/gemma-4-12b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-12b-it-mtp-q4_k_m-loom) |
| **Ministral 3 14B** | [Kawlyn/ministral-3-14b-q4_k_m-loom](https://huggingface.co/Kawlyn/ministral-3-14b-q4_k_m-loom) |
| **Hermes 4 14B** | [Kawlyn/hermes-4-14b-q4_k_m-loom](https://huggingface.co/Kawlyn/hermes-4-14b-q4_k_m-loom) |
| **Qwen3.5 9B (`Q6_K`)** | [Kawlyn/qwen3.5-9b-q6_k-loom](https://huggingface.co/Kawlyn/qwen3.5-9b-q6_k-loom) |
| **Gemma 4 E4B-it + MTP + Vision** *(8 GB ready)* | [Kawlyn/gemma-4-e4b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-e4b-it-mtp-q4_k_m-loom) |
| **Qwen3.5 4B (`Q8_0`)** *(8 GB ready)* | [Kawlyn/qwen3.5-4b-q8_0-loom](https://huggingface.co/Kawlyn/qwen3.5-4b-q8_0-loom) |
| **Mellum2.1-12B-A2.5B-Instruct** | [Kawlyn/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp-loom](https://huggingface.co/Kawlyn/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp-loom) |

---

## Archived Hugging Face Experiments

These 8 earlier ports were pruned from this repository's active Core 8 roster to keep maintenance focused as Loom evolves. **All 8 remain published and untouched on Hugging Face**, and their full benchmark numbers stay one click away inside the dashboard's **Archived / Extended History** drawer.

| Model | Quant / Size | Why Archived | Hugging Face Repo |
| :--- | :--- | :--- | :--- |
| **Mellum2.1-12B-A2.5B-Thinking** | `MXFP4_MOE` · 7.27 GB | Instruct kept in Core 8 (**258 vs 207 tok/s**) | [Kawlyn/mellum2.1-12b-a2.5b-thinking-mxfp4-mtp-loom](https://huggingface.co/Kawlyn/mellum2.1-12b-a2.5b-thinking-mxfp4-mtp-loom) |
| **Qwen3-14B** | `Q4_K_M` · 9.00 GB | Superseded by Hermes 4 14B & Qwen3.5 9B (`Q6_K`) | [Kawlyn/qwen3-14b-q4_k_m-loom](https://huggingface.co/Kawlyn/qwen3-14b-q4_k_m-loom) |
| **Ministral 3 14B (`Q6_K`)** | `Q6_K` · 11.09 GB | Half the ctx (16K vs 32K) & slower than `Q4_K_M` | [Kawlyn/ministral-3-14b-q6_k-loom](https://huggingface.co/Kawlyn/ministral-3-14b-q6_k-loom) |
| **Devstral Small 2 24B (`Q3_K_M`)** | `Q3_K_M` · 11.47 GB | Hits non-RDNA4 `q3_k` fallback matvec | [Kawlyn/devstral-small-2-24b-q3_k_m-loom](https://huggingface.co/Kawlyn/devstral-small-2-24b-q3_k_m-loom) |
| **Devstral Small 2 24B (`IQ4_XS`)** | `IQ4_XS` · 12.78 GB | Tight 10K `rows=1` headroom on 16 GB | [Kawlyn/devstral-small-2-24b-iq4_xs-loom](https://huggingface.co/Kawlyn/devstral-small-2-24b-iq4_xs-loom) |
| **Qwen3-Coder-REAP-25B-A3B** | `IQ4_XS` · 13.44 GB | Tight 8K `rows=1` ctx; eclipsed by Mellum2.1 & gpt-oss | [Kawlyn/qwen3-coder-reap-25b-a3b-iq4_xs-loom](https://huggingface.co/Kawlyn/qwen3-coder-reap-25b-a3b-iq4_xs-loom) |
| **Qwen3.8-27B** | `Q3_K_S` · 12.74 GB | Hits non-RDNA4 `q3_k` fallback matvec | [Kawlyn/qwen3.8-27b-q3_k_s-loom](https://huggingface.co/Kawlyn/qwen3.8-27b-q3_k_s-loom) |
| **Gemma 4 E2B-it + MTP** | `Q4_K_M` · 3.21 GB | Ultra-fast novelty (357 tok/s); E4B kept in Core 8 | [Kawlyn/gemma-4-e2b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-e2b-it-mtp-q4_k_m-loom) |

> **Deferred:** `GLM-4.7-Flash-REAP-23B-A3B` (`IQ4_XS`, 12.58 GB) — `loom-skills/starter` lacks `deepseek2` MLA kernels, and `loom-draft/unsloth-GLM-4.7-Flash-loom` hardcodes the 64-expert layout.
