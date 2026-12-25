# Mellum2.1-12B-A2.5B-Thinking (`MTP-MXFP4_MOE`) — RX 9070 XT Benchmarks

- **Context (`chat-16gb`):** `65536` (`rows=4, prefill=1024, depth=3` inside `--memory_bytes=15000000000`)
- **Load time:** `2.47s` (Loom MTP `d=3`) vs `3.70s` (`llama.cpp` ROCm `b12973`, non-MTP, `--thinking false`)

| Case | Loom TTFT (ms) | `llama.cpp` TTFT (ms) | Loom dec (tok/s) | `llama.cpp` dec (tok/s) | Loom pp (tok/s) | `llama.cpp` pp (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `short` | 49.0 | 47.6 | 92.5 | 82.3 | 530.7 | 546.4 |
| `essay` | 25.3 | 49.9 | 185.3 | 125.8 | 1343.7 | 681.7 |
| `code` | 24.1 | 45.6 | 207.1 | 139.2 | 1661.5 | 877.1 |
| `1k_pp` | 114.4 | 182.1 | 165.7 | 134.1 | 8975.8 | 5638.8 |
| `2k_dec` | 203.7 | 365.1 | 154.1 | 134.6 | 10019.5 | 5589.6 |
| `8k_pp` | 787.5 | 1104.9 | 191.8 | 127.7 | 10193.5 | 7265.0 |
| `8k_dec` | 694.8 | 1118.5 | 174.8 | 129.5 | 11571.3 | 7187.9 |

## Validation Notes

- **90/90** GPU kernel tests passed (`57/59` launched kernels covered; native `mxfp4/mxfp4` 64-expert MoE + NextN MTP + 3:1 sliding-window attention + YaRN global scaling).
- **64K context (`65536`)** with **`rows=4`** inside `--memory_bytes=15000000000` (`weights=7.27 GB`, `workspace=4.83 GB`, `scratch=1.60 GB`, `kv=59,392 B/pos`).
- **1.50× faster cold load** (`2.47s` vs `3.70s`), **+47.3%** essay decode (`185.3` vs `125.8 tok/s`), **+48.8%** code decode (`207.1` vs `139.2 tok/s`), and **1.40×–1.79× faster prefill** (`8,976–11,571 tok/s`).
- Greedy parity vs `llama.cpp`: `short` **EXACT**, `essay` 422/1221, `code` 169/1015, `1k_pp` 70/74, `2k_dec` 94/657, `8k_pp` 11/11, `8k_dec` 76/720.
- **Lemonade E2E:** cold chat (`Paris`, `5.57s`), SSE stream (`ttft=91.5 ms` / `139.7 tok/s`, `ct=86`), thinking toggle (`0.82s`, `reasoning_len=455` -> `'3'`), `get_weather` tool call (`0.17s`), multi-turn (`teal`, `0.04s`).
- Note: Thinking was measured with `enable_thinking: false` in the benchmark suite for apples-to-apples comparison, though the model's `code` prompt still emitted a brief plain-text planning preamble inside `content`, slightly lowering its MTP acceptance rate relative to `Instruct` (`207.1` vs `258.0 tok/s`).
