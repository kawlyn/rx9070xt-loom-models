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
