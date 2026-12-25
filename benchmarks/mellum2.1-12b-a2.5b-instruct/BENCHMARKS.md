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
