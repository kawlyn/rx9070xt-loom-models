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
