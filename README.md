# RX 9070 XT (`gfx1201`, 16 GB) — Loom Models

Optimized **AMD Loom** (`hrx-loom v0.3.0`) model bundles, validation logs, benchmarks vs `llama.cpp` ROCm, and native Fish Lemonade deployment scripts specifically tuned for the **AMD Radeon RX 9070 XT (`gfx1201`, 16 GB VRAM)**.

**[Interactive Benchmark Dashboard (Charts & Slicers)](https://kawlyn.github.io/rx9070xt-loom-models/)** · Self-contained source in [`docs/index.html`](docs/index.html)

> Large `*.gguf` model weights are **not** committed to git; exact Hugging Face repositories, commit SHAs, file sizes, and SHA-256 digests are pinned in each model's `model.json` and `model.json.lock`.

---

## Hardware & Runtime Baseline

- **GPU:** AMD Radeon RX 9070 XT (`gfx1201`, Navi 48, 64 CUs, 15.92 GiB VRAM)
- **Host:** CachyOS Linux (`7.3.10-1-cachyos`), AMD Ryzen 7 255 w/ Radeon 780M iGPU (`gfx1103`), 29.15 GB RAM
- **Loom Runtime:** `hrx-loom 0.3.0` (commit `e2c41a720363911c04606ce0f4417e2d55630352`)
- **Lemonade Server:** `lemonade-server 2026.51.5` (`loom:hrx v0.3.0` backend)
- **Baseline Comparator:** `llama.cpp` ROCm `b12973` (TheRock `10.2.0` gfx1201 runtime)

---

## Conversion Matrix (16 GB VRAM)

| Model | Lemonade ID | Quant | Weights | Verified `chat-16gb` | Status | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Gemma 4 12B-it + MTP** | `Gemma-4-12B-it-MTP-Loom` | `Q4_K_M` + Q8_0 MTP | 7.59 GB | `ctx=12288, rows=4, depth=3` | **Completed & Verified** | 116/116 kernel tests; exact MTP parity |
| **Qwen3-14B** | `Qwen3-14B-Q4_K_M-Loom` | `Q4_K_M` | 9.00 GB | `ctx=27648, rows=4, prefill=1024` | **Completed & Verified** | Retargeted to `gfx1201-16gb`; exact code parity |
| **gpt-oss-20b** | `gpt-oss-20b-Q4_K_M-Loom` | `Q4_K_M` | 11.62 GB | `ctx=38912, rows=4, prefill=1024` | **Completed & Verified** | Harmony MoE; 181 tok/s decode, 7.5k tok/s pp |
| **Ministral 3 14B** | `Ministral-3-14B-Q4_K_M-Loom` | `Q4_K_M` | 8.24 GB | `ctx=32768, rows=4, prefill=1024` | **Completed & Verified** | New `mistral3` port (YaRN + `attn_temp_scale`); 77/77 kernel tests; exact 17.5k parity |
| **Ministral 3 14B (`Q6_K`)** | `Ministral-3-14B-Q6_K-Loom` | `Q6_K` | 11.09 GB | `ctx=16384, rows=4, prefill=1024` | **Completed & Verified** | Pure `q6_k` high-precision upgrade; 66/66 kernel tests; 2.38× faster 8k pp |
| **Devstral Small 2 24B** | `Devstral-Small-2-24B-Q3_K_M-Loom` | `Q3_K_M` | 11.47 GB | `ctx=14336, rows=4, prefill=1024` | **Completed & Verified** | `mistral3` port + `gen_llm.py` `%chbase` fix; 74/74 kernel tests; exact `p9k` parity |
| **Devstral Small 2 24B (`IQ4_XS`)** | `Devstral-Small-2-24B-IQ4_XS-Loom` | `IQ4_XS` | 12.78 GB | `ctx=10240, rows=1, prefill=512` | **Completed & Verified** | Fast native `iq4_xs` kernels (+31–33% dec vs `Q3_K_M`, 4.45× faster load) |
| **Qwen3-Coder-REAP-25B-A3B** | `Qwen3-Coder-REAP-25B-A3B-IQ4_XS-Loom` | `IQ4_XS` | 13.44 GB | `ctx=8192, rows=1, prefill=512` | **Completed & Verified** | REAP (`E=103`) MoE `gen_moe.py` patch; 69/69 kernel tests; +80% essay decode |
| **Qwen3.8-27B** | `Qwen3.8-27B-Q3_K_S-Loom` | `Q3_K_S` | 12.74 GB | `ctx=12288, rows=1, prefill=512` | **Completed & Verified** | Gated DeltaNet hybrid; 91/91 kernel tests; exact `code` parity |
| **Hermes 4 14B** | `Hermes-4-14B-Q4_K_M-Loom` | `Q4_K_M` | 9.00 GB | `ctx=27648, rows=4, prefill=1024` | **Completed & Verified** | Qwen3-14B native kernels + Hermes ChatML; 72/72 kernel tests; 25× faster load |
| **Qwen3.5 9B** | `Qwen3.5-9B-Q6_K-Loom` | `Q6_K` | 7.46 GB | `ctx=65536, rows=4, prefill=1024` | **Completed & Verified** | Gated DeltaNet hybrid; 73/73 kernel tests; full 64K ctx, 6.5k tok/s pp |
| **Qwen3.5 4B** | `Qwen3.5-4B-Q8_0-Loom` | `Q8_0` | 4.48 GB | `ctx=65536, rows=4, prefill=1024` *(+`chat-8gb`: `32K`)* | **Completed & Verified** | Pure 8-bit hybrid; 70/70 kernel tests; 112 tok/s dec, 10.6k pp; 8 GB RX 9060 ready |
| **Gemma 4 E4B-it + MTP** | `Gemma-4-E4B-it-MTP-Loom` | `Q4_K_M` + Q8_0 MTP | 5.08 GB | `ctx=32768, rows=4, d=3` *(+`chat-8gb`: `8K`)* | **Completed & Verified** | PLE streaming + MTP; 132/132 tests; 199–281 tok/s dec, 9.7k pp; 8 GB ready |
| **Gemma 4 E2B-it + MTP** | `Gemma-4-E2B-it-MTP-Loom` | `Q4_K_M` + Q8_0 MTP | 3.21 GB | `ctx=32768, rows=4, d=3` *(+`chat-8gb`: `32K`)* | **Completed & Verified** | PLE streaming + MTP; 154/154 tests; 247–357 tok/s dec, 16.1k pp; 8 GB ready |
| **GLM-4.7-Flash-REAP-23B-A3B** | — | `IQ4_XS` | 12.58 GB | — | Deferred | `loom-skills/starter` lacks `deepseek2` MLA kernels; `loom-draft` IR hardcodes 64-expert layout |

---

## Side-by-Side RX 9070 XT Benchmarks (Loom vs `llama.cpp` ROCm `b12973`)

> Explore interactively with architecture/quant/context slicers, speedup charts, and tradeoff scatter plots at **[kawlyn.github.io/rx9070xt-loom-models](https://kawlyn.github.io/rx9070xt-loom-models/)**.

| Model | Load (s) | Short TTFT (ms) | Essay dec (tok/s) | Code dec (tok/s) | 1k pp (tok/s) | 2k dec / pp (tok/s) | 8k pp (tok/s) | 8k dec (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Gemma 4 12B MTP (`d=3`)** | **3.99** vs 6.97 | **29.9** vs 139.7 | **122.3** vs 81.6 | **178.3** vs 134.9 | **3,721.2** vs 1,518.8 | **108.2 / 3,831.2** vs 81.4 / 1,602.6 | **3,527.5** vs 1,950.9 | **69.2** vs 62.1 |
| **Qwen3-14B (`Q4_K_M`)** | **2.05** vs 5.83 | **47.3** vs 109.0 | **62.3** vs 54.0 | **62.3** vs 55.3 | **3,650.6** vs 2,244.5 | **57.8 / 3,592.8** vs 52.6 / 2,145.5 | **3,131.5** vs 2,156.4 | **52.3** vs 47.0 |
| **gpt-oss-20b (`Q4_K_M`)**\* | **1.52** vs 8.52 | **55.7** vs 114.4 | **180.9** vs 98.2 | **180.4** vs 123.1 | **5,170.7** vs 1,841.2 | **166.8 / 5,390.1** vs 90.0 / 2,704.3 | **7,506.2** vs 3,762.9 | **153.0** vs 125.1 |
| **Ministral 3 14B (`Q4_K_M`)** | **2.03** vs 4.67 | **25.7** vs 46.5 | **66.1** vs 55.5 | **66.0** vs 55.7 | **3,904.5** vs 3,793.8\*\* | **61.4 / 3,905.3** vs 53.7 / 2,778.4 | **3,465.4** vs 2,516.1 | **55.6** vs 49.2 |
| **Ministral 3 14B (`Q6_K`)** | **2.52** vs 5.65 | **36.9** vs 44.0 | **46.7** vs 43.7 | **46.9** vs 44.2 | **3,659.6** vs 2,443.5 | **44.3 / 3,659.0** vs 43.0 / 1,857.3 | **3,266.9** vs 1,656.2 | **41.0** vs 40.0 |
| **Devstral Small 2 24B (`Q3_K_M`)**\*\*\* | **4.08** vs 30.94 | 135.3 vs 56.8 | 32.5 vs 41.6 | 32.8 vs 41.7 | 938.6 vs 2,258.2 | 31.4 / 943.2 vs 40.4 / 1,717.7 | 880.8 vs 1,587.7 | 29.5 vs 37.9 |
| **Devstral Small 2 24B (`IQ4_XS`)** | **2.03** vs 9.03 | 130.8 vs 54.5 | **43.2** vs 39.7 | **43.0** vs 39.6 | 1,080.3 vs 2,821.7 | **40.9** / 1,077.9 vs 38.6 / 2,131.9 | 1,114.3 vs 1,941.0 | — |
| **Qwen3-Coder-REAP-25B-A3B (`IQ4_XS`)** | **2.03** vs 10.53 | **62.8** vs 73.3 | **155.4** vs 86.3 | **153.6** vs 97.9 | **5,419.1** vs 4,957.7 | **130.1 / 5,531.6** vs 93.4 / 4,706.8 | — | — |
| **Qwen3.8-27B (`Q3_K_S`)**\*\*\* | **2.60** vs 7.43 | **427.1** vs 483.5 | 24.8 vs 35.1 | 24.7 vs 35.4 | 656.6 vs 807.7 | 24.4 / 653.4 vs 35.1 / 971.2 | 689.8 vs 1,155.8 | 23.9 vs 34.2 |
| **Hermes 4 14B (`Q4_K_M`)** | **2.55** vs 64.1 | **35.0** vs 66.7 | **61.7** vs 50.7 | **61.3** vs 54.4 | **3,294.6** vs 2,229.2 | **57.1 / 3,593.7** vs 52.2 / 2,168.0 | **3,126.9** vs 2,139.7 | **49.6** vs 47.7 |
| **Qwen3.5 9B (`Q6_K`)** | **2.54** vs 5.02 | **33.8** vs 185.4 | **74.2** vs 66.6 | **73.7** vs 68.1 | **5,884.5** vs 1,897.3 | **72.7 / 5,966.7** vs 67.2 / 2,129.8 | **5,705.3** vs 2,616.0 | **70.5** vs 65.6 |
| **Qwen3.5 4B (`Q8_0`)** | **2.02** vs 3.61 | **16.5** vs 91.5 | **112.4** vs 81.8 | **111.5** vs 85.2 | **9,834.8** vs 4,484.3 | **109.3 / 10,066.0** vs 84.1 / 5,463.6 | **9,273.8** vs 6,413.4 | **104.4** vs 81.5 |
| **Gemma 4 E4B MTP (`d=3`)** | **3.66** vs 4.04 | **16.9** vs 177.7 | **198.7** vs 93.7 | **280.5** vs 147.7 | **8,469.3** vs 5,522.8 | **172.4 / 9,122.9** vs 83.4 / 6,024.9 | **8,500.2** vs 6,558.1 | **183.6** vs 93.1 |
| **Gemma 4 E2B MTP (`d=3`)** | **3.22** vs 3.42 | **11.0** vs 191.1 | **247.0** vs 103.1 | **357.4** vs 163.0 | **13,691.2** vs 10,719.8 | **199.4 / 15,338.3** vs 96.8 / 12,311.9 | **14,245.8** vs 13,262.6 | **289.6** vs 127.6 |

\* `gpt-oss-20b` benchmarked with `reasoning_effort=low`.
\*\* `llama.cpp` prepended the 533-token default Jinja system prompt for Ministral 3 (cached across `short`/`essay`/`code`); TTFT was `260.0 ms` (Loom) vs `408.0 ms` (`llama.cpp`).
\*\*\* Dense `q3_k` builds currently hit Loom `v0.3.0` starter non-RDNA4 fallback matvecs (`g_mv_q3_k_*_r*`), so decode/prefill trail `llama.cpp` ROCm despite exact greedy parity and 2.9–7.6× faster cold loads. By contrast, `Q4_K_M`, `IQ4_XS`, and `MXFP4` hit fast native Loom kernels (e.g. `Qwen3-Coder-REAP-25B-A3B` `IQ4_XS` achieves **+80.1%** essay / **+56.9%** code decode and **5.2×** faster load). For `Devstral Small 2 24B`, `llama.cpp` also cached the default 552-token system prompt across `short`/`essay`/`code`.

> **Note on `GLM-4.7-Flash-REAP-23B-A3B` (`IQ4_XS`, 12.58 GB):** Deferred for now — `loom-skills/starter` lacks `deepseek2` MLA kernels, and `loom-draft/unsloth-GLM-4.7-Flash-loom`'s 17 MB IR hardcodes the 64-expert `UD-Q4_K_XL` layout.

Detailed per-model reports and JSON results live in `benchmarks/<model>/`.

---

## Quick Start: Lemonade Server (Hugging Face Pull, Fish & Bash)

**Direct pull from Hugging Face (recommended):**

```bash
lemonade pull Kawlyn/gemma-4-12b-it-mtp-q4_k_m-loom
lemonade pull Kawlyn/qwen3-14b-q4_k_m-loom
lemonade pull Kawlyn/gpt-oss-20b-q4_k_m-loom
lemonade pull Kawlyn/ministral-3-14b-q4_k_m-loom
lemonade pull Kawlyn/devstral-small-2-24b-q3_k_m-loom
lemonade pull Kawlyn/qwen3-coder-reap-25b-a3b-iq4_xs-loom
lemonade pull Kawlyn/qwen3.8-27b-q3_k_s-loom
lemonade pull Kawlyn/hermes-4-14b-q4_k_m-loom
lemonade pull Kawlyn/qwen3.5-9b-q6_k-loom
lemonade pull Kawlyn/ministral-3-14b-q6_k-loom
lemonade pull Kawlyn/devstral-small-2-24b-iq4_xs-loom
lemonade pull Kawlyn/qwen3.5-4b-q8_0-loom
lemonade pull Kawlyn/gemma-4-e4b-it-mtp-q4_k_m-loom
lemonade pull Kawlyn/gemma-4-e2b-it-mtp-q4_k_m-loom
```

| Model | Hugging Face Loom Card |
| :--- | :--- |
| **Gemma 4 12B-it + MTP** | [Kawlyn/gemma-4-12b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-12b-it-mtp-q4_k_m-loom) |
| **Gemma 4 E4B-it + MTP** *(8 GB ready)* | [Kawlyn/gemma-4-e4b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-e4b-it-mtp-q4_k_m-loom) |
| **Gemma 4 E2B-it + MTP** *(8 GB ready)* | [Kawlyn/gemma-4-e2b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-e2b-it-mtp-q4_k_m-loom) |
| **Qwen3-14B** | [Kawlyn/qwen3-14b-q4_k_m-loom](https://huggingface.co/Kawlyn/qwen3-14b-q4_k_m-loom) |
| **gpt-oss-20b** | [Kawlyn/gpt-oss-20b-q4_k_m-loom](https://huggingface.co/Kawlyn/gpt-oss-20b-q4_k_m-loom) |
| **Ministral 3 14B (`Q4_K_M`)** | [Kawlyn/ministral-3-14b-q4_k_m-loom](https://huggingface.co/Kawlyn/ministral-3-14b-q4_k_m-loom) |
| **Ministral 3 14B (`Q6_K`)** | [Kawlyn/ministral-3-14b-q6_k-loom](https://huggingface.co/Kawlyn/ministral-3-14b-q6_k-loom) |
| **Devstral Small 2 24B (`Q3_K_M`)** | [Kawlyn/devstral-small-2-24b-q3_k_m-loom](https://huggingface.co/Kawlyn/devstral-small-2-24b-q3_k_m-loom) |
| **Devstral Small 2 24B (`IQ4_XS`)** | [Kawlyn/devstral-small-2-24b-iq4_xs-loom](https://huggingface.co/Kawlyn/devstral-small-2-24b-iq4_xs-loom) |
| **Qwen3-Coder-REAP-25B-A3B** | [Kawlyn/qwen3-coder-reap-25b-a3b-iq4_xs-loom](https://huggingface.co/Kawlyn/qwen3-coder-reap-25b-a3b-iq4_xs-loom) |
| **Qwen3.8-27B** | [Kawlyn/qwen3.8-27b-q3_k_s-loom](https://huggingface.co/Kawlyn/qwen3.8-27b-q3_k_s-loom) |
| **Hermes 4 14B** | [Kawlyn/hermes-4-14b-q4_k_m-loom](https://huggingface.co/Kawlyn/hermes-4-14b-q4_k_m-loom) |
| **Qwen3.5 9B** | [Kawlyn/qwen3.5-9b-q6_k-loom](https://huggingface.co/Kawlyn/qwen3.5-9b-q6_k-loom) |
| **Qwen3.5 4B (`Q8_0`)** *(8 GB ready)* | [Kawlyn/qwen3.5-4b-q8_0-loom](https://huggingface.co/Kawlyn/qwen3.5-4b-q8_0-loom) |

**Or deploy locally from this repo — Fish:**

```fish
# Deploy any single model (zero-flag ergonomics)
./scripts/deploy-gemma4-12b-mtp.fish
./scripts/deploy-qwen3-14b.fish
./scripts/deploy-gpt-oss-20b.fish
./scripts/deploy-ministral-3-14b.fish
./scripts/deploy-ministral-3-14b-q6_k.fish
./scripts/deploy-devstral-small-2-24b.fish
./scripts/deploy-devstral-small-2-24b-iq4_xs.fish
./scripts/deploy-qwen3-coder-reap-25b.fish
./scripts/deploy-qwen3.8-27b.fish
./scripts/deploy-hermes-4-14b.fish
./scripts/deploy-qwen3.5-9b.fish
./scripts/deploy-qwen3.5-4b.fish
./scripts/deploy-gemma4-e4b-mtp.fish
./scripts/deploy-gemma4-e2b-mtp.fish

# Or deploy all fourteen
./scripts/deploy-all.fish
```

**Bash:**

```bash
# Deploy any single model (zero-flag ergonomics)
./scripts/deploy-gemma4-12b-mtp.sh
./scripts/deploy-qwen3-14b.sh
./scripts/deploy-gpt-oss-20b.sh
./scripts/deploy-ministral-3-14b.sh
./scripts/deploy-ministral-3-14b-q6_k.sh
./scripts/deploy-devstral-small-2-24b.sh
./scripts/deploy-devstral-small-2-24b-iq4_xs.sh
./scripts/deploy-qwen3-coder-reap-25b.sh
./scripts/deploy-qwen3.8-27b.sh
./scripts/deploy-hermes-4-14b.sh
./scripts/deploy-qwen3.5-9b.sh
./scripts/deploy-qwen3.5-4b.sh
./scripts/deploy-gemma4-e4b-mtp.sh
./scripts/deploy-gemma4-e2b-mtp.sh

# Or deploy all fourteen
./scripts/deploy-all.sh
```

> **Note (`lemond.service` `ProtectHome=yes`):** Deploy scripts place bundles in `/var/tmp/lemonade-extra-models` by default so `User=lemonade` can read them. Set `LEMONADE_EXTRA_MODELS_DIR` to override.

---

## Quick Start: Standalone Loom (`loom-serve`, No Lemonade)

You can run any bundle directly with `loom-serve` without Lemonade Server.

### 1. Install `hrx-loom` and Hugging Face CLI

```bash
pip install "hrx-loom==0.3.0" huggingface_hub
# (or with uv: uv pip install "hrx-loom==0.3.0" huggingface_hub)
```

### 2. Download pinned GGUF weights into each bundle's `parameter/` directory

```bash
# Gemma 4 12B-it + Q8_0 MTP (7.59 GB)
hf download unsloth/gemma-4-12b-it-GGUF \
  gemma-4-12b-it-Q4_K_M.gguf mtp-gemma-4-12b-it.gguf \
  --revision fc034cfff751157913579611efad8462ac1be606 \
  --local-dir models/gemma-4-12b-it-mtp-q4_k_m/parameter

# Qwen3-14B Q4_K_M (9.00 GB)
hf download ggml-org/Qwen3-14B-GGUF \
  Qwen3-14B-Q4_K_M.gguf \
  --revision af3732ec4e23a1dfff21a0479cd3545ace763e38 \
  --local-dir models/qwen3-14b-q4_k_m/parameter

# gpt-oss-20b Q4_K_M (11.62 GB)
hf download unsloth/gpt-oss-20b-GGUF \
  gpt-oss-20b-Q4_K_M.gguf \
  --revision d449b42d93e1c2c7bda5312f5c25c8fb91dfa9b4 \
  --local-dir models/gpt-oss-20b-q4_k_m/parameter

# Ministral 3 14B Instruct 2512 Q4_K_M (8.24 GB)
hf download mistralai/Ministral-3-14B-Instruct-2512-GGUF \
  Ministral-3-14B-Instruct-2512-Q4_K_M.gguf \
  --revision 74fac473c43357d7fb2671713608183cc72496d0 \
  --local-dir models/ministral-3-14b-q4_k_m/parameter

# Devstral Small 2 24B Instruct 2512 Q3_K_M (11.47 GB)
hf download unsloth/Devstral-Small-2-24B-Instruct-2512-GGUF \
  Devstral-Small-2-24B-Instruct-2512-Q3_K_M.gguf \
  --revision 6e458b8add42681bfd023de5eab93637694aaf82 \
  --local-dir models/devstral-small-2-24b-q3_k_m/parameter

# Qwen3-Coder-REAP-25B-A3B IQ4_XS (13.44 GB)
hf download bartowski/cerebras_Qwen3-Coder-REAP-25B-A3B-GGUF \
  cerebras_Qwen3-Coder-REAP-25B-A3B-IQ4_XS.gguf \
  --revision c279f99e1b6bd4b4afd300c07d4cb0614c67452b \
  --local-dir models/qwen3-coder-reap-25b-a3b-iq4_xs/parameter

# Qwen3.8-27B Q3_K_S (12.74 GB)
hf download bartowski/Qwen3.8-27B-GGUF \
  Qwen3.8-27B-Q3_K_S.gguf \
  --revision 87410e7b9a5c21e6ca70c0c9cc5237de909fe621 \
  --local-dir models/qwen3.8-27b-q3_k_s/parameter

# Hermes 4 14B Q4_K_M (9.00 GB)
hf download bartowski/NousResearch_Hermes-4-14B-GGUF \
  NousResearch_Hermes-4-14B-Q4_K_M.gguf \
  --revision 0693c8f45031215d6734406947e6b43d1b3ee0de \
  --local-dir models/hermes-4-14b-q4_k_m/parameter

# Qwen3.5 9B Q6_K (7.46 GB)
hf download unsloth/Qwen3.5-9B-GGUF \
  Qwen3.5-9B-Q6_K.gguf \
  --revision 3885219b6810b007914f3a7950a8d1b469d598a5 \
  --local-dir models/qwen3.5-9b-q6_k/parameter

# Ministral 3 14B Instruct 2512 Q6_K (11.09 GB)
hf download unsloth/Ministral-3-14B-Instruct-2512-GGUF \
  Ministral-3-14B-Instruct-2512-Q6_K.gguf \
  --revision 9b948841b705cc11285ff274b84ba6c885908b19 \
  --local-dir models/ministral-3-14b-q6_k/parameter

# Devstral Small 2 24B Instruct 2512 IQ4_XS (12.78 GB)
hf download unsloth/Devstral-Small-2-24B-Instruct-2512-GGUF \
  Devstral-Small-2-24B-Instruct-2512-IQ4_XS.gguf \
  --revision 6e458b8add42681bfd023de5eab93637694aaf82 \
  --local-dir models/devstral-small-2-24b-iq4_xs/parameter

# Qwen3.5 4B Q8_0 (4.48 GB)
hf download unsloth/Qwen3.5-4B-GGUF \
  Qwen3.5-4B-Q8_0.gguf \
  --revision e87f176479d0855a907a41277aca2f8ee7a09523 \
  --local-dir models/qwen3.5-4b-q8_0/parameter

# Gemma 4 E4B-it + Q8_0 MTP (5.08 GB)
hf download unsloth/gemma-4-E4B-it-GGUF \
  gemma-4-E4B-it-Q4_K_M.gguf mtp-gemma-4-E4B-it.gguf \
  --revision bfc15c382204943c3a8fff0c750b94ae2364d7a3 \
  --local-dir models/gemma-4-e4b-it-mtp-q4_k_m/parameter

# Gemma 4 E2B-it + Q8_0 MTP (3.21 GB)
hf download unsloth/gemma-4-E2B-it-GGUF \
  gemma-4-E2B-it-Q4_K_M.gguf mtp-gemma-4-E2B-it.gguf \
  --revision 0314792d7f1f7e229411f620751375812bb9faf2 \
  --local-dir models/gemma-4-e2b-it-mtp-q4_k_m/parameter
```

### 3. Pin the RX 9070 XT (hybrid iGPU + dGPU systems)

Check which `/dev/dri/renderD*` node belongs to your 16 GB RX 9070 XT so Loom does not pick an iGPU:

```bash
for c in /sys/class/drm/card*/device; do
  echo "$c: $(cat "$c/mem_info_vram_total" 2>/dev/null) bytes"
done
ls -l /dev/dri/renderD*
```

On this host, `renderD128` (major `226`, minor `128`) is the RX 9070 XT (`17,095,983,104` bytes), so set `HAL_AMD_GPU_ASSIGNMENT=linux_device:226:128` (adjust the minor number if yours differs).

### 4. Launch `loom-serve` directly

Replace `<bundle>` with `gemma-4-12b-it-mtp-q4_k_m`, `qwen3-14b-q4_k_m`, `gpt-oss-20b-q4_k_m`, `ministral-3-14b-q4_k_m`, `ministral-3-14b-q6_k`, `devstral-small-2-24b-q3_k_m`, `devstral-small-2-24b-iq4_xs`, `qwen3-coder-reap-25b-a3b-iq4_xs`, `qwen3.8-27b-q3_k_s`, `hermes-4-14b-q4_k_m`, or `qwen3.5-9b-q6_k`:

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

> Equivalent Fish prefix: `env HAL_AMD_GPU_ASSIGNMENT=linux_device:226:128 loom-serve ...`

### 5. Check readiness and query the OpenAI-compatible API

```bash
curl -s http://127.0.0.1:8080/v1/status | jq '.data[].loom.registration'
```

| Bundle directory | `model.id` for `/v1/chat/completions` | Low-latency option |
| :--- | :--- | :--- |
| `models/gemma-4-12b-it-mtp-q4_k_m` | `google/gemma-4-12B-it` | `"chat_template_kwargs": {"enable_thinking": false}` |
| `models/qwen3-14b-q4_k_m` | `Qwen/Qwen3-14B` | `"chat_template_kwargs": {"enable_thinking": false}` |
| `models/gpt-oss-20b-q4_k_m` | `openai/gpt-oss-20b` | `"reasoning_effort": "low"` |
| `models/ministral-3-14b-q4_k_m` | `mistralai/Ministral-3-14B-Instruct-2512` | None needed (no thinking mode) |
| `models/ministral-3-14b-q6_k` | `mistralai/Ministral-3-14B-Instruct-2512` | None needed (no thinking mode) |
| `models/devstral-small-2-24b-q3_k_m` | `mistralai/Devstral-Small-2-24B-Instruct-2512` | None needed (no thinking mode) |
| `models/devstral-small-2-24b-iq4_xs` | `mistralai/Devstral-Small-2-24B-Instruct-2512` | None needed (no thinking mode) |
| `models/qwen3-coder-reap-25b-a3b-iq4_xs` | `cerebras/Qwen3-Coder-REAP-25B-A3B` | None needed (no thinking mode) |
| `models/qwen3.8-27b-q3_k_s` | `Qwen/Qwen3.8-27B` | `"chat_template_kwargs": {"enable_thinking": false}` |
| `models/hermes-4-14b-q4_k_m` | `NousResearch/Hermes-4-14B` | None needed (ChatML; hybrid `<think>`) |
| `models/qwen3.5-9b-q6_k` | `Qwen/Qwen3.5-9B` | `"chat_template_kwargs": {"enable_thinking": false}` |
| `models/qwen3.5-4b-q8_0` | `Qwen/Qwen3.5-4B` | `"chat_template_kwargs": {"enable_thinking": false}` (`--preset=chat-8gb --memory_bytes=7500000000` for 8 GB RX 9060) |
| `models/gemma-4-e4b-it-mtp-q4_k_m` | `google/gemma-4-E4B-it` | `"chat_template_kwargs": {"enable_thinking": false}` (`--preset=chat-8gb --memory_bytes=7500000000` for 8 GB RX 9060) |
| `models/gemma-4-e2b-it-mtp-q4_k_m` | `google/gemma-4-E2B-it` | `"chat_template_kwargs": {"enable_thinking": false}` (`--preset=chat-8gb --memory_bytes=7500000000` for 8 GB RX 9060) |

Example chat completion request:

```bash
curl -s http://127.0.0.1:8080/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "Qwen/Qwen3-14B",
    "messages": [{"role": "user", "content": "What is the capital of France? One word."}],
    "temperature": 0,
    "chat_template_kwargs": {"enable_thinking": false}
  }' | jq '.choices[0].message.content'
```

---

## Repository Layout

```text
rx9070xt-loom-models/
├── README.md
├── docs/
│   └── conversion-guide.md
├── models/
│   ├── gemma-4-12b-it-mtp-q4_k_m/
│   ├── qwen3-14b-q4_k_m/
│   ├── gpt-oss-20b-q4_k_m/
│   ├── ministral-3-14b-q4_k_m/          # includes kit-patches/ (mistral3.loom, cfg.json, sizing.json)
│   ├── ministral-3-14b-q6_k/            # pure Q6_K high-precision build
│   ├── devstral-small-2-24b-q3_k_m/     # mistral3 port + gen_llm.py %chbase fix
│   ├── devstral-small-2-24b-iq4_xs/     # fast native IQ4_XS build (+31–33% dec vs Q3_K_M)
│   ├── qwen3-coder-reap-25b-a3b-iq4_xs/ # REAP E=103 gen_moe.py patch
│   ├── qwen3.8-27b-q3_k_s/              # Gated DeltaNet hybrid
│   ├── hermes-4-14b-q4_k_m/             # Qwen3-14B kernels + Hermes ChatML
│   └── qwen3.5-9b-q6_k/                 # Gated DeltaNet hybrid, Q6_K, 64K ctx
├── benchmarks/
│   ├── scripts/                         # bench_model.py, ctx_probe.py, e2e_model.py
│   ├── gemma-4-12b-it-mtp/
│   ├── qwen3-14b/
│   ├── gpt-oss-20b/
│   ├── ministral-3-14b/
│   ├── ministral-3-14b-q6_k/
│   ├── devstral-small-2-24b/
│   ├── devstral-small-2-24b-iq4_xs/
│   ├── qwen3-coder-reap-25b/
│   ├── qwen3.8-27b/
│   ├── hermes-4-14b/
│   └── qwen3.5-9b/
└── scripts/
    ├── deploy-gemma4-12b-mtp.{fish,sh}
    ├── deploy-qwen3-14b.{fish,sh}
    ├── deploy-gpt-oss-20b.{fish,sh}
    ├── deploy-ministral-3-14b.{fish,sh}
    ├── deploy-ministral-3-14b-q6_k.{fish,sh}
    ├── deploy-devstral-small-2-24b.{fish,sh}
    ├── deploy-devstral-small-2-24b-iq4_xs.{fish,sh}
    ├── deploy-qwen3-coder-reap-25b.{fish,sh}
    ├── deploy-qwen3.8-27b.{fish,sh}
    ├── deploy-hermes-4-14b.{fish,sh}
    ├── deploy-qwen3.5-9b.{fish,sh}
    └── deploy-all.{fish,sh}
```
