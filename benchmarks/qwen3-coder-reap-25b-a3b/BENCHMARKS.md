# Benchmarks — Qwen3-Coder-REAP-25B-A3B (`IQ4_XS`)

Measured end-to-end via **`lemonade-server 2026.51.5`** on **AMD Radeon RX 9070 XT** (`gfx1201`, 16 GB VRAM) at `ctx=8192`, `rows=1`, `prefill=512`.

| Case | Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- | :--- |
| Cold Load | `load_s` | **1.67 s** | 10.74 s | 8.58 s |
| `short` | Short TTFT (`ms`) | **65.4** | 86.3 | 60.0 |
| `essay` | Essay Decode (`tok/s`) | **156.0** | 88.2 | 151.9 |
| `code` | Code Decode (`tok/s`) | **155.7** | 98.4 | 177.1 |
| `1k_pp` | 1K Prefill (`tok/s`) | **5298.2** | 4790.2 | 2243.1 |
| `2k_dec` | 2K Decode (`tok/s`) | **130.5** | 95.2 | 148.7 |

## v2 Serving, Integrity & Efficiency

Measured end-to-end via **`lemonade-server 2026.51.5`** (`http://127.0.0.1:13305`).

| Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- |
| **ITL (p50 / p95 / p99 ms)** | 6.8 / 18.87 / 19.56 | 10.26 / 17.07 / 17.37 | 6.28 / 7.77 / 7.95 |
| **Concurrency `N=1` agg / user** | 103.1 / 132.9 tok/s | — | — |
| **Concurrency `N=2` agg / user** | — | — | — |
| **Concurrency `N=4` agg / user** | — | — | — |
| **8K Prefix Cache (Cold → Warm TTFT)** | — | — | — |
| **Mini-NIAH (Passkey 2×3)** | **3/3** (`lengths=[7168]`) | — | — |
| **Power (`tok/s/W` · `J/tok` · Avg W)** | **0.553** · 1.809 · 266.6W (peak 357.0W) | **0.494** · 2.025 · 190.2W | **1.111** · 0.9 · 143.3W |
| **Peak VRAM** | **14.96 GiB / 15.92 GiB** | 15.28 GiB / 15.92 GiB | 14.9 GiB / 15.92 GiB |
| **PPL / Greedy Parity** | `n/a` (greedy prefix match `91.0%`, exact `6/8`) | PPL `None` (`n/a`) | — |
| **Usability Smoke (18 prompts)** | **18/18** (JSON/Tool `8/8`, IFEval `10/10`, think leaks `0`) | — | — |
