# Benchmarks — Gemma 4 E4B MTP + Vision (`d=3`)

Measured end-to-end via **`lemonade-server 2026.51.5`** on **AMD Radeon RX 9070 XT** (`gfx1201`, 16 GB VRAM) at `ctx=32768`, `rows=4`, `prefill=1024`.

| Case | Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- | :--- |
| Cold Load | `load_s` | **3.82 s** | 5.13 s | 4.67 s |
| `short` | Short TTFT (`ms`) | **28.1** | 184.2 | 49.7 |
| `essay` | Essay Decode (`tok/s`) | **164.2** | 98.3 | 124.2 |
| `code` | Code Decode (`tok/s`) | **273.0** | 152.4 | 168.8 |
| `1k_pp` | 1K Prefill (`tok/s`) | **8517.2** | 5504.5 | 3250.9 |
| `2k_dec` | 2K Decode (`tok/s`) | **169.3** | 93.5 | 100.8 |
| `8k_pp` | 8K Prefill (`tok/s`) | **8373.9** | 6620.9 | 6389.3 |
| `8k_dec` | 8K Decode (`tok/s`) | **180.3** | 104.1 | 132.3 |

## v2 Serving, Integrity & Efficiency

Measured end-to-end via **`lemonade-server 2026.51.5`** (`http://127.0.0.1:13305`).

| Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- |
| **ITL (p50 / p95 / p99 ms)** | 11.98 / 15.51 / 15.91 | 4.89 / 27.44 / 28.51 | 4.25 / 18.45 / 20.8 |
| **Concurrency `N=1` agg / user** | 143.3 / 178.5 tok/s | 58.4 / 88.3 tok/s | 84.5 / 107.4 tok/s |
| **Concurrency `N=2` agg / user** | 199.2 / 112.8 tok/s (`eff=0.7`) | 151.4 / 90.6 tok/s (`eff=1.3`) | 111.6 / 72.8 tok/s (`eff=0.66`) |
| **Concurrency `N=4` agg / user** | 345.2 / 103.2 tok/s (`eff=0.6`) | 202.0 / 60.4 tok/s (`eff=0.86`) | 154.7 / 46.7 tok/s (`eff=0.46`) |
| **8K Prefix Cache (Cold → Warm TTFT)** | 943.1 → **831.2 ms** (`1.13×`, cached=`1024`) | 1323.1 → **84.0 ms** (`15.75×`) | 1342.9 → **90.9 ms** (`14.77×`) |
| **Mini-NIAH (Passkey 2×3)** | **6/6** (`lengths=[8192, 31744]`) | — | — |
| **Power (`tok/s/W` · `J/tok` · Avg W)** | **0.943** · 1.06 · 208.5W (peak 361.0W) | **0.638** · 1.569 · 175.8W | **1.217** · 0.822 · 108.1W |
| **Peak VRAM** | **7.7 GiB / 15.92 GiB** | 6.11 GiB / 15.92 GiB | 5.76 GiB / 15.92 GiB |
| **PPL / Greedy Parity** | `n/a` (greedy prefix match `98.5%`, exact `7/8`) | PPL `None` (`n/a`) | — |
| **Usability Smoke (18 prompts)** | **18/18** (JSON/Tool `8/8`, IFEval `10/10`, think leaks `0`) | — | — |
