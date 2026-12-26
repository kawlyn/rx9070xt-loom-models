# Benchmarks — Ling-mini-2.0 (`Q4_K_M`, 16B-A1.4B)

Measured end-to-end via **`lemonade-server 2026.51.5`** on **AMD Radeon RX 9070 XT** (`gfx1201`, 16 GB VRAM) at `ctx=32768`, `rows=4`, `prefill=512`.

| Case | Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- | :--- |
| Cold Load | `load_s` | **1.77 s** | 6.93 s | 5.83 s |
| `short` | Short TTFT (`ms`) | **19.4** | 25.9 | 31.6 |
| `essay` | Essay Decode (`tok/s`) | **291.8** | 175.8 | 251.1 |
| `code` | Code Decode (`tok/s`) | **286.4** | 226.2 | 251.7 |
| `1k_pp` | 1K Prefill (`tok/s`) | **13543.9** | 10130.2 | 3046.6 |
| `2k_dec` | 2K Decode (`tok/s`) | **249.6** | 222.7 | 236.4 |
| `8k_pp` | 8K Prefill (`tok/s`) | **16417.3** | 11298.6 | 8225.4 |
| `8k_dec` | 8K Decode (`tok/s`) | **223.5** | 198.8 | 234.2 |

## v2 Serving, Integrity & Efficiency

Measured end-to-end via **`lemonade-server 2026.51.5`** (`http://127.0.0.1:13305`).

| Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- |
| **ITL (p50 / p95 / p99 ms)** | 3.81 / 10.18 / 13.49 | 4.87 / 6.72 / 6.91 | 4.08 / 4.58 / 5.49 |
| **Concurrency `N=1` agg / user** | 219.6 / 261.2 tok/s | 132.8 / 169.8 tok/s | 164.3 / 223.1 tok/s |
| **Concurrency `N=2` agg / user** | 379.4 / 233.3 tok/s (`eff=0.86`) | 286.2 / 172.1 tok/s (`eff=1.08`) | 274.0 / 176.1 tok/s (`eff=0.83`) |
| **Concurrency `N=4` agg / user** | 543.0 / 179.8 tok/s (`eff=0.62`) | 435.0 / 133.4 tok/s (`eff=0.82`) | 329.7 / 119.1 tok/s (`eff=0.5`) |
| **8K Prefix Cache (Cold → Warm TTFT)** | 682.4 → **637.6 ms** (`1.07×`, cached=`512`) | 1045.9 → **56.3 ms** (`18.58×`) | 1415.9 → **51.3 ms** (`27.6×`) |
| **Mini-NIAH (Passkey 2×3)** | **6/6** (`lengths=[8192, 31744]`) | — | — |
| **Power (`tok/s/W` · `J/tok` · Avg W)** | **1.169** · 0.856 · 224.9W (peak 350.0W) | **1.176** · 0.851 · 175.1W | **2.772** · 0.361 · 87.8W |
| **Peak VRAM** | **12.25 GiB / 15.92 GiB** | 13.54 GiB / 15.92 GiB | 13.14 GiB / 15.92 GiB |
| **PPL / Greedy Parity** | `n/a` (greedy prefix match `67.7%`, exact `4/8`) | PPL `None` (`None`) | — |
| **Usability Smoke (18 prompts)** | **16/18** (JSON/Tool `6/8`, IFEval `10/10`, think leaks `0`) | — | — |
