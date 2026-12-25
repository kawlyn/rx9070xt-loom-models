# Benchmarks — Hermes 4 14B (`Q4_K_M`)

Measured end-to-end via **`lemonade-server 2026.51.5`** on **AMD Radeon RX 9070 XT** (`gfx1201`, 16 GB VRAM) at `ctx=27648`, `rows=4`, `prefill=1024`.

| Case | Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- | :--- |
| Cold Load | `load_s` | **2.22 s** | 5.38 s | 6.08 s |
| `short` | Short TTFT (`ms`) | **61.1** | 56.2 | 70.1 |
| `essay` | Essay Decode (`tok/s`) | **61.2** | 54.3 | 61.7 |
| `code` | Code Decode (`tok/s`) | **62.1** | 55.1 | 62.2 |
| `1k_pp` | 1K Prefill (`tok/s`) | **3303.4** | 2255.3 | 2100.0 |
| `2k_dec` | 2K Decode (`tok/s`) | **57.7** | 52.8 | 59.5 |
| `8k_pp` | 8K Prefill (`tok/s`) | **3132.7** | 2021.3 | 2075.1 |
| `8k_dec` | 8K Decode (`tok/s`) | **52.3** | 48.1 | 54.1 |

## v2 Serving, Integrity & Efficiency

Measured end-to-end via **`lemonade-server 2026.51.5`** (`http://127.0.0.1:13305`).

| Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- |
| **ITL (p50 / p95 / p99 ms)** | 17.13 / 32.24 / 48.11 | 18.98 / 21.01 / 24.32 | 16.83 / 18.78 / 18.91 |
| **Concurrency `N=1` agg / user** | 44.2 / 58.3 tok/s | 39.6 / 52.6 tok/s | 42.7 / 58.9 tok/s |
| **Concurrency `N=2` agg / user** | 79.5 / 53.4 tok/s (`eff=0.9`) | 76.9 / 43.3 tok/s (`eff=0.97`) | 70.9 / 55.0 tok/s (`eff=0.83`) |
| **Concurrency `N=4` agg / user** | 146.3 / 47.9 tok/s (`eff=0.83`) | 113.6 / 39.4 tok/s (`eff=0.72`) | 132.5 / 47.1 tok/s (`eff=0.78`) |
| **8K Prefix Cache (Cold → Warm TTFT)** | 2579.3 → **2305.6 ms** (`1.12×`, cached=`1024`) | 5477.7 → **61.1 ms** (`89.65×`) | 4697.0 → **72.9 ms** (`64.43×`) |
| **Mini-NIAH (Passkey 2×3)** | **6/6** (`lengths=[8192, 26624]`) | — | — |
| **Power (`tok/s/W` · `J/tok` · Avg W)** | **0.201** · 4.979 · 290.4W (peak 354.0W) | **0.185** · 5.411 · 284.5W | **0.214** · 4.672 · 277.4W |
| **Peak VRAM** | **13.74 GiB / 15.92 GiB** | 14.58 GiB / 15.92 GiB | 14.42 GiB / 15.92 GiB |
| **PPL / Greedy Parity** | `n/a` (greedy prefix match `89.2%`, exact `5/8`) | PPL `None` (`n/a`) | — |
| **Usability Smoke (18 prompts)** | **17/18** (JSON/Tool `8/8`, IFEval `9/10`, think leaks `0`) | — | — |
