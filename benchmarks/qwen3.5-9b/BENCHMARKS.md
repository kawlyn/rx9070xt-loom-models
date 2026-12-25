# Benchmarks — Qwen3.5 9B (`Q6_K`)

Measured end-to-end via **`lemonade-server 2026.51.5`** on **AMD Radeon RX 9070 XT** (`gfx1201`, 16 GB VRAM) at `ctx=65536`, `rows=4`, `prefill=1024`.

| Case | Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- | :--- |
| Cold Load | `load_s` | **2.67 s** | 4.83 s | 5.23 s |
| `short` | Short TTFT (`ms`) | **60.3** | 171.8 | 165.1 |
| `essay` | Essay Decode (`tok/s`) | **72.1** | 64.2 | 69.3 |
| `code` | Code Decode (`tok/s`) | **73.8** | 66.0 | 70.5 |
| `1k_pp` | 1K Prefill (`tok/s`) | **5847.0** | 1860.0 | 2173.3 |
| `2k_dec` | 2K Decode (`tok/s`) | **72.5** | 65.1 | 69.1 |
| `8k_pp` | 8K Prefill (`tok/s`) | **5608.4** | 2572.8 | 2887.4 |
| `8k_dec` | 8K Decode (`tok/s`) | **69.3** | 63.7 | 67.3 |

## v2 Serving, Integrity & Efficiency

Measured end-to-end via **`lemonade-server 2026.51.5`** (`http://127.0.0.1:13305`).

| Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- |
| **ITL (p50 / p95 / p99 ms)** | 13.76 / 40.57 / 52.83 | 15.12 / 18.48 / 19.13 | 14.3 / 15.81 / 16.64 |
| **Concurrency `N=1` agg / user** | 62.4 / 71.6 tok/s | 44.8 / 63.9 tok/s | 49.1 / 69.1 tok/s |
| **Concurrency `N=2` agg / user** | 119.8 / 65.6 tok/s (`eff=0.96`) | 76.8 / 46.6 tok/s (`eff=0.86`) | 96.1 / 56.3 tok/s (`eff=0.98`) |
| **Concurrency `N=4` agg / user** | 203.9 / 58.7 tok/s (`eff=0.82`) | 119.7 / 41.1 tok/s (`eff=0.67`) | 133.5 / 50.6 tok/s (`eff=0.68`) |
| **8K Prefix Cache (Cold → Warm TTFT)** | 1425.5 → **1250.3 ms** (`1.14×`, cached=`1024`) | 3708.6 → **375.1 ms** (`9.89×`) | 3031.2 → **327.2 ms** (`9.26×`) |
| **Mini-NIAH (Passkey 2×3)** | **6/6** (`lengths=[8192, 64512]`) | — | — |
| **Power (`tok/s/W` · `J/tok` · Avg W)** | **0.242** · 4.131 · 297.1W (peak 340.0W) | **0.255** · 3.918 · 253.7W | **0.256** · 3.906 · 269.7W |
| **Peak VRAM** | **10.56 GiB / 15.92 GiB** | 10.84 GiB / 15.92 GiB | 10.44 GiB / 15.92 GiB |
| **PPL / Greedy Parity** | `n/a` (greedy prefix match `100.0%`, exact `8/8`) | PPL `None` (`n/a`) | — |
| **Usability Smoke (18 prompts)** | **18/18** (JSON/Tool `8/8`, IFEval `10/10`, think leaks `0`) | — | — |
