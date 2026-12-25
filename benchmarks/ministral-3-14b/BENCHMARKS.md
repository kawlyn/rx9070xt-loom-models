# ministral-3-14b (`Q4_K_M`) — RX 9070 XT Benchmarks

- **Context (`chat-16gb`):** `32768` (`rows=4, prefill=1024` inside `--memory_bytes=15000000000`)
- **Load time:** `2.03s` (Loom) vs `4.67s` (`llama.cpp` ROCm `b12973`)

| Case | Loom TTFT (ms) | `llama.cpp` TTFT (ms) | Loom dec (tok/s) | `llama.cpp` dec (tok/s) | Loom pp (tok/s) | `llama.cpp` pp (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `short` | 25.7 | 46.5 | 65.7 | 45.7 | 584.7 | 11775.7 |
| `essay` | 43.2 | 47.5 | 66.1 | 55.5 | 509.4 | 11693.6 |
| `code` | 42.9 | 36.0 | 66.0 | 55.7 | 676.6 | 15602.4 |
| `1k_pp` | 260.0 | 408.0 | 64.1 | 54.6 | 3904.5 | 3793.8 |
| `2k_dec` | 518.8 | 921.0 | 61.4 | 53.7 | 3905.3 | 2778.4 |
| `8k_pp` | 2312.9 | 3397.3 | 55.7 | 49.0 | 3465.4 | 2516.1 |
| `8k_dec` | 2060.8 | 3787.1 | 55.6 | 49.2 | 3895.7 | 2260.5 |

## Matched-System-Prompt Greedy Parity vs `llama.cpp` ROCm `b12973`

- `essay` (`pt=21`): **EXACT 608/608 chars**
- `p17k` (`pt=17525`, past `16,384` `attn_temp_scale` floor-scale threshold): **EXACT 463/463 chars**

## v2 Serving, Integrity & Efficiency

| Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- |
| **ITL (p50 / p95 / p99 ms)** | 16.21 / 18.48 / 30.12 | 18.72 / 20.7 / 21.3 | 19.17 / 22.47 / 22.67 |
| **Concurrency `N=1` agg / user** | 52.0 / 62.1 tok/s | 42.1 / 53.4 tok/s | 41.3 / 54.5 tok/s |
| **Concurrency `N=2` agg / user** | 101.5 / 58.0 tok/s (`eff=0.98`) | 70.6 / 44.3 tok/s (`eff=0.84`) | 77.1 / 44.8 tok/s (`eff=0.93`) |
| **Concurrency `N=4` agg / user** | 170.0 / 51.4 tok/s (`eff=0.82`) | 111.4 / 35.1 tok/s (`eff=0.66`) | 111.3 / 40.5 tok/s (`eff=0.67`) |
| **8K Prefix Cache (Cold → Warm TTFT)** | 2415.5 → **2158.9 ms** (`1.12×`, cached=`1024`) | 4947.8 → **61.9 ms** (`79.93×`) | 5311.1 → **76.0 ms** (`69.88×`) |
| **Mini-NIAH (Passkey 2×3)** | **6/6** (`lengths=[8192, 31744]`) | — | — |
| **Power (`tok/s/W` · `J/tok` · Avg W)** | **0.217** · 4.618 · 285.3W (peak 316.0W) | **0.187** · 5.336 · 285.2W | **0.326** · 3.068 · 158.3W |
| **Peak VRAM** | **12.67 GiB / 15.92 GiB** | 14.43 GiB / 15.92 GiB | 15.1 GiB / 15.92 GiB |
| **PPL / Greedy Parity** | `n/a` (greedy prefix match `24.5%`, exact `0/8`) | PPL `None` (`n/a`) | — |
| **Usability Smoke (18 prompts)** | **12/18** (JSON/Tool `4/8`, IFEval `8/10`, think leaks `0`) | — | — |
