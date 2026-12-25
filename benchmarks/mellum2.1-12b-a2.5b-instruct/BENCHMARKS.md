# Benchmarks — Mellum2.1 Instruct (`MXFP4_MOE`, `d=3`)

Measured end-to-end via **`lemonade-server 2026.51.5`** on **AMD Radeon RX 9070 XT** (`gfx1201`, 16 GB VRAM) at `ctx=65536`, `rows=4`, `prefill=1024`.

| Case | Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- | :--- |
| Cold Load | `load_s` | **2.67 s** | 7.28 s | 4.87 s |
| `short` | Short TTFT (`ms`) | **91.1** | 207.8 | 60.6 |
| `essay` | Essay Decode (`tok/s`) | **200.6** | 136.0 | 142.8 |
| `code` | Code Decode (`tok/s`) | **256.4** | 198.9 | 178.5 |
| `1k_pp` | 1K Prefill (`tok/s`) | **9163.3** | 4999.7 | 2220.2 |
| `2k_dec` | 2K Decode (`tok/s`) | **179.7** | 142.4 | 123.6 |
| `8k_pp` | 8K Prefill (`tok/s`) | **10093.6** | 6500.8 | 4602.2 |
| `8k_dec` | 8K Decode (`tok/s`) | **178.6** | 154.3 | 158.3 |

## v2 Serving, Integrity & Efficiency

Measured end-to-end via **`lemonade-server 2026.51.5`** (`http://127.0.0.1:13305`).

| Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- |
| **ITL (p50 / p95 / p99 ms)** | 11.88 / 14.53 / 26.44 | 0.06 / 20.4 / 21.08 | 0.06 / 19.14 / 20.54 |
| **Concurrency `N=1` agg / user** | 144.6 / 175.1 tok/s | 87.0 / 130.9 tok/s | 80.9 / 116.0 tok/s |
| **Concurrency `N=2` agg / user** | 245.0 / 139.0 tok/s (`eff=0.85`) | 164.5 / 100.2 tok/s (`eff=0.95`) | 132.5 / 84.9 tok/s (`eff=0.82`) |
| **Concurrency `N=4` agg / user** | 295.3 / 89.6 tok/s (`eff=0.51`) | 174.3 / 63.6 tok/s (`eff=0.5`) | 166.2 / 54.5 tok/s (`eff=0.51`) |
| **8K Prefix Cache (Cold → Warm TTFT)** | 903.1 → **811.1 ms** (`1.11×`, cached=`1024`) | 1503.0 → **109.0 ms** (`13.79×`) | 1890.5 → **134.0 ms** (`14.11×`) |
| **Mini-NIAH (Passkey 2×3)** | **6/6** (`lengths=[8192, 64512]`) | — | — |
| **Power (`tok/s/W` · `J/tok` · Avg W)** | **0.714** · 1.4 · 285.3W (peak 310.0W) | **0.764** · 1.309 · 206.7W | **1.382** · 0.723 · 109.1W |
| **Peak VRAM** | **10.98 GiB / 15.92 GiB** | 9.98 GiB / 15.92 GiB | 9.51 GiB / 15.92 GiB |
| **PPL / Greedy Parity** | `n/a` (greedy prefix match `86.2%`, exact `4/8`) | PPL `None` (`n/a`) | — |
| **Usability Smoke (18 prompts)** | **16/18** (JSON/Tool `8/8`, IFEval `8/10`, think leaks `0`) | — | — |
