# Lemonade Server on RX 9070 XT (16 GB) — Multi-Backend Model Benchmarks

Using **Lemonade Server** on off-the-shelf AMD gaming hardware (**AMD Radeon RX 9070 XT**, `gfx1201`, 16 GB VRAM — plus verified `chat-8gb` presets on `Gemma 4 E4B-it`, `Qwen3.5 4B`, and `Ling-mini-2.0` for 8 GB cards & RDNA3 APUs) to run a curated **Core Roster** across three backends: **Loom (`hrx-loom v0.3.0`)**, **`llama.cpp` ROCm (`b12973`)**, and **`llama.cpp` Vulkan (`b12973`, Mesa RADV)**.

**[Interactive Multi-Backend Dashboard (RX 9070 XT · Radeon 780M · Legion Go Z1E)](https://kawlyn.github.io/rx9070xt-loom-models/)** · Self-contained source in [`docs/index.html`](docs/index.html)

> **Built In-House:** Every `.loom` bundle in this repository (and all 18 `Kawlyn/*-loom` repos on Hugging Face) was **compiled, tuned, and verified from scratch** on consumer AMD hardware — shipping dual **`@rdna4` (`gfx1201`) + `@rdna3` (`gfx1103`)** kernels, custom `chat-16gb` / `chat-8gb` memory presets, wired `gemma4v` vision encoders, and our custom **Wave32 8-group top-4 MoE router** for `bailingmoe2` (`Ling-mini-2.0` / `Ring-mini-2.0`). See [`docs/conversion-guide.md`](docs/conversion-guide.md) for the full build workflow.

[![Lemonade Backends on RX 9070 XT — Code Decode Throughput (Loom vs ROCm vs Vulkan)](docs/assets/core8-decode-speed.svg)](https://kawlyn.github.io/rx9070xt-loom-models/)

> Large `*.gguf` model weights are **not** committed to git; exact Hugging Face repositories, commit SHAs, file sizes, and SHA-256 digests are pinned in each model's `model.json` and `model.json.lock`. All 7 earlier experimental Hugging Face repos remain live and untouched — see the [Archived Hugging Face Experiments](#archived-hugging-face-experiments) table below (and the collapsible drawer on the dashboard).

---

## Hardware & Runtime Baseline

- **GPU:** AMD Radeon RX 9070 XT (`gfx1201`, Navi 48, 64 CUs, 15.92 GiB VRAM)
- **Host:** CachyOS Linux (`7.3.10-1-cachyos`), AMD Ryzen 7 255 w/ Radeon 780M iGPU (`gfx1103`), 29.15 GB RAM
- **Lemonade Server:** `lemonade-server 2026.51.5` (all 3 backends measured end-to-end via `http://127.0.0.1:13305`)
- **Backend 1 (`Loom`):** `hrx-loom 0.3.0` (commit `e2c41a720363911c04606ce0f4417e2d55630352`)
- **Backend 2 (`ROCm`):** `llama.cpp` ROCm `b12973` (commit `59b716523`, TheRock `10.2.0` `gfx1201` runtime)
- **Backend 3 (`Vulkan`):** `llama.cpp` Vulkan `b12973` (commit `59b716523`, Mesa `26.3.2-arch3.3` RADV `GFX1201`, implicit layers disabled)

---

## Core Roster (Lemonade Server · 16 GB VRAM)

| Model | Family & Architecture | Quant / Size | Verified `chat-16gb` | Role | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Ling-mini-2.0** | Ant Group · `bailingmoe2` 256-Exp MoE (1.4B act) | `Q4_K_M` · 9.91 GB | `32,768 ctx · rows=4` *(+`chat-8gb`: `8K`)* | #1 fastest decode, prefill, `N=4`, & iGPU champ | **Verified · 8-Group** |
| **gpt-oss-20b** | OpenAI · Harmony MoE | `Q4_K_M` · 11.62 GB | `38,912 ctx · rows=4 · pf=1024` | Flagship coder & tool agent | Verified |
| **Gemma 4 12B-it + MTP** | Google · Dense + MTP | `Q4_K_M` · 7.59 GB | `12,288 ctx · rows=4 · d=3` | Daily driver *(text-only; see note)* | Verified · Text-only |
| **Ministral 3 14B** | Mistral · Dense (`mistral3`) | `Q4_K_M` · 8.24 GB | `32,768 ctx · rows=4 · pf=1024` | Predictable fast non-thinking instruct | Verified |
| **Hermes 4 14B** | Nous / Qwen3 · Dense ChatML | `Q4_K_M` · 9.00 GB | `27,648 ctx · rows=4 · pf=1024` | Low-refusal personal agent & hybrid `<think>` | Verified |
| **Qwen3.5 9B** | Alibaba · Gated DeltaNet | `Q6_K` · 7.46 GB | `65,536 ctx · rows=4 · pf=1024` | High-precision `Q6_K` & 64K long-context docs | Verified |
| **Gemma 4 E4B-it + MTP + Vision** | Google · PLE Streaming + MTP + `gemma4v` | `Q4_K_M` · 6.07 GB *(incl. `mmproj`)* | `32,768 ctx · d=3` *(+`chat-8gb`: `8K`)* | Ultra-fast vision edge router & 8 GB crossover | **Verified · +Vision** |
| **Qwen3.5 4B** | Alibaba · Pure `Q8_0` Hybrid | `Q8_0` · 4.48 GB | `65,536 ctx · rows=4` *(+`chat-8gb`: `32K`)* | Pure 8-bit precision & 8 GB 32K champ | Verified |
| **Mellum2.1-12B-A2.5B-Instruct** | JetBrains · 64-Exp MoE + MTP | `MXFP4_MOE` · 7.27 GB | `65,536 ctx · rows=4 · d=3` | Dedicated fast local coder (no-think) | Verified |
| **Qwen3-Coder-REAP-25B-A3B** | Cerebras / Qwen3 · Pruned 25B MoE | `IQ4_XS` · 13.44 GB | `8,192 ctx · rows=1 · pf=512` | High-capacity 25B coder (18/18 usability, 19 tok/s iGPU) | Verified |

> **Vision Note:** Upstream `hrx-loom v0.3.0`'s `vision/add_vision.py` supports Gemma 4 vision **only** for `hidden in (1536, 2560)` (`E2B`/`E4B`), because 12B/26B/31B require bidirectional (non-causal) attention over image tokens on sliding-window layers. **`Gemma 4 12B-it`** stays text-only for now, while **`Gemma 4 E4B-it`** ships with full **`gemma4v` Vision (`mmproj-F16.gguf`)** verified on both `chat-16gb` (`0.74s`) and `chat-8gb` (`0.73s`).

> **Mellum2.1 Note:** The roster keeps **`Mellum2.1-12B-A2.5B-Instruct`** for peak non-reasoning coding speed (**256.4 tok/s** code decode vs `207.1 tok/s` for Thinking). The `Thinking` flavor remains live on Hugging Face in the Archived table below.

---

<details>
<summary><strong>3-Way Backend Speed (RX 9070 XT · Lemonade Server <code>2026.51.5</code> · Loom / ROCm / Vulkan)</strong></summary>

> Measured end-to-end through **Lemonade Server `2026.51.5`** (`http://127.0.0.1:13305`), including real server load/unload lifecycle and OpenAI-compatible HTTP routing. Explore interactively with 3-way charts, `Compare vs: ROCm | Vulkan` toggle, and an **Archived History drawer** at **[kawlyn.github.io/rx9070xt-loom-models](https://kawlyn.github.io/rx9070xt-loom-models/)**.

| Model | Load (s) | Essay dec (tok/s) | Code dec (tok/s) | 1k pp (tok/s) | 2k pp (tok/s) | 8k pp (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **gpt-oss-20b (`Q4_K_M`)**\* | **2.17** / 10.59 / 7.63 | **172.0** / 122.3 / 150.5 | **181.9** / 132.9 / 169.7 | **5,150** / 4,354 / 2,334 | **5,376** / 5,030 / 3,783 | **7,480** / 5,743 / 5,515 |
| **Gemma 4 12B MTP (`d=3`)** | **3.87** / 9.23 / 8.78 | **115.6** / 79.7 / 94.8 | **177.0** / 121.7 / 141.9 | **3,729** / 1,103 / 995 | **3,794** / 1,062 / 1,175 | **3,516** / 1,701 / 1,993 |
| **Ministral 3 14B (`Q4_K_M`)** | **2.67** / 8.08 / 5.53 | **65.4** / 55.2 / 51.9 | **65.7** / 55.8 / 52.2 | **3,886** / 3,766\*\* / 2,459 | **3,889** / 2,278 / 2,086 | **3,463** / 2,293 / 2,176 |
| **Hermes 4 14B (`Q4_K_M`)** | **2.22** / 5.38 / 6.08 | 61.2 / 54.3 / **61.7** | 62.1 / 55.1 / **62.2** | **3,303** / 2,255 / 2,100 | **3,591** / 2,109 / 2,072 | **3,133** / 2,021 / 2,075 |
| **Qwen3.5 9B (`Q6_K`)** | **2.67** / 4.83 / 5.23 | **72.1** / 64.2 / 69.3 | **73.8** / 66.0 / 70.5 | **5,847** / 1,860 / 2,173 | **5,985** / 2,250 / 2,713 | **5,608** / 2,573 / 2,887 |
| **Gemma 4 E4B MTP + Vision (`d=3`)** | **3.82** / 5.13 / 4.67 | **164.2** / 98.3 / 124.2 | **273.0** / 152.4 / 168.8 | **8,517** / 5,505 / 3,251 | **9,014** / 6,094 / 4,858 | **8,374** / 6,621 / 6,389 |
| **Qwen3.5 4B (`Q8_0`)** | **2.67** / 4.57 / 3.82 | **110.5** / 80.9 / 96.3 | **110.0** / 84.1 / 98.8 | **9,687** / 4,171 / 2,777 | **9,958** / 5,374 / 4,135 | **9,225** / 6,273 / 5,419 |
| **Mellum2.1 Instruct (`MXFP4_MOE`, `d=3`)**\*\*\* | **2.67** / 7.28 / 4.87 | **200.6** / 136.0 / 142.8 | **256.4** / 198.9 / 178.5 | **9,163** / 5,000 / 2,220 | **9,559** / 5,461 / 3,092 | **10,094** / 6,501 / 4,602 |
| **Qwen3-Coder-REAP-25B-A3B (`IQ4_XS`)** | **1.67** / 10.74 / 8.58 | **156.0** / 88.2 / 151.9 | 155.7 / 98.4 / **177.1** | **5,298** / 4,790 / 2,243 | **5,436** / 4,578 / 2,699 | — *(8K cap)* |
| **Ling-mini-2.0 (`Q4_K_M`, 16B-A1.4B)** | **1.77** / 6.93 / 5.83 | **291.8** / 175.8 / 251.1 | **286.4** / 226.2 / 251.7 | **13,544** / 10,130 / 3,047 | **17,293** / 10,310 / 6,597 | **16,417** / 11,299 / 8,225 |

\* `gpt-oss-20b` benchmarked with `reasoning_effort=low`.
\*\* `llama.cpp` prepended the 533-token default Jinja system prompt for Ministral 3.
\*\*\* Lemonade automatically runs `--jinja --metrics` and wires native `--model-draft ... --spec-type draft-mtp` on Gemma 4 MTP models.

</details>

---

<details>
<summary><strong>Serving, Integrity &amp; Efficiency Across Backends</strong></summary>

Format: **Loom / ROCm / Vulkan** (where applicable), measured end-to-end via Lemonade Server with `amdgpu` sysfs power/VRAM polling:

| Model | `N=4` Agg tok/s | Warm 8K TTFT (ms) | Power `tok/s/W` | Peak VRAM (GiB) | NIAH (2×3) | Usability (18) |
| :--- | ---: | ---: | ---: | ---: | :---: | :---: |
| **gpt-oss-20b** | 203.4 / **210.9** / 157.3 | 1,112 / 121 / **116** | 0.644 / 0.595 / **0.975** | 14.66 / 13.89 / **13.52** | **6/6** (`8K/38K`) | **18/18** |
| **Gemma 4 12B MTP** | **164.1** / 97.0 / 82.4 | 2,062 / 715 / **687** | 0.490 / 0.438 / **0.515** | 15.13 / 9.98 / **9.58** | **6/6** (`8K/11K`) | **18/18** |
| **Ministral 3 14B** | **169.7** / 110.9 / 113.4 | 2,166 / 73 / **71** | 0.215 / 0.190 / **0.339** | **12.71** / 14.59 / 14.46 | **6/6** (`8K/32K`) | 12/18 (`4/8` JT) |
| **Hermes 4 14B** | **146.3** / 113.6 / 132.5 | 2,306 / **61** / 73 | 0.201 / 0.185 / **0.214** | **13.74** / 14.58 / 14.42 | **6/6** (`8K/27K`) | **17/18** |
| **Qwen3.5 9B** | **203.9** / 119.7 / 133.5 | 1,250 / 375 / **327** | 0.242 / 0.255 / **0.256** | 10.56 / 10.84 / **10.44** | **6/6** (`8K/64K`) | **18/18** |
| **Gemma 4 E4B MTP + Vision** | **345.2** / 202.0 / 154.7 | 831 / **84** / 91 | 0.943 / 0.638 / **1.217** | 7.70 / 6.11 / **5.76** | **6/6** (`8K/32K`) | **18/18** |
| **Qwen3.5 4B** | **309.3** / 184.4 / 174.0 | 774 / **201** / 205 | 0.454 / 0.379 / **0.456** | **7.98** / 9.00 / 8.66 | **6/6** (`8K/64K`) | **17/18** |
| **Mellum2.1 Instruct** | **295.3** / 174.3 / 166.2 | 811 / **109** / 134 | 0.714 / 0.764 / **1.382** | 10.98 / 9.98 / **9.51** | **6/6** (`8K/64K`) | **16/18** (`8/8` JT) |
| **Qwen3-Coder-REAP-25B-A3B** | 103.1 *(N=1)* / — / — | — *(8K cap)* | 0.553 / 0.494 / **1.111** | 14.96 / 15.28 / **14.90** | **3/3** (`7K`) | **18/18** |
| **Ling-mini-2.0** | **543.0** / 435.0 / 329.7 | 638 / 56 / **51** | 1.169 / 1.176 / **2.772** | **12.25** / 13.54 / 13.14 | **6/6** (`8K/31K`) | **16/18** (`10/10` IFE) |

> **3-Way Takeaways Through Lemonade Server `2026.51.5` (`gfx1201`):**
> - **Where Loom wins:** Cold load across the Core Roster (`1.67–3.87s`), prompt prefill across the Core Roster (up to **`17,293 tok/s`** on `Ling-mini-2.0`), peak single-user decode (**`291.8 tok/s`** on `Ling-mini-2.0`, **`273.0 tok/s`** E4B, **`256.4 tok/s`** Mellum2.1), and `N=4` concurrency (**8/9 multi-row models**, up to **`543.0 tok/s`**).
> - **Where Vulkan (`Mesa 26.3.2 RADV`) wins:** **Power efficiency (`tok/s/W`) across every model** — hitting **`2.772 tok/s/W` (`87.8W`)** on `Ling-mini-2.0`, **`1.382` (`109.1W`)** on `Mellum2.1`, **`1.217` (`108.1W`)** on `E4B`, and **`1.111` (`143.3W`)** on `REAP-25B` — beats ROCm decode on 8 of 10 models, and runs cleanly under `lemond.service` with zero extra flags!
> - **Where ROCm & Vulkan both beat Loom `v0.3.0`:** Full 8K KV prefix caching (`6.6×–89.7×` warm speedup vs Loom's current `512–1,024t` chunk cap at `1.07–1.14×`).
> - **Integrity:** **57/57 Mini-NIAH Passkey Retrieval** (`7K` to `64K-1K`) and **0/180 `<think>` leaks**.

</details>

---

<details>
<summary><strong>Quick Start: Pull Models into Lemonade Server</strong></summary>

```bash
lemonade pull Kawlyn/ling-mini-2.0-q4_k_m-loom
lemonade pull Kawlyn/gpt-oss-20b-q4_k_m-loom
lemonade pull Kawlyn/gemma-4-12b-it-mtp-q4_k_m-loom
lemonade pull Kawlyn/ministral-3-14b-q4_k_m-loom
lemonade pull Kawlyn/hermes-4-14b-q4_k_m-loom
lemonade pull Kawlyn/qwen3.5-9b-q6_k-loom
lemonade pull Kawlyn/gemma-4-e4b-it-mtp-q4_k_m-loom
lemonade pull Kawlyn/qwen3.5-4b-q8_0-loom
lemonade pull Kawlyn/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp-loom
lemonade pull Kawlyn/qwen3-coder-reap-25b-a3b-iq4_xs-loom
```

| Model | Hugging Face Bundle |
| :--- | :--- |
| **Ling-mini-2.0 (`Q4_K_M`)** *(8 GB & iGPU ready)* | [Kawlyn/ling-mini-2.0-q4_k_m-loom](https://huggingface.co/Kawlyn/ling-mini-2.0-q4_k_m-loom) |
| **gpt-oss-20b** | [Kawlyn/gpt-oss-20b-q4_k_m-loom](https://huggingface.co/Kawlyn/gpt-oss-20b-q4_k_m-loom) |
| **Gemma 4 12B-it + MTP** | [Kawlyn/gemma-4-12b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-12b-it-mtp-q4_k_m-loom) |
| **Ministral 3 14B** | [Kawlyn/ministral-3-14b-q4_k_m-loom](https://huggingface.co/Kawlyn/ministral-3-14b-q4_k_m-loom) |
| **Hermes 4 14B** | [Kawlyn/hermes-4-14b-q4_k_m-loom](https://huggingface.co/Kawlyn/hermes-4-14b-q4_k_m-loom) |
| **Qwen3.5 9B (`Q6_K`)** | [Kawlyn/qwen3.5-9b-q6_k-loom](https://huggingface.co/Kawlyn/qwen3.5-9b-q6_k-loom) |
| **Gemma 4 E4B-it + MTP + Vision** *(8 GB ready)* | [Kawlyn/gemma-4-e4b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-e4b-it-mtp-q4_k_m-loom) |
| **Qwen3.5 4B (`Q8_0`)** *(8 GB ready)* | [Kawlyn/qwen3.5-4b-q8_0-loom](https://huggingface.co/Kawlyn/qwen3.5-4b-q8_0-loom) |
| **Mellum2.1-12B-A2.5B-Instruct** | [Kawlyn/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp-loom](https://huggingface.co/Kawlyn/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp-loom) |
| **Qwen3-Coder-REAP-25B-A3B (`IQ4_XS`)** | [Kawlyn/qwen3-coder-reap-25b-a3b-iq4_xs-loom](https://huggingface.co/Kawlyn/qwen3-coder-reap-25b-a3b-iq4_xs-loom) |

</details>

---

<details>
<summary><strong>Integrated GPU (<code>Radeon 780M · gfx1103</code> · <code>8K</code> ctx)</strong></summary>

Because every Core Roster `.loom` bundle ships both `@rdna3` (`gfx11-generic`) and `@rdna4` (`gfx12-generic`) kernels, we swept the same models on the host's integrated **AMD Radeon 780M (`gfx1103`, 12 CUs, 2 GB UMA + 14.6 GB GTT)** at `8K` context — comparing **Loom `v0.3.0` (`@rdna3`)** against **Lemonade `llama.cpp` Vulkan (`Vulkan1`)**. Raw data in [`benchmarks/igpu-780m/results.json`](benchmarks/igpu-780m/results.json):

| Model | Weights | Load (s) Loom / Vulkan | Essay Dec (tok/s) | Code Dec (tok/s) | 1K Prefill (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Ling-mini-2.0** (`Q4_K_M` MoE) | 9.91 GB | **2.80** / 6.78 | 41.8 / **44.1** | 42.6 / **44.3** | **1,007.6** / 995.2 |
| **Gemma 4 E4B MTP** (`Q4_K_M`) | 5.08 GB | **5.29** / 5.32 | **23.8** / 22.1 | **33.1** / 30.3 | **712.3** / 608.6 |
| **Mellum2.1 Instruct** (`MXFP4` MoE) | 7.27 GB | **3.70** / 6.11 | **25.7** / 17.4 | **28.9** / 21.5 | **600.0** / 405.0 |
| **Qwen3-Coder-REAP-25B-A3B** (`IQ4_XS` MoE) | 13.44 GB | **2.81** / 9.11 | 18.9 / **19.2** | 18.9 / **19.2** | **495.7** / 413.0 |
| **gpt-oss-20b** (`Q4_K_M` MoE) | 11.62 GB | **2.46** / 8.80 | **16.1** / 15.8 | **16.1** / 15.7 | **419.4** / 389.3 |
| **Gemma 4 12B MTP** (`Q4_K_M`) | 7.59 GB | **4.65** / 7.90 | **10.5** / 10.3 | **14.7** / 14.4 | **264.5** / 148.1 |
| **Qwen3.5 4B** (`Q8_0`) | 4.48 GB | **3.11** / 3.52 | **8.5** / 8.1 | **8.5** / 8.0 | **618.4** / 318.6 |
| **Qwen3.5 9B** (`Q6_K`) | 7.46 GB | **3.38** / 6.41 | 5.6 / 5.6 | 5.6 / 5.6 | **349.5** / 253.2 |
| **Ministral 3 14B** (`Q4_K_M`) | 8.24 GB | **2.87** / 8.24 | **5.0** / 4.8 | **4.9** / 4.8 | **270.7** / 246.6 |
| **Hermes 4 14B** (`Q4_K_M`) | 9.00 GB | *JIT err*\* / **7.24** | — / **4.5** | — / **4.5** | — / **155.1** |

\* `Hermes 4 14B` hit a `gfx1103` Loom JIT error (`AMDGPU/052` on `g_mv_q4_k_k17408_*`, not an OOM); Vulkan ran it cleanly. `ROCm1` on `gfx1103` hit missing `gfx1103` `rocBLAS` Tensile kernels in the cached `gfx1201` TheRock wheel, and Lemonade's `BackendWatchdog` automatically failed over to Vulkan.
> **Handheld / APU Takeaway:** On an RDNA3 `gfx1103` APU pulling `~40–42 GB/s` effective bandwidth, **MoE + MTP** completely beats dense size (`gpt-oss-20b` at `16.1 tok/s` is **3.3× faster** than 14B dense), and **Loom `@rdna3`** won 7/7 over Vulkan (up to `+34%` decode and `+94%` prefill).

</details>

---

<details>
<summary><strong>Handheld Benchmark: Lenovo Legion Go (<code>Ryzen Z1 Extreme · gfx1103</code> · <code>12.5 GB</code> Dynamic GTT · Performance + KV Quant)</strong></summary>

By setting BIOS UMA to **`Auto` (`0.5 GB`)**, unlocking **`12.0 GB` dynamic GTT** via Linux kernel parameters (`amdgpu.gttsize=12288 ttm.pages_limit=3145728`), booting headless (`multi-user.target`, zero Gamescope overhead), and pinning `powerprofilesctl set performance`, the **16 GB Legion Go** exposes **`12.5 GB` GPU-addressable memory** (`13 GiB` free at idle!) and runs the Core Roster cleanly through **Lemonade Server `2026.52.0`** + standalone **`loom-serve v0.3.0` (`@rdna3`)**.

Raw data: [`benchmarks/legion-go-z1e/results_12g_perf.json`](benchmarks/legion-go-z1e/results_12g_perf.json) (`22/22` pass) · [`benchmarks/legion-go-z1e/results_12g_perf_kvq.json`](benchmarks/legion-go-z1e/results_12g_perf_kvq.json) (`36/36` pass).

### Performance Mode (`~23–32 W` · `8K` ctx · `FP16` KV)

| Model | Size | **Loom `@rdna3`** (Load · Code / 1K pp · `W`) | **Vulkan `b12973`** (Load · Code / 1K pp) | **ROCm `gfx1103`** (Load · Code / 1K pp) |
| :--- | ---: | :--- | :--- | :--- |
| **Ling-mini-2.0** (`Q4_K_M`, 16B-A1.4B) | 9.91 GB | **2.15 s** · 78.5 / **1,610.6** (`24.1 W`, **3.26/W**) | 4.39 s · **97.7** / 1,311.6 | 4.11 s · 93.6 / 1,422.3 |
| **Gemma 4 E4B MTP** (`Q4_K_M`) | 5.08 GB | **3.25 s** · **61.1** / **739.0** (`24.0 W`, **2.55/W**) | 6.33 s · 56.5 / 519.1 | 4.87 s · 44.5 / 693.9 |
| **MiniCPM5-15B-A2.5B** (`Q4_K_M`) | 8.49 GB | — | 3.93 s · **52.3** / 560.1 | **3.88 s** · 45.4 / **593.0** |
| **gpt-oss-20b** (`Q4_K_M`) | 11.62 GB | — | 5.17 s · **38.3** / **520.9** | **5.06 s** · 33.5 / 495.8 |
| **Mellum2.1 Instruct** (`MXFP4_MOE`) | 7.27 GB | **3.19 s** · 35.8 / **849.0** (`22.7 W`, 1.58/W) | 4.11 s · 35.0 / 553.2 | 4.15 s · **37.9** / 641.9 |
| **Gemma 4 12B MTP** (`Q4_K_M`) | 7.59 GB | — | 5.42 s · 21.1 / 166.8 | **5.18 s** · **24.3** / **187.7** |
| **Qwen3.5 4B** (`Q8_0`) | 4.48 GB | **2.13 s** · **21.9** / **976.0** (`32.3 W`, 0.68/W) | 3.08 s · 20.7 / 486.6 | 3.14 s · 18.3 / 594.3 |
| **IBM Granite-4.2-8B** (`Q4_K_M`, Mamba-2) | 4.98 GB | — | **3.23 s** · **18.3** / 274.4 | 3.32 s · 16.7 / **287.1** |
| **Qwen3-14B** (`Q4_K_M`) | 9.00 GB | — | 4.58 s · **10.8** / 149.6 | **4.32 s** · 9.7 / **167.4** |

### KV Cache Quantization (`FP16 → q8_0 → q4_0` · `8K` ctx · Performance Mode)

| Model | **Vulkan Code** (`tok/s`) | **Vulkan 1K pp** (`tok/s`) | **ROCm Code** (`tok/s`) | **ROCm 1K pp** (`tok/s`) |
| :--- | :--- | :--- | :--- | :--- |
| **Ling-mini-2.0** | `97.7 → 95.4 → 97.6` | **`1,311.6 → 1,398.3 → 1,468.1`** (+12%) | `93.6 → 90.2 → 91.6` | **`1,422.3 → 1,400.5 → 1,484.7`** |
| **Gemma 4 E4B MTP** | `56.5 → 54.8 → 54.5` | **`519.1 → 710.9 → 726.2`** (+40%) | `44.5 → 45.6 → 42.3` | **`693.9 → 731.7 → 743.3`** |
| **MiniCPM5-15B-A2.5B** | `52.3 → 52.0 → 52.1` | `560.1 → 561.1 → 566.5` | `45.4 → 44.2 → 44.5` | `593.0 → 591.4 → 586.1` |
| **gpt-oss-20b** | `38.3 → 38.1 → 37.8` | `520.9 → 536.6 → 518.4` | `33.5 → 32.8 → 32.6` | `495.8 → 484.3 → 489.6` |
| **Mellum2.1 Instruct** | `35.0 → 34.2 → 34.7` | `553.2 → 562.7 → 571.8` | `37.9 → 37.4 → 36.2` | `641.9 → 665.7 → 656.5` |
| **Gemma 4 12B MTP** | `21.1 → 21.6 → 22.4` | `166.8 → 165.4 → 168.8` | `24.3 → 23.1 → 22.8` | `187.7 → 187.4 → 188.2` |
| **Qwen3.5 4B** | `20.7 → 20.6 → 20.6` | `486.6 → 501.7 → 509.7` | `18.3 → 18.2 → 17.8` | `594.3 → 647.6 → 553.4` |
| **IBM Granite-4.2-8B** | `18.3 → 17.6 → 17.5` | `274.4 → 245.5 → 245.3` | `16.7 → 16.0 → 16.0` | `287.1 → 270.0 → 268.9` |
| **Qwen3-14B** | `10.8 → 10.8 → 10.8` | `149.6 → 150.8 → 151.1` | `9.7 → 9.7 → 9.8` | `167.4 → 166.2 → 165.9` |

> **Legion Go Takeaways:** Unlocking `12.5 GB` dynamic GTT via `amdgpu.gttsize=12288 ttm.pages_limit=3145728` puts **`Ling-mini-2.0` (`16B-A1.4B`)** at **`97.7 tok/s` code on Vulkan** and **`1,610.6 tok/s` 1K prefill / `3.26 tok/s/W` on Loom `@rdna3`**, while **`q8_0`/`q4_0` KV cache quant** costs **~0–3% decode** and actually *speeds up* Vulkan 1K prefill by **`+40%`** on `Gemma 4 E4B MTP` and **`+12%`** on `Ling-mini-2.0` (keep Mamba-2 `Granite-4.2-8B` on `FP16`).

</details>

---

<details>
<summary><strong>Archived Hugging Face Experiments</strong></summary>

These 7 earlier ports were pruned from this repository's active Core Roster to keep maintenance focused as Loom evolves. **All 7 remain published and untouched on Hugging Face**, and their full benchmark numbers stay one click away inside the dashboard's **Archived / Extended History** drawer.

| Model | Quant / Size | Why Archived | Hugging Face Repo |
| :--- | :--- | :--- | :--- |
| **Mellum2.1-12B-A2.5B-Thinking** | `MXFP4_MOE` · 7.27 GB | Instruct kept in Core Roster (**256 vs 207 tok/s**) | [Kawlyn/mellum2.1-12b-a2.5b-thinking-mxfp4-mtp-loom](https://huggingface.co/Kawlyn/mellum2.1-12b-a2.5b-thinking-mxfp4-mtp-loom) |
| **Qwen3-14B** | `Q4_K_M` · 9.00 GB | Superseded by Hermes 4 14B & Qwen3.5 9B (`Q6_K`) | [Kawlyn/qwen3-14b-q4_k_m-loom](https://huggingface.co/Kawlyn/qwen3-14b-q4_k_m-loom) |
| **Ministral 3 14B (`Q6_K`)** | `Q6_K` · 11.09 GB | Half the ctx (16K vs 32K) & slower than `Q4_K_M` | [Kawlyn/ministral-3-14b-q6_k-loom](https://huggingface.co/Kawlyn/ministral-3-14b-q6_k-loom) |
| **Devstral Small 2 24B (`Q3_K_M`)** | `Q3_K_M` · 11.47 GB | Hits non-RDNA4 `q3_k` fallback matvec | [Kawlyn/devstral-small-2-24b-q3_k_m-loom](https://huggingface.co/Kawlyn/devstral-small-2-24b-q3_k_m-loom) |
| **Devstral Small 2 24B (`IQ4_XS`)** | `IQ4_XS` · 12.78 GB | Tight 10K `rows=1` headroom on 16 GB | [Kawlyn/devstral-small-2-24b-iq4_xs-loom](https://huggingface.co/Kawlyn/devstral-small-2-24b-iq4_xs-loom) |
| **Qwen3.8-27B** | `Q3_K_S` · 12.74 GB | Hits non-RDNA4 `q3_k` fallback matvec | [Kawlyn/qwen3.8-27b-q3_k_s-loom](https://huggingface.co/Kawlyn/qwen3.8-27b-q3_k_s-loom) |
| **Gemma 4 E2B-it + MTP** | `Q4_K_M` · 3.21 GB | Ultra-fast novelty (357 tok/s); E4B kept in Core Roster | [Kawlyn/gemma-4-e2b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-e2b-it-mtp-q4_k_m-loom) |

> **Deferred:** `GLM-4.7-Flash-REAP-23B-A3B` (`IQ4_XS`, 12.58 GB) — `loom-skills/starter` lacks `deepseek2` MLA kernels, and `loom-draft/unsloth-GLM-4.7-Flash-loom` hardcodes the 64-expert layout.

</details>
