# gpt-oss-20b (`Q4_K_M`) — RX 9070 XT Benchmarks

- **Context (`chat-16gb`):** `38912` (`rows=4, prefill=1024` inside `--memory_bytes=15000000000`)
- **Load time:** `1.52s` (Loom) vs `8.52s` (`llama.cpp` ROCm `b12973`)

| Case | Loom TTFT (ms) | `llama.cpp` TTFT (ms) | Loom dec (tok/s) | `llama.cpp` dec (tok/s) | Loom pp (tok/s) | `llama.cpp` pp (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `short` | 55.7 | 114.4 | 233.8 | 117.6 | 1219.9 | 690.7 |
| `essay` | 56.6 | 110.3 | 180.9 | 98.2 | 1325.6 | 779.5 |
| `code` | 57.1 | 106.9 | 180.4 | 123.1 | 1435.8 | 870.2 |
| `1k_pp` | 206.6 | 586.0 | 185.3 | 101.2 | 5170.7 | 1841.2 |
| `2k_dec` | 385.7 | 772.8 | 166.8 | 90.0 | 5390.1 | 2704.3 |
| `8k_pp` | 1074.8 | 2147.0 | 168.4 | 96.7 | 7506.2 | 3762.9 |
| `8k_dec` | 1071.8 | 1340.5 | 153.0 | 125.1 | 7540.0 | 6036.6 |

## Notes

- Benchmarked with `reasoning_effort=low` so short prompts produce final `content` cleanly.
- `short`: **EXACT 5/5 chars** (`Paris`); 11-token prompt offset on longer prompts from Harmony system header formatting.

## v2 Serving, Integrity & Efficiency

| Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- |
| **ITL (p50 / p95 / p99 ms)** | 6.01 / 7.91 / 8.33 | 7.58 / 9.63 / 9.72 | 6.36 / 7.09 / 7.51 |
| **Concurrency `N=1` agg / user** | 125.8 / 167.6 tok/s | 85.5 / 128.0 tok/s | 97.2 / 151.6 tok/s |
| **Concurrency `N=2` agg / user** | 193.0 / 123.2 tok/s (`eff=0.77`) | 150.9 / 94.7 tok/s (`eff=0.88`) | 96.3 / 91.9 tok/s (`eff=0.5`) |
| **Concurrency `N=4` agg / user** | 248.9 / 76.3 tok/s (`eff=0.49`) | 214.8 / 67.8 tok/s (`eff=0.63`) | 196.0 / 67.1 tok/s (`eff=0.5`) |
| **8K Prefix Cache (Cold → Warm TTFT)** | 1250.1 → **1103.2 ms** (`1.13×`, cached=`1024`) | 1847.3 → **137.2 ms** (`13.46×`) | 1904.7 → **116.2 ms** (`16.39×`) |
| **Mini-NIAH (Passkey 2×3)** | **6/6** (`lengths=[8192, 37888]`) | — | — |
| **Power (`tok/s/W` · `J/tok` · Avg W)** | **0.647** · 1.546 · 256.4W (peak 306.0W) | **0.614** · 1.628 · 214.2W | **1.046** · 0.956 · 151.3W |
| **Peak VRAM** | **14.63 GiB / 15.92 GiB** | 13.37 GiB / 15.92 GiB | 14.01 GiB / 15.92 GiB |
| **PPL / Greedy Parity** | `n/a` (greedy prefix match `53.0%`, exact `2/8`) | PPL `None` (`n/a`) | — |
| **Usability Smoke (18 prompts)** | **18/18** (JSON/Tool `8/8`, IFEval `10/10`, think leaks `0`) | — | — |
