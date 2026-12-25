# Mellum2.1-12B-A2.5B-Instruct (`MTP-MXFP4_MOE`) — RX 9070 XT Benchmarks

- **Context (`chat-16gb`):** `65536` (`rows=4, prefill=1024, depth=3` inside `--memory_bytes=15000000000`)
- **Load time:** `2.67s` (Loom MTP `d=3`) vs `4.12s` (`llama.cpp` ROCm `b12973`, non-MTP)

| Case | Loom TTFT (ms) | `llama.cpp` TTFT (ms) | Loom dec (tok/s) | `llama.cpp` dec (tok/s) | Loom pp (tok/s) | `llama.cpp` pp (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `short` | 48.9 | 218.1 | 90.3 | 81.2 | 408.7 | 91.7 |
| `essay` | 51.1 | 47.2 | 218.2 | 124.8 | 548.3 | 593.2 |
| `code` | 24.6 | 47.6 | 258.0 | 138.8 | 1384.8 | 714.6 |
| `1k_pp` | 106.5 | 211.8 | 192.6 | 130.2 | 9588.7 | 4820.3 |
| `2k_dec` | 203.1 | 369.5 | 180.5 | 134.5 | 10018.2 | 5507.3 |
| `8k_pp` | 783.1 | 1124.5 | 174.6 | 125.1 | 10243.0 | 7132.9 |
| `8k_dec` | 688.7 | 1061.1 | 181.9 | 130.2 | 11665.4 | 7571.7 |

## Validation Notes

- **90/90** GPU kernel tests passed (`57/59` launched kernels covered; native `mxfp4/mxfp4` 64-expert MoE + NextN MTP + 3:1 sliding-window attention + YaRN global scaling).
- **64K context (`65536`)** with **`rows=4`** inside `--memory_bytes=15000000000` (`weights=7.27 GB`, `workspace=4.83 GB`, `scratch=1.60 GB`, `kv=59,392 B/pos`).
- **1.54× faster cold load** (`2.67s` vs `4.12s`), **+74.8%** essay decode (`218.2` vs `124.8 tok/s`), **+85.9%** code decode (`258.0` vs `138.8 tok/s`), and **1.44×–1.99× faster prefill** (`9,589–11,665 tok/s`).
- Greedy parity vs `llama.cpp`: `short` **EXACT**, `code` **EXACT**, `2k_dec` 776/914, `essay` 268/1276, `8k_dec` 240/911, `8k_pp` 32/57, `1k_pp` 24/78.
- **Lemonade E2E:** cold chat (`Paris`, `5.56s`), SSE stream (`ttft=91.3 ms` / `145.2 tok/s`, `ct=91`), thinking skipped (`thinking=never`), `get_weather` tool call (`0.15s`), multi-turn (`teal`, `0.04s`).

## v2 Serving, Integrity & Efficiency

| Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- |
| **ITL (p50 / p95 / p99 ms)** | 11.76 / 16.87 / 25.57 | 7.4 / 9.95 / 10.2 | 5.9 / 6.87 / 10.06 |
| **Concurrency `N=1` agg / user** | 146.6 / 177.6 tok/s | 84.1 / 124.3 tok/s | 104.6 / 155.8 tok/s |
| **Concurrency `N=2` agg / user** | 250.6 / 142.4 tok/s (`eff=0.85`) | 149.5 / 113.2 tok/s (`eff=0.89`) | 185.5 / 132.9 tok/s (`eff=0.89`) |
| **Concurrency `N=4` agg / user** | 241.7 / 83.3 tok/s (`eff=0.41`) | 272.5 / 85.2 tok/s (`eff=0.81`) | 220.0 / 72.1 tok/s (`eff=0.53`) |
| **8K Prefix Cache (Cold → Warm TTFT)** | 896.1 → **794.9 ms** (`1.13×`, cached=`1024`) | 1307.3 → **99.5 ms** (`13.14×`) | 1729.5 → **142.8 ms** (`12.11×`) |
| **Mini-NIAH (Passkey 2×3)** | **6/6** (`lengths=[8192, 64512]`) | — | — |
| **Power (`tok/s/W` · `J/tok` · Avg W)** | **0.728** · 1.373 · 279.4W (peak 313.0W) | **0.702** · 1.425 · 188.8W | **1.462** · 0.684 · 115.5W |
| **Peak VRAM** | **10.76 GiB / 15.92 GiB** | 9.65 GiB / 15.92 GiB | 9.98 GiB / 15.92 GiB |
| **PPL / Greedy Parity** | `n/a` (greedy prefix match `94.0%`, exact `6/8`) | PPL `None` (`n/a`) | — |
| **Usability Smoke (18 prompts)** | **16/18** (JSON/Tool `8/8`, IFEval `8/10`, think leaks `0`) | — | — |
