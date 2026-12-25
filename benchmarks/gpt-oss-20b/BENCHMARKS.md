# Benchmarks — gpt-oss-20b (`Q4_K_M`)

Measured end-to-end via **`lemonade-server 2026.51.5`** on **AMD Radeon RX 9070 XT** (`gfx1201`, 16 GB VRAM) at `ctx=38912`, `rows=4`, `prefill=1024`.

| Case | Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- | :--- |
| Cold Load | `load_s` | **2.17 s** | 10.59 s | 7.63 s |
| `short` | Short TTFT (`ms`) | **92.7** | 114.5 | 250.1 |
| `essay` | Essay Decode (`tok/s`) | **172.0** | 122.3 | 150.5 |
| `code` | Code Decode (`tok/s`) | **181.9** | 132.9 | 169.7 |
| `1k_pp` | 1K Prefill (`tok/s`) | **5149.7** | 4353.9 | 2333.9 |
| `2k_dec` | 2K Decode (`tok/s`) | **167.0** | 130.7 | 163.9 |
| `8k_pp` | 8K Prefill (`tok/s`) | **7479.8** | 5743.2 | 5515.4 |
| `8k_dec` | 8K Decode (`tok/s`) | **157.3** | 122.7 | 162.7 |

## v2 Serving, Integrity & Efficiency

Measured end-to-end via **`lemonade-server 2026.51.5`** (`http://127.0.0.1:13305`).

| Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- |
| **ITL (p50 / p95 / p99 ms)** | 5.9 / 7.13 / 8.52 | 7.85 / 9.99 / 10.48 | 6.27 / 7.12 / 7.42 |
| **Concurrency `N=1` agg / user** | 125.8 / 167.0 tok/s | 86.3 / 128.9 tok/s | 100.4 / 161.6 tok/s |
| **Concurrency `N=2` agg / user** | 140.4 / 117.9 tok/s (`eff=0.56`) | 150.7 / 95.1 tok/s (`eff=0.87`) | 141.6 / 90.8 tok/s (`eff=0.71`) |
| **Concurrency `N=4` agg / user** | 203.4 / 63.0 tok/s (`eff=0.4`) | 210.9 / 66.2 tok/s (`eff=0.61`) | 157.3 / 66.6 tok/s (`eff=0.39`) |
| **8K Prefix Cache (Cold → Warm TTFT)** | 1255.7 → **1111.9 ms** (`1.13×`, cached=`1024`) | 1748.7 → **120.8 ms** (`14.48×`) | 1858.6 → **115.6 ms** (`16.08×`) |
| **Mini-NIAH (Passkey 2×3)** | **6/6** (`lengths=[8192, 37888]`) | — | — |
| **Power (`tok/s/W` · `J/tok` · Avg W)** | **0.644** · 1.552 · 263.1W (peak 332.0W) | **0.595** · 1.681 · 213.8W | **0.975** · 1.026 · 165.9W |
| **Peak VRAM** | **14.66 GiB / 15.92 GiB** | 13.89 GiB / 15.92 GiB | 13.52 GiB / 15.92 GiB |
| **PPL / Greedy Parity** | `n/a` (greedy prefix match `53.0%`, exact `2/8`) | PPL `None` (`n/a`) | — |
| **Usability Smoke (18 prompts)** | **18/18** (JSON/Tool `8/8`, IFEval `10/10`, think leaks `0`) | — | — |
