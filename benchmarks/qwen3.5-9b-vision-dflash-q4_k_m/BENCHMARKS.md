# Benchmarks — Qwen3.5 9B Vision + DFlash2 (`Q4_K_M`)

Measured end-to-end via **direct harness (`bench_v2_direct.py`: loom-serve `v0.3.0` / llama.cpp `b12973`)** on **AMD Radeon RX 9070 XT** (`gfx1201`, 16 GB VRAM, kernel 7.4.0-6) at `ctx=16384`, `rows=4`, `prefill=1024`.
> `ctx=16384` is this bundle's native ceiling: DFlash2 speculative decoding requires pooled epochs, which Loom caps at ~22.5K context (a 64K definition fails registration with code 3). The drafter-free vision bundle (A) has no such cap.

| Case | Metric | Loom (`v0.3.0` + DFlash2 d3) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- | :--- |
| `Cold Load` | load_s | 3.02 s | 3.02 s | **3.01 s** |
| `short` | Short TTFT (ms) | **21.4** | 137.6 | 115.2 |
| `essay` | Essay Decode (tok/s) | **154.2** | 76.8 | 87.9 |
| `code` | Code Decode (tok/s) | **219.6** | 80.7 | 89.4 |
| `1k_pp` | 1K Prefill (tok/s) | **5720.7** | 2991.8 | 2510.1 |
| `2k_dec` | 2K Decode (tok/s) | **127.9** | 79.6 | 89.0 |
| `8k_pp` | 8K Prefill (tok/s) | **5474.6** | 3833.6 | 3585.3 |
| `8k_dec` | 8K Decode (tok/s) | **124.1** | 76.8 | 86.1 |

## v2 Serving, Integrity & Efficiency

| Metric | Loom (`v0.3.0` + DFlash2 d3) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- |
| **ITL (p50 / p95 / p99 ms)** | 16.74 / 19.61 / 24.29 | 12.68 / 15.69 / 15.8 | 11.31 / 12.17 / 12.58 |
| **Concurrency `N=1` agg / user** | 105.5 / 136.2 tok/s | 56.2 / 79.1 tok/s | 61.8 / 89.6 tok/s |
| **Concurrency `N=2` agg / user** | 146.3 / 83.2 tok/s (`eff=0.69`) | 93.4 / 54.7 tok/s (`eff=0.83`) | 91.6 / 72.9 tok/s (`eff=0.74`) |
| **Concurrency `N=4` agg / user** | 245.4 / 75.1 tok/s (`eff=0.58`) | 151.3 / 50.1 tok/s (`eff=0.67`) | 174.8 / 63.1 tok/s (`eff=0.71`) |
| **8K Prefix Cache (Cold → Warm TTFT)** | 1474.5 → **1298.3 ms** (`1.14×`, cached=`1024`) | 2293.0 → **250.0 ms** (`9.17×`, cached=`7669`) | 2629.5 → **260.4 ms** (`10.1×`, cached=`7669`) |
| **Mini-NIAH (Passkey 2×3)** | **6/6** (`lengths=[8192, 15360]`) | **6/6** (`lengths=[8192, 15360]`) | **6/6** (`lengths=[8192, 15360]`) |
| **Power (`tok/s/W` · `J/tok` · Avg W)** | **0.52** · 1.923 · 300.8W (peak 352.0W) | **0.29** · 3.453 · 271.0W (peak 340.0W) | **0.369** · 2.712 · 238.9W (peak 374.0W) |
| **Peak VRAM** | 10.39 GiB / 15.92 GiB | 7.8 GiB / 15.92 GiB | 7.57 GiB / 15.92 GiB |
| **PPL / Logprobs** | `n/a` () | `n/a` () | `partial` () |
| **Usability Smoke (18 prompts)** | **18/18** (JSON/Tool `8/8`, IFEval `10/10`, think leaks `0`) | **18/18** (JSON/Tool `8/8`, IFEval `10/10`, think leaks `0`) | **18/18** (JSON/Tool `8/8`, IFEval `10/10`, think leaks `0`) |

Vision correctness for this bundle: 6/6 image gate on all 4 fleet devices (9070 XT, 9060 XT*, 780M, Z1E) and greedy token parity vs the base model — see the vision-round results. \*9060 XT: DFlash2 does not fit 8 GB; the drafter-free vision bundle covers that slot.
