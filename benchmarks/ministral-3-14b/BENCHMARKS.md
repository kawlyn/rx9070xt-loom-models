# Benchmarks — Ministral 3 14B (`Q4_K_M`)

Measured end-to-end via **`lemonade-server 2026.51.5`** on **AMD Radeon RX 9070 XT** (`gfx1201`, 16 GB VRAM) at `ctx=32768`, `rows=4`, `prefill=1024`.

| Case | Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- | :--- |
| Cold Load | `load_s` | **2.67 s** | 8.08 s | 5.53 s |
| `short` | Short TTFT (`ms`) | **43.3** | 52.5 | 59.0 |
| `essay` | Essay Decode (`tok/s`) | **65.4** | 55.2 | 51.9 |
| `code` | Code Decode (`tok/s`) | **65.7** | 55.8 | 52.2 |
| `1k_pp` | 1K Prefill (`tok/s`) | **3886.0** | 3766.2 | 2458.7 |
| `2k_dec` | 2K Decode (`tok/s`) | **60.8** | 53.1 | 52.4 |
| `8k_pp` | 8K Prefill (`tok/s`) | **3462.6** | 2293.4 | 2176.1 |
| `8k_dec` | 8K Decode (`tok/s`) | **55.4** | 48.8 | 48.2 |

## v2 Serving, Integrity & Efficiency

Measured end-to-end via **`lemonade-server 2026.51.5`** (`http://127.0.0.1:13305`).

| Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- |
| **ITL (p50 / p95 / p99 ms)** | 16.2 / 18.34 / 30.07 | 18.76 / 20.83 / 21.82 | 19.35 / 22.41 / 22.9 |
| **Concurrency `N=1` agg / user** | 51.9 / 62.0 tok/s | 41.6 / 53.1 tok/s | 41.6 / 53.6 tok/s |
| **Concurrency `N=2` agg / user** | 100.3 / 57.8 tok/s (`eff=0.97`) | 70.4 / 44.1 tok/s (`eff=0.85`) | 75.8 / 48.8 tok/s (`eff=0.91`) |
| **Concurrency `N=4` agg / user** | 169.7 / 51.3 tok/s (`eff=0.82`) | 110.9 / 35.0 tok/s (`eff=0.67`) | 113.4 / 40.7 tok/s (`eff=0.68`) |
| **8K Prefix Cache (Cold → Warm TTFT)** | 2417.0 → **2165.5 ms** (`1.12×`, cached=`1024`) | 5809.0 → **72.9 ms** (`79.68×`) | 5221.4 → **70.5 ms** (`74.06×`) |
| **Mini-NIAH (Passkey 2×3)** | **6/6** (`lengths=[8192, 31744]`) | — | — |
| **Power (`tok/s/W` · `J/tok` · Avg W)** | **0.215** · 4.66 · 288.1W (peak 340.0W) | **0.19** · 5.263 · 280.1W | **0.339** · 2.947 · 150.8W |
| **Peak VRAM** | **12.71 GiB / 15.92 GiB** | 14.59 GiB / 15.92 GiB | 14.46 GiB / 15.92 GiB |
| **PPL / Greedy Parity** | `n/a` (greedy prefix match `24.5%`, exact `0/8`) | PPL `None` (`n/a`) | — |
| **Usability Smoke (18 prompts)** | **12/18** (JSON/Tool `4/8`, IFEval `8/10`, think leaks `0`) | — | — |
