# RX 9070 XT (`gfx1201`, 16 GB) — Loom Models

Optimized **AMD Loom** (`hrx-loom v0.3.0`) model bundles, validation logs, benchmarks vs `llama.cpp` ROCm, and native Fish Lemonade deployment scripts specifically tuned for the **AMD Radeon RX 9070 XT (`gfx1201`, 16 GB VRAM)**.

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
| **Qwen3-Coder-30B-A3B** | — | `IQ3_M` | ~12.5–13.5 GB | — | Planned | Dynamic 3-bit port |
| **Qwen3.5-9B** | — | `Q6_K` | ~7.5 GB | — | Planned | Re-quant upgrade from Q4 |

---

## Side-by-Side RX 9070 XT Benchmarks (Loom vs `llama.cpp` ROCm `b12973`)

| Model | Load (s) | Short TTFT (ms) | Essay dec (tok/s) | Code dec (tok/s) | 1k pp (tok/s) | 2k dec / pp (tok/s) | 8k pp (tok/s) | 8k dec (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Gemma 4 12B MTP (`d=3`)** | — | **29.9** vs 139.7 | **122.3** vs 81.6 | **178.3** vs 134.9 | **3,721.2** vs 1,518.8 | **108.2 / 3,831.2** vs 81.4 / 1,602.6 | **3,527.5** vs 1,950.9 | **69.2** vs 62.1 |
| **Qwen3-14B (`Q4_K_M`)** | **2.05** vs 5.83 | **47.3** vs 109.0 | **62.3** vs 54.0 | **62.3** vs 55.3 | **3,650.6** vs 2,244.5 | **57.8 / 3,592.8** vs 52.6 / 2,145.5 | **3,131.5** vs 2,156.4 | **52.3** vs 47.0 |
| **gpt-oss-20b (`Q4_K_M`)**\* | **1.52** vs 8.52 | **55.7** vs 114.4 | **180.9** vs 98.2 | **180.4** vs 123.1 | **5,170.7** vs 1,841.2 | **166.8 / 5,390.1** vs 90.0 / 2,704.3 | **7,506.2** vs 3,762.9 | **153.0** vs 125.1 |
| **Ministral 3 14B (`Q4_K_M`)** | **2.03** vs 4.67 | **25.7** vs 46.5 | **66.1** vs 55.5 | **66.0** vs 55.7 | **3,904.5** vs 3,793.8\*\* | **61.4 / 3,905.3** vs 53.7 / 2,778.4 | **3,465.4** vs 2,516.1 | **55.6** vs 49.2 |

\* `gpt-oss-20b` benchmarked with `reasoning_effort=low`.
\*\* `llama.cpp` prepended the 533-token default Jinja system prompt for Ministral 3 (cached across `short`/`essay`/`code`); TTFT was `260.0 ms` (Loom) vs `408.0 ms` (`llama.cpp`).

Detailed per-model reports and JSON results live in `benchmarks/<model>/`.

---

## Quick Start: Lemonade Server (Hugging Face Pull, Fish & Bash)

**Direct pull from Hugging Face (recommended):**

```bash
lemonade pull Kawlyn/gemma-4-12b-it-mtp-q4_k_m-loom
lemonade pull Kawlyn/qwen3-14b-q4_k_m-loom
lemonade pull Kawlyn/gpt-oss-20b-q4_k_m-loom
lemonade pull Kawlyn/ministral-3-14b-q4_k_m-loom
```

| Model | Hugging Face Loom Card |
| :--- | :--- |
| **Gemma 4 12B-it + MTP** | [Kawlyn/gemma-4-12b-it-mtp-q4_k_m-loom](https://huggingface.co/Kawlyn/gemma-4-12b-it-mtp-q4_k_m-loom) |
| **Qwen3-14B** | [Kawlyn/qwen3-14b-q4_k_m-loom](https://huggingface.co/Kawlyn/qwen3-14b-q4_k_m-loom) |
| **gpt-oss-20b** | [Kawlyn/gpt-oss-20b-q4_k_m-loom](https://huggingface.co/Kawlyn/gpt-oss-20b-q4_k_m-loom) |
| **Ministral 3 14B** | [Kawlyn/ministral-3-14b-q4_k_m-loom](https://huggingface.co/Kawlyn/ministral-3-14b-q4_k_m-loom) |

**Or deploy locally from this repo — Fish:**

```fish
# Deploy any single model (zero-flag ergonomics)
./scripts/deploy-gemma4-12b-mtp.fish
./scripts/deploy-qwen3-14b.fish
./scripts/deploy-gpt-oss-20b.fish
./scripts/deploy-ministral-3-14b.fish

# Or deploy all four
./scripts/deploy-all.fish
```

**Bash:**

```bash
# Deploy any single model (zero-flag ergonomics)
./scripts/deploy-gemma4-12b-mtp.sh
./scripts/deploy-qwen3-14b.sh
./scripts/deploy-gpt-oss-20b.sh
./scripts/deploy-ministral-3-14b.sh

# Or deploy all four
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

Replace `<bundle>` with `gemma-4-12b-it-mtp-q4_k_m`, `qwen3-14b-q4_k_m`, `gpt-oss-20b-q4_k_m`, or `ministral-3-14b-q4_k_m`:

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
│   └── ministral-3-14b-q4_k_m/      # includes kit-patches/ (mistral3.loom, cfg.json, sizing.json)
├── benchmarks/
│   ├── scripts/                     # bench_model.py, ctx_probe.py, e2e_model.py
│   ├── gemma-4-12b-it-mtp/
│   ├── qwen3-14b/
│   ├── gpt-oss-20b/
│   └── ministral-3-14b/
└── scripts/
    ├── deploy-gemma4-12b-mtp.fish
    ├── deploy-gemma4-12b-mtp.sh
    ├── deploy-qwen3-14b.fish
    ├── deploy-qwen3-14b.sh
    ├── deploy-gpt-oss-20b.fish
    ├── deploy-gpt-oss-20b.sh
    ├── deploy-ministral-3-14b.fish
    ├── deploy-ministral-3-14b.sh
    ├── deploy-all.fish
    └── deploy-all.sh
```
