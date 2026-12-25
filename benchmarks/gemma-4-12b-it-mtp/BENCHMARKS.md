# Benchmarks — Gemma 4 12B MTP (`d=3`)

Measured end-to-end via **`lemonade-server 2026.51.5`** on **AMD Radeon RX 9070 XT** (`gfx1201`, 16 GB VRAM) at `ctx=12288`, `rows=4`, `prefill=1024`.

| Case | Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- | :--- |
| Cold Load | `load_s` | **3.87 s** | 9.23 s | 8.78 s |
| `short` | Short TTFT (`ms`) | **47.6** | 203.7 | 98.3 |
| `essay` | Essay Decode (`tok/s`) | **115.6** | 79.7 | 94.8 |
| `code` | Code Decode (`tok/s`) | **177.0** | 121.7 | 141.9 |
| `1k_pp` | 1K Prefill (`tok/s`) | **3728.9** | 1103.4 | 994.5 |
| `2k_dec` | 2K Decode (`tok/s`) | **108.5** | 69.9 | 84.0 |
| `8k_pp` | 8K Prefill (`tok/s`) | **3515.9** | 1700.5 | 1992.8 |
| `8k_dec` | 8K Decode (`tok/s`) | **124.4** | 80.9 | 98.2 |

## v2 Serving, Integrity & Efficiency

Measured end-to-end via **`lemonade-server 2026.51.5`** (`http://127.0.0.1:13305`).

| Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- |
| **ITL (p50 / p95 / p99 ms)** | 20.82 / 24.61 / 24.93 | 0.06 / 41.97 / 43.11 | 0.06 / 35.89 / 38.03 |
| **Concurrency `N=1` agg / user** | 88.1 / 125.7 tok/s | 49.2 / 87.6 tok/s | 44.9 / 82.4 tok/s |
| **Concurrency `N=2` agg / user** | 99.6 / 57.2 tok/s (`eff=0.57`) | 76.5 / 53.0 tok/s (`eff=0.78`) | 80.9 / 58.4 tok/s (`eff=0.9`) |
| **Concurrency `N=4` agg / user** | 164.1 / 50.3 tok/s (`eff=0.47`) | 97.0 / 40.2 tok/s (`eff=0.49`) | 82.4 / 32.8 tok/s (`eff=0.46`) |
| **8K Prefix Cache (Cold → Warm TTFT)** | 2350.8 → **2062.3 ms** (`1.14×`, cached=`1024`) | 5099.3 → **714.9 ms** (`7.13×`) | 4502.6 → **687.0 ms** (`6.55×`) |
| **Mini-NIAH (Passkey 2×3)** | **6/6** (`lengths=[8192, 11264]`) | — | — |
| **Power (`tok/s/W` · `J/tok` · Avg W)** | **0.49** · 2.042 · 268.3W (peak 363.0W) | **0.438** · 2.284 · 201.1W | **0.515** · 1.94 · 203.2W |
| **Peak VRAM** | **15.13 GiB / 15.92 GiB** | 9.98 GiB / 15.92 GiB | 9.58 GiB / 15.92 GiB |
| **PPL / Greedy Parity** | `n/a` (greedy prefix match `79.3%`, exact `6/8`) | PPL `None` (`n/a`) | — |
| **Usability Smoke (18 prompts)** | **18/18** (JSON/Tool `8/8`, IFEval `10/10`, think leaks `0`) | — | — |
