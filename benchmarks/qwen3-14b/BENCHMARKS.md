# qwen3-14b (`Q4_K_M`) — RX 9070 XT Benchmarks

- **Context (`chat-16gb`):** `27648` (`rows=4, prefill=1024` inside `--memory_bytes=15000000000`)
- **Load time:** `2.05s` (Loom) vs `5.83s` (`llama.cpp` ROCm `b12973`)

| Case | Loom TTFT (ms) | `llama.cpp` TTFT (ms) | Loom dec (tok/s) | `llama.cpp` dec (tok/s) | Loom pp (tok/s) | `llama.cpp` pp (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `short` | 47.3 | 109.0 | 62.6 | 39.0 | 507.1 | 220.2 |
| `essay` | 47.7 | 56.7 | 62.3 | 54.0 | 650.2 | 546.8 |
| `code` | 35.2 | 55.6 | 62.3 | 55.3 | 1050.6 | 665.9 |
| `1k_pp` | 280.5 | 456.2 | 60.0 | 53.4 | 3650.6 | 2244.5 |
| `2k_dec` | 566.4 | 948.5 | 57.8 | 52.6 | 3592.8 | 2145.5 |
| `8k_pp` | 2562.3 | 3721.0 | 52.0 | 47.9 | 3131.5 | 2156.4 |
| `8k_dec` | 2286.7 | 4054.5 | 52.3 | 47.0 | 3514.6 | 1982.2 |

## Greedy Equivalence vs `llama.cpp` ROCm `b12973`

- `short`: **EXACT 5/5 chars** (`Paris`)
- `code`: **EXACT 1,114/1,114 chars**
- `essay` / `2k_dec` / `8k_dec`: standard float near-tie divergence only.
