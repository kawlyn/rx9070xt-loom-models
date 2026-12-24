# RX 9070 XT (`gfx1201`, 16 GB) — Loom Models

Optimized **AMD Loom** (`hrx-loom v0.3.0`) model bundles, validation logs, benchmarks vs `llama.cpp` ROCm, and Lemonade deployment scripts specifically tuned for the **AMD Radeon RX 9070 XT (`gfx1201`, 16 GB VRAM)**.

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

| Model | Target Quant | Est. Weights | Status | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Gemma 4 12B-it + MTP** | `Q4_K_M` + Q8_0 MTP (`gemma4-assistant`) | 7.59 GB total | **Completed & Verified** | `models/gemma-4-12b-it-mtp-q4_k_m/` — `ctx=12288, rows=4, depth=3` |
| **Qwen3-14B** | `Q4_K_M` | ~9.0 GB | Planned (P2) | Retarget from Strix Halo to `gfx1201-16gb` |
| **Qwen3-Coder-30B-A3B** | `IQ3_M` / Dynamic 3-bit | ~12.5–13.5 GB | Planned (P3) | New 3-bit port (official Q4 is ~18 GB) |
| **Qwen3.5-9B** | `Q6_K` | ~7.5 GB | Planned (P4) | Re-quant upgrade from official Q4 card |
| **gpt-oss-20b** | `Q4_K_M` / `MXFP4` | ~11.5–12.5 GB | Planned (P5) | Tune & benchmark existing `gfx1201-16gb` card |
| **Gemma 4 E4B-it + MTP** | `Q4_K_M`–`Q8_0` | ~4–6 GB | Ready Upstream | `loom-fun/unsloth-gemma-4-E4B-it-loom` |

See [`docs/conversion-guide.md`](docs/conversion-guide.md) for the full guide and `/loom` conversion prompts.

---

## Highlight Benchmark: Gemma 4 12B-it Q4_K_M + MTP

Full methodology, sweeps, and validation gates are in [`benchmarks/gemma-4-12b-it-mtp/BENCHMARKS.md`](benchmarks/gemma-4-12b-it-mtp/BENCHMARKS.md) and [`results.json`](benchmarks/gemma-4-12b-it-mtp/results.json).

| Metric | **Loom MTP (`depth=3`)** | Loom (`depth=0`) | `llama.cpp` ROCm (`n_max=3`) | `llama.cpp` ROCm (`n_max=4`) | **Loom vs best `llama.cpp`** |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Short prompt TTFT** | **29.9 ms** | 29.5 ms | 144.9 ms | 139.7 ms | **4.7× lower latency** |
| **Essay decode (tok/s)** | **122.3** | 66.8 | 81.1 | 81.6 | **+50% faster** |
| **Code decode (tok/s)** | **178.3** | 66.8 | 122.5 | 134.9 | **+32% faster** |
| **2k ctx decode (tok/s)** | **108.2** | 62.3 | 75.1 | 81.4 | **+33% faster** |
| **8k ctx decode (tok/s)** | **69.2** | 61.2 | 61.5 | 62.1 | **+11% faster** |
| **1k prefill (tok/s)** | **3,721.2** | 3,721.5 | 1,515.9 | 1,518.8 | **2.45× faster** |
| **2k prefill (tok/s)** | **3,831.2** | 3,828.1 | 1,590.6 | 1,602.6 | **2.39× faster** |
| **8k prefill (tok/s)** | **3,527.5** | 3,519.0 | 1,945.7 | 1,950.9 | **1.81× faster** |

---

## Quick Start (Lemonade Server, Fish)

```fish
# Deploy Gemma 4 12B-it Q4_K_M + MTP into Lemonade and load it
./scripts/deploy-gemma4-12b-mtp.fish

# Call via Lemonade's OpenAI-compatible API
curl http://127.0.0.1:13305/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"Gemma-4-12B-it-MTP-Loom","messages":[{"role":"user","content":"Hello!"}],"chat_template_kwargs":{"enable_thinking":false}}'
```

> **Note (`lemond.service` `ProtectHome=yes`):** The deploy script places the bundle in `/var/tmp/lemonade-extra-models` by default so `User=lemonade` can read it. Set `LEMONADE_EXTRA_MODELS_DIR` (e.g., `/var/lib/lemonade-extra-models`) to override.

---

## Repository Layout

```text
rx9070xt-loom-models/
├── README.md
├── docs/
│   └── conversion-guide.md          # RX 9070 XT Loom conversion roadmap & prompts
├── models/
│   └── gemma-4-12b-it-mtp-q4_k_m/   # Lemonade-compliant Loom bundle (no *.gguf weights)
├── benchmarks/
│   └── gemma-4-12b-it-mtp/
│       ├── BENCHMARKS.md            # Full sweeps, tuning, comparison & validation gates
│       ├── results.json             # Structured JSON results
│       ├── bench_loom.py            # Loom MTP benchmark script
│       ├── bench_llama.py           # llama.cpp ROCm benchmark script
│       └── e2e_lemonade.py          # End-to-end Lemonade API verification script
└── scripts/
    └── deploy-gemma4-12b-mtp.fish   # Native Fish deployment helper for Lemonade
```
