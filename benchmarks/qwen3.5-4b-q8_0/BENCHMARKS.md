# Benchmarks — Qwen3.5 4B (`Q8_0`)

Measured end-to-end via **`lemonade-server 2026.51.5`** on **AMD Radeon RX 9070 XT** (`gfx1201`, 16 GB VRAM) at `ctx=65536`, `rows=4`, `prefill=1024`.

| Case | Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- | :--- |
| Cold Load | `load_s` | **2.67 s** | 4.57 s | 3.82 s |
| `short` | Short TTFT (`ms`) | **17.3** | 91.9 | 106.3 |
| `essay` | Essay Decode (`tok/s`) | **110.5** | 80.9 | 96.3 |
| `code` | Code Decode (`tok/s`) | **110.0** | 84.1 | 98.8 |
| `1k_pp` | 1K Prefill (`tok/s`) | **9687.2** | 4171.4 | 2777.2 |
| `2k_dec` | 2K Decode (`tok/s`) | **107.7** | 82.9 | 96.6 |
| `8k_pp` | 8K Prefill (`tok/s`) | **9224.8** | 6272.7 | 5419.1 |
| `8k_dec` | 8K Decode (`tok/s`) | **104.6** | 81.2 | 94.0 |

## v2 Serving, Integrity & Efficiency

Measured end-to-end via **`lemonade-server 2026.51.5`** (`http://127.0.0.1:13305`).

| Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- |
| **ITL (p50 / p95 / p99 ms)** | 9.23 / 27.32 / 35.67 | 12.04 / 14.19 / 14.31 | 10.29 / 11.05 / 11.24 |
| **Concurrency `N=1` agg / user** | 96.6 / 109.2 tok/s | 64.8 / 81.4 tok/s | 68.6 / 93.4 tok/s |
| **Concurrency `N=2` agg / user** | 183.7 / 99.7 tok/s (`eff=0.95`) | 113.4 / 64.2 tok/s (`eff=0.88`) | 109.0 / 76.3 tok/s (`eff=0.79`) |
| **Concurrency `N=4` agg / user** | 309.3 / 87.8 tok/s (`eff=0.8`) | 184.4 / 55.6 tok/s (`eff=0.71`) | 174.0 / 62.9 tok/s (`eff=0.63`) |
| **8K Prefix Cache (Cold → Warm TTFT)** | 873.1 → **773.6 ms** (`1.13×`, cached=`1024`) | 1462.4 → **201.0 ms** (`7.28×`) | 1614.0 → **205.3 ms** (`7.86×`) |
| **Mini-NIAH (Passkey 2×3)** | **6/6** (`lengths=[8192, 64512]`) | — | — |
| **Power (`tok/s/W` · `J/tok` · Avg W)** | **0.454** · 2.201 · 238.1W (peak 362.0W) | **0.379** · 2.636 · 216.9W | **0.456** · 2.192 · 211.4W |
| **Peak VRAM** | **7.98 GiB / 15.92 GiB** | 9.0 GiB / 15.92 GiB | 8.66 GiB / 15.92 GiB |
| **PPL / Greedy Parity** | `n/a` (greedy prefix match `94.6%`, exact `7/8`) | PPL `None` (`n/a`) | — |
| **Usability Smoke (18 prompts)** | **17/18** (JSON/Tool `7/8`, IFEval `10/10`, think leaks `0`) | — | — |
