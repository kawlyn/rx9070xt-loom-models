# RX 9070 XT (`gfx1201`, 16 GB) — Loom Models (Core 8 Roster)

Curated **AMD Loom** (`hrx-loom v0.3.0`) model bundles, validation logs, benchmarks vs `llama.cpp` ROCm `b12973`, and native Fish & Bash Lemonade deployment scripts tuned for the **AMD Radeon RX 9070 XT (`gfx1201`, 16 GB VRAM)** — plus verified `chat-8gb` presets on Slots 06–07 for 8 GB RDNA4 cards (e.g. RX 9060).

**[Interactive Benchmark Dashboard (Core 8 + v2 Serving/Integrity Tabs + Archive Drawer)](https://kawlyn.github.io/rx9070xt-loom-models/)** · Self-contained source in [`docs/index.html`](docs/index.html)

[![RX 9070 XT Core 8 Code Decode Throughput — Loom vs llama.cpp](docs/assets/core8-decode-speed.svg)](https://kawlyn.github.io/rx9070xt-loom-models/)

> Large `*.gguf` model weights are **not** committed to git; exact Hugging Face repositories, commit SHAs, file sizes, and SHA-256 digests are pinned in each model's `model.json` and `model.json.lock`. All 8 earlier experimental Hugging Face repos remain live and untouched — see the [Archived Hugging Face Experiments](#archived-hugging-face-experiments) table below (and the collapsible drawer on the dashboard).

---

## Hardware & Runtime Baseline

- **GPU:** AMD Radeon RX 9070 XT (`gfx1201`, Navi 48, 64 CUs, 15.92 GiB VRAM)
- **Host:** CachyOS Linux (`7.3.10-1-cachyos`), AMD Ryzen 7 255 w/ Radeon 780M iGPU (`gfx1103`), 29.15 GB RAM
- **Loom Runtime:** `hrx-loom 0.3.0` (commit `e2c41a720363911c04606ce0f4417e2d55630352`)
- **Lemonade Server:** `lemonade-server 2026.51.5` (`loom:hrx v0.3.0` backend)
- **Baseline Comparator:** `llama.cpp` ROCm `b12973` (TheRock `10.2.0` `gfx1201` runtime)

---

## Core 8 Roster (`gfx1201`, 16 GB VRAM)

| Slot | Model | Family & Architecture | Quant / Size | Verified `chat-16gb` | Role | Status |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **01** | **gpt-oss-20b** | OpenAI · Harmony MoE | `Q4_K_M` · 11.62 GB | `38,912 ctx · rows=4 · pf=1024` | Flagship coder & tool agent | Verified |
| **02** | **Gemma 4 12B-it + MTP** | Google · Dense + MTP | `Q4_K_M` · 7.59 GB | `12,288 ctx · rows=4 · d=3` | Daily driver *(text-only; see note)* | Verified · Text-only |
| **03** | **Ministral 3 14B** | Mistral · Dense (`mistral3`) | `Q4_K_M` · 8.24 GB | `32,768 ctx · rows=4 · pf=1024` | Predictable fast non-thinking instruct | Verified |
| **04** | **Hermes 4 14B** | Nous / Qwen3 · Dense ChatML | `Q4_K_M` · 9.00 GB | `27,648 ctx · rows=4 · pf=1024` | Low-refusal personal agent & hybrid `<think>` | Verified |
| **05** | **Qwen3.5 9B** | Alibaba · Gated DeltaNet | `Q6_K` · 7.46 GB | `65,536 ctx · rows=4 · pf=1024` | High-precision `Q6_K` & 64K long-context docs | Verified |
| **06** | **Gemma 4 E4B-it + MTP + Vision** | Google · PLE Streaming + MTP + `gemma4v` | `Q4_K_M` · 6.07 GB *(incl. `mmproj`)* | `32,768 ctx · d=3` *(+`chat-8gb`: `8K`)* | Ultra-fast vision edge router & 8 GB crossover | **Verified · +Vision** |
| **07** | **Qwen3.5 4B** | Alibaba · Pure `Q8_0` Hybrid | `Q8_0` · 4.48 GB | `65,536 ctx · rows=4` *(+`chat-8gb`: `32K`)* | Pure 8-bit precision & 8 GB 32K champ | Verified |
| **08** | **Mellum2.1-12B-A2.5B-Instruct** | JetBrains · 64-Exp MoE + MTP | `MXFP4_MOE` · 7.27 GB | `65,536 ctx · rows=4 · d=3` | Dedicated fast local coder (no-think) | **Verified · Locked** |

> **Vision Note (Slot 02 vs Slot 06):** Upstream `hrx-loom v0.3.0`'s `vision/add_vision.py` supports Gemma 4 vision **only** for `hidden in (1536, 2560)` (`E2B`/`E4B`), because 12B/26B/31B require bidirectional (non-causal) attention over image tokens on sliding-window layers. **Slot 02 (`Gemma 4 12B-it`)** stays text-only for now, while **Slot 06 (`Gemma 4 E4B-it`)** ships with full **`gemma4v` Vision (`mmproj-F16.gguf`)** verified on both `chat-16gb` (`0.74s`) and `chat-8gb` (`0.73s`).

> **Slot 08 Note:** Locked to **`Mellum2.1-12B-A2.5B-Instruct`** for peak non-reasoning coding speed (**258.0 tok/s** code decode vs `207.1 tok/s` for Thinking). The `Thinking` flavor remains live on Hugging Face in the Archived table below.

---

## Side-by-Side RX 9070 XT Benchmarks (Loom vs `llama.cpp` ROCm `b12973`)

> Explore interactively with architecture/quant/context slicers, speedup charts, scatter plots, and an **Archived History drawer** at **[kawlyn.github.io/rx9070xt-loom-models](https://kawlyn.github.io/rx9070xt-loom-models/)**.

| Slot | Model | Load (s) | Short TTFT (ms) | Essay dec (tok/s) | Code dec (tok/s) | 1k pp (tok/s) | 2k dec / pp (tok/s) | 8k pp (tok/s) | 8k dec (tok/s) |
| :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **01** | **gpt-oss-20b (`Q4_K_M`)**\* | **1.52** vs 8.52 | **55.7** vs 114.4 | **180.9** vs 98.2 | **180.4** vs 123.1 | **5,170.7** vs 1,841.2 | **166.8 / 5,390.1** vs 90.0 / 2,704.3 | **7,506.2** vs 3,762.9 | **153.0** vs 125.1 |
| **02** | **Gemma 4 12B MTP (`d=3`)** | **3.99** vs 6.97 | **29.9** vs 139.7 | **122.3** vs 81.6 | **178.3** vs 134.9 | **3,721.2** vs 1,518.8 | **108.2 / 3,831.2** vs 81.4 / 1,602.6 | **3,527.5** vs 1,950.9 | **69.2** vs 62.1 |
| **03** | **Ministral 3 14B (`Q4_K_M`)** | **2.03** vs 4.67 | **25.7** vs 46.5 | **66.1** vs 55.5 | **66.0** vs 55.7 | **3,904.5** vs 3,793.8\*\* | **61.4 / 3,905.3** vs 53.7 / 2,778.4 | **3,465.4** vs 2,516.1 | **55.6** vs 49.2 |
| **04** | **Hermes 4 14B (`Q4_K_M`)** | **2.55** vs 64.1 | **35.0** vs 66.7 | **61.7** vs 50.7 | **61.3** vs 54.4 | **3,294.6** vs 2,229.2 | **57.1 / 3,593.7** vs 52.2 / 2,168.0 | **3,126.9** vs 2,139.7 | **49.6** vs 47.7 |
| **05** | **Qwen3.5 9B (`Q6_K`)** | **2.54** vs 5.02 | **33.8** vs 185.4 | **74.2** vs 66.6 | **73.7** vs 68.1 | **5,884.5** vs 1,897.3 | **72.7 / 5,966.7** vs 67.2 / 2,129.8 | **5,705.3** vs 2,616.0 | **70.5** vs 65.6 |
| **06** | **Gemma 4 E4B MTP + Vision (`d=3`)** | **3.66** vs 4.04 | **16.9** vs 177.7 | **198.7** vs 93.7 | **280.5** vs 147.7 | **8,469.3** vs 5,522.8 | **172.4 / 9,122.9** vs 83.4 / 6,024.9 | **8,500.2** vs 6,558.1 | **183.6** vs 93.1 |
| **07** | **Qwen3.5 4B (`Q8_0`)** | **2.02** vs 3.61 | **16.5** vs 91.5 | **112.4** vs 81.8 | **111.5** vs 85.2 | **9,834.8** vs 4,484.3 | **109.3 / 10,066.0** vs 84.1 / 5,463.6 | **9,273.8** vs 6,413.4 | **104.4** vs 81.5 |
| **08** | **Mellum2.1 Instruct (`MXFP4_MOE`, `d=3`)**\*\*\* | **2.67** vs 4.12 | **48.9** vs 218.1 | **218.2** vs 124.8 | **258.0** vs 138.8 | **9,588.7** vs 4,820.3 | **180.5 / 10,018.2** vs 134.5 / 5,507.3 | **10,243.0** vs 7,132.9 | **181.9** vs 130.2 |

\* `gpt-oss-20b` benchmarked with `reasoning_effort=low`.
\*\* `llama.cpp` prepended the 533-token default Jinja system prompt for Ministral 3 (cached across `short`/`essay`/`code`); TTFT was `260.0 ms` (Loom) vs `408.0 ms` (`llama.cpp`).
\*\*\* `Mellum2.1-12B-A2.5B-Instruct` compared against `llama.cpp` ROCm `b12973` non-MTP. Hits **258.0 tok/s** code decode (**+85.9%**) and **11,665 tok/s** 8k-dec prefill.

Detailed per-model reports and JSON results live in `benchmarks/<model>/`. Re-run the full v2 suite locally with `./scripts/run-core8-v2.fish` (or `benchmarks/scripts/bench_v2.py` per model).

---

## Serving, Integrity & Efficiency (v2 Suite)

Measured directly against standalone `loom-serve` (`v0.3.0`) and `llama-server` ROCm `b12973` on RX 9070 XT (`gfx1201`) with `amdgpu` sysfs power/VRAM polling:

| Slot | Model | ITL p50 / p95 (ms) | `N=4` Agg tok/s (Loom vs `llama`) | Warm 8K TTFT (Loom vs `llama`) | NIAH (2×3) | Power (`tok/s/W` · Peak VRAM) | Usability (18) |
| :---: | :--- | ---: | ---: | ---: | :---: | :--- | :---: |
| **01** | **gpt-oss-20b** | **6.0 / 7.9** | **248.9** vs 214.8 | 1,103 (`1.13×`) vs **137 ms** (`13.5×`) | **6/6** (`8K/38K`) | **0.647** · 14.63 GiB | **18/18** |
| **02** | **Gemma 4 12B MTP** | 20.8 / 24.4 *(norm 7.9)* | **165.6** vs 84.9 | 2,070 (`1.13×`) vs **545 ms** (`9.9×`) | **6/6** (`8K/11K`) | **0.487** · 14.86 GiB | **18/18** |
| **03** | **Ministral 3 14B** | **16.2 / 18.5** | **170.0** vs 111.4 | 2,159 (`1.12×`) vs **62 ms** (`79.9×`) | **6/6** (`8K/32K`) | **0.217** · 12.67 GiB | 12/18 (`4/8` JT) |
| **04** | **Hermes 4 14B** | **17.2** / 32.4 | **142.5** vs 97.5 | 2,320 (`1.12×`) vs **56 ms** (`90.5×`) | **6/6** (`8K/27K`) | **0.198** · 13.59 GiB | **17/18** |
| **05** | **Qwen3.5 9B** | **13.8** / 40.5 | **205.5** vs 129.9 | 1,259 (`1.13×`) vs **376 ms** (`10.2×`) | **6/6** (`8K/64K`) | 0.242 · 10.30 GiB | **18/18** |
| **06** | **Gemma 4 E4B MTP + Vision** | 11.8 / 16.1 *(norm 5.3)* | **347.9** vs 180.0 | 830 (`1.13×`) vs **88 ms** (`17.5×`) | **6/6** (`8K/32K`) | **0.925** · 7.62 GiB | **18/18** |
| **07** | **Qwen3.5 4B** | **9.2** / 26.8 | **311.0** vs 183.5 | 768 (`1.14×`) vs **219 ms** (`7.3×`) | **6/6** (`8K/64K`) | **0.463** · 7.81 GiB | **17/18** |
| **08** | **Mellum2.1 Instruct** | 11.8 / 16.9 *(norm 5.0)* | 241.7 *(N=2: **250.6**)* vs **272.5** | 795 (`1.13×`) vs **100 ms** (`13.1×`) | **6/6** (`8K/64K`) | **0.728** · 10.76 GiB | **16/18** (`8/8` JT) |

> **Key v2 Findings:**
> - **48/48 Mini-NIAH Passkey Retrieval** across every Core 8 model at both `8K` and `max_ctx - 1K` (up to `64K-1K` on DeltaNet/Mellum2.1), plus **0/144 `<think>` leaks** across the 18-prompt Usability smoke suite (`4` models scored a perfect `18/18`).
> - **Prefix-Cache Gap:** `hrx-loom v0.3.0` currently reports `cached_tokens=1024` (reusing only the first prefill chunk, `1.12–1.14×` warm 8K speedup) vs full 8K KV caching in `llama.cpp` (`7.3×–90.5×`).
> - **MTP ITL Bursts:** Speculative models emit multiple tokens per step, so both raw chunk ITL and normalized per-token mean ITL (`5.0 ms` on Mellum2.1, `5.3 ms` on E4B, `7.9 ms` on 12B) are reported.
> - **PPL / Parity:** `loom-serve v0.3.0` performs device-side sampling without HTTP `logprobs` (`libloom_text_embed` only), so `ppl_probe.py` records `n/a` cleanly and tracks greedy continuation parity vs `llama.cpp` instead (`100%` on Qwen3.5-9B, `94.6%` on Qwen3.5-4B, `94.0%` on Mellum2.1, `93.8%` on E4B).

---

## Quick Start: Lemonade Server (Hugging Face Pull, Fish & Bash)

**Direct pull from Hugging Face (recommended):**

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

| Slot | Model | Hugging Face Loom Card |
| :---: | :--- | :--- |
| **01** | **gpt-oss-20b** | [Kawlyn/gpt-oss-20b-q4_k_m-loom](https://huggingface.co/Kawlyn/gpt-oss-20b-q4_k_m-loom) |
| **02** | **Gemma 4 12B-it + MTP** | [Kawlyn/gemma-4-12b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-12b-it-mtp-q4_k_m-loom) |
| **03** | **Ministral 3 14B** | [Kawlyn/ministral-3-14b-q4_k_m-loom](https://huggingface.co/Kawlyn/ministral-3-14b-q4_k_m-loom) |
| **04** | **Hermes 4 14B** | [Kawlyn/hermes-4-14b-q4_k_m-loom](https://huggingface.co/Kawlyn/hermes-4-14b-q4_k_m-loom) |
| **05** | **Qwen3.5 9B (`Q6_K`)** | [Kawlyn/qwen3.5-9b-q6_k-loom](https://huggingface.co/Kawlyn/qwen3.5-9b-q6_k-loom) |
| **06** | **Gemma 4 E4B-it + MTP + Vision** *(8 GB ready)* | [Kawlyn/gemma-4-e4b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-e4b-it-mtp-q4_k_m-loom) |
| **07** | **Qwen3.5 4B (`Q8_0`)** *(8 GB ready)* | [Kawlyn/qwen3.5-4b-q8_0-loom](https://huggingface.co/Kawlyn/qwen3.5-4b-q8_0-loom) |
| **08** | **Mellum2.1-12B-A2.5B-Instruct** | [Kawlyn/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp-loom](https://huggingface.co/Kawlyn/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp-loom) |

**Or deploy locally from this repo — Fish (zero-flag ergonomics):**

```fish
./scripts/deploy-gpt-oss-20b.fish
./scripts/deploy-gemma4-12b-mtp.fish
./scripts/deploy-ministral-3-14b.fish
./scripts/deploy-hermes-4-14b.fish
./scripts/deploy-qwen3.5-9b.fish
./scripts/deploy-gemma4-e4b-mtp.fish
./scripts/deploy-qwen3.5-4b.fish
./scripts/deploy-mellum2.1-instruct.fish

# Or deploy all 8 Core models
./scripts/deploy-all.fish
```

**Bash:**

```bash
./scripts/deploy-gpt-oss-20b.sh
./scripts/deploy-gemma4-12b-mtp.sh
./scripts/deploy-ministral-3-14b.sh
./scripts/deploy-hermes-4-14b.sh
./scripts/deploy-qwen3.5-9b.sh
./scripts/deploy-gemma4-e4b-mtp.sh
./scripts/deploy-qwen3.5-4b.sh
./scripts/deploy-mellum2.1-instruct.sh

# Or deploy all 8 Core models
./scripts/deploy-all.sh
```

> **Note (`lemond.service` `ProtectHome=yes`):** Deploy scripts place bundles in `/var/tmp/lemonade-extra-models` by default so `User=lemonade` can read them. Set `LEMONADE_EXTRA_MODELS_DIR` to override.

---

## Quick Start: Standalone Loom (`loom-serve`, No Lemonade)

### 1. Install `hrx-loom` and Hugging Face CLI

```bash
pip install "hrx-loom==0.3.0" huggingface_hub
```

### 2. Download pinned GGUF weights into each bundle's `parameter/` directory

```bash
# 01: gpt-oss-20b Q4_K_M (11.62 GB)
hf download unsloth/gpt-oss-20b-GGUF \
  gpt-oss-20b-Q4_K_M.gguf \
  --revision d449b42d93e1c2c7bda5312f5c25c8fb91dfa9b4 \
  --local-dir models/gpt-oss-20b-q4_k_m/parameter

# 02: Gemma 4 12B-it + Q8_0 MTP (7.59 GB)
hf download unsloth/gemma-4-12b-it-GGUF \
  gemma-4-12b-it-Q4_K_M.gguf mtp-gemma-4-12b-it.gguf \
  --revision fc034cfff751157913579611efad8462ac1be606 \
  --local-dir models/gemma-4-12b-it-mtp-q4_k_m/parameter

# 03: Ministral 3 14B Instruct 2512 Q4_K_M (8.24 GB)
hf download mistralai/Ministral-3-14B-Instruct-2512-GGUF \
  Ministral-3-14B-Instruct-2512-Q4_K_M.gguf \
  --revision 74fac473c43357d7fb2671713608183cc72496d0 \
  --local-dir models/ministral-3-14b-q4_k_m/parameter

# 04: Hermes 4 14B Q4_K_M (9.00 GB)
hf download bartowski/NousResearch_Hermes-4-14B-GGUF \
  NousResearch_Hermes-4-14B-Q4_K_M.gguf \
  --revision 0693c8f45031215d6734406947e6b43d1b3ee0de \
  --local-dir models/hermes-4-14b-q4_k_m/parameter

# 05: Qwen3.5 9B Q6_K (7.46 GB)
hf download unsloth/Qwen3.5-9B-GGUF \
  Qwen3.5-9B-Q6_K.gguf \
  --revision 3885219b6810b007914f3a7950a8d1b469d598a5 \
  --local-dir models/qwen3.5-9b-q6_k/parameter

# 06: Gemma 4 E4B-it + Q8_0 MTP + Vision mmproj (6.07 GB)
hf download unsloth/gemma-4-E4B-it-GGUF \
  gemma-4-E4B-it-Q4_K_M.gguf mtp-gemma-4-E4B-it.gguf mmproj-F16.gguf \
  --revision bfc15c382204943c3a8fff0c750b94ae2364d7a3 \
  --local-dir models/gemma-4-e4b-it-mtp-q4_k_m/parameter

# 07: Qwen3.5 4B Q8_0 (4.48 GB)
hf download unsloth/Qwen3.5-4B-GGUF \
  Qwen3.5-4B-Q8_0.gguf \
  --revision e87f176479d0855a907a41277aca2f8ee7a09523 \
  --local-dir models/qwen3.5-4b-q8_0/parameter

# 08: Mellum2.1-12B-A2.5B-Instruct MTP-MXFP4_MOE (7.27 GB)
hf download JetBrains/Mellum2.1-12B-A2.5B-Instruct-GGUF \
  mtp/Mellum2.1-12B-A2.5B-Instruct-MTP-MXFP4_MOE.gguf \
  --revision a7b59537ac5f9405d641b1dbef6ba3a6ba8c0ab1 \
  --local-dir models/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp/parameter
mv models/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp/parameter/mtp/Mellum2.1-12B-A2.5B-Instruct-MTP-MXFP4_MOE.gguf \
   models/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp/parameter/
rmdir models/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp/parameter/mtp
```

### 3. Pin the RX 9070 XT and launch `loom-serve`

```bash
HAL_AMD_GPU_ASSIGNMENT=linux_device:226:128 \
loom-serve \
  --model=models/<bundle>/model.json \
  --preset=chat-16gb \
  --device='amdgpu://?completion_spin_ns=4294967295' \
  --memory_bytes=15000000000 \
  --state_slab_bytes=4mib \
  --weight_slab_bytes=64mib \
  --listen=127.0.0.1:8080 \
  --workers=8
```

| Slot | Bundle directory | `model.id` for `/v1/chat/completions` | Notes |
| :---: | :--- | :--- | :--- |
| **01** | `models/gpt-oss-20b-q4_k_m` | `openai/gpt-oss-20b` | `"reasoning_effort": "low"` |
| **02** | `models/gemma-4-12b-it-mtp-q4_k_m` | `google/gemma-4-12B-it` | `"chat_template_kwargs": {"enable_thinking": false}` |
| **03** | `models/ministral-3-14b-q4_k_m` | `mistralai/Ministral-3-14B-Instruct-2512` | No thinking mode |
| **04** | `models/hermes-4-14b-q4_k_m` | `NousResearch/Hermes-4-14B` | ChatML; hybrid `<think>` |
| **05** | `models/qwen3.5-9b-q6_k` | `Qwen/Qwen3.5-9B` | `"chat_template_kwargs": {"enable_thinking": false}` |
| **06** | `models/gemma-4-e4b-it-mtp-q4_k_m` | `google/gemma-4-E4B-it` | **+Vision**; `chat-8gb` verified (`--memory_bytes=7500000000`) |
| **07** | `models/qwen3.5-4b-q8_0` | `Qwen/Qwen3.5-4B` | `chat-8gb` verified (`--memory_bytes=7500000000`) |
| **08** | `models/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp` | `JetBrains/Mellum2.1-12B-A2.5B-Instruct` | `thinking=never`; Hermes tool calling |

---

## Archived Hugging Face Experiments

These 8 earlier ports were pruned from this repository's active Core 8 roster to keep maintenance focused as Loom evolves. **All 8 remain published and untouched on Hugging Face**, and their full benchmark numbers stay one click away inside the dashboard's **Archived / Extended History** drawer.

| Model | Quant / Size | Why Archived | Hugging Face Repo |
| :--- | :--- | :--- | :--- |
| **Mellum2.1-12B-A2.5B-Thinking** | `MXFP4_MOE` · 7.27 GB | Instruct chosen for Slot 08 (**258 vs 207 tok/s**) | [Kawlyn/mellum2.1-12b-a2.5b-thinking-mxfp4-mtp-loom](https://huggingface.co/Kawlyn/mellum2.1-12b-a2.5b-thinking-mxfp4-mtp-loom) |
| **Qwen3-14B** | `Q4_K_M` · 9.00 GB | Superseded by Hermes 4 14B & Qwen3.5 9B (`Q6_K`) | [Kawlyn/qwen3-14b-q4_k_m-loom](https://huggingface.co/Kawlyn/qwen3-14b-q4_k_m-loom) |
| **Ministral 3 14B (`Q6_K`)** | `Q6_K` · 11.09 GB | Half the ctx (16K vs 32K) & slower than `Q4_K_M` | [Kawlyn/ministral-3-14b-q6_k-loom](https://huggingface.co/Kawlyn/ministral-3-14b-q6_k-loom) |
| **Devstral Small 2 24B (`Q3_K_M`)** | `Q3_K_M` · 11.47 GB | Hits non-RDNA4 `q3_k` fallback matvec | [Kawlyn/devstral-small-2-24b-q3_k_m-loom](https://huggingface.co/Kawlyn/devstral-small-2-24b-q3_k_m-loom) |
| **Devstral Small 2 24B (`IQ4_XS`)** | `IQ4_XS` · 12.78 GB | Tight 10K `rows=1` headroom on 16 GB | [Kawlyn/devstral-small-2-24b-iq4_xs-loom](https://huggingface.co/Kawlyn/devstral-small-2-24b-iq4_xs-loom) |
| **Qwen3-Coder-REAP-25B-A3B** | `IQ4_XS` · 13.44 GB | Tight 8K `rows=1` ctx; eclipsed by Mellum2.1 & gpt-oss | [Kawlyn/qwen3-coder-reap-25b-a3b-iq4_xs-loom](https://huggingface.co/Kawlyn/qwen3-coder-reap-25b-a3b-iq4_xs-loom) |
| **Qwen3.8-27B** | `Q3_K_S` · 12.74 GB | Hits non-RDNA4 `q3_k` fallback matvec | [Kawlyn/qwen3.8-27b-q3_k_s-loom](https://huggingface.co/Kawlyn/qwen3.8-27b-q3_k_s-loom) |
| **Gemma 4 E2B-it + MTP** | `Q4_K_M` · 3.21 GB | Ultra-fast novelty (357 tok/s); E4B kept for Slot 06 | [Kawlyn/gemma-4-e2b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-e2b-it-mtp-q4_k_m-loom) |

> **Deferred:** `GLM-4.7-Flash-REAP-23B-A3B` (`IQ4_XS`, 12.58 GB) — `loom-skills/starter` lacks `deepseek2` MLA kernels, and `loom-draft/unsloth-GLM-4.7-Flash-loom` hardcodes the 64-expert layout.
