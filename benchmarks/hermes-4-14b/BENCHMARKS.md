# Hermes 4 14B (`Q4_K_M`) — RX 9070 XT Benchmarks

- **Context (`chat-16gb`):** `27648` (`rows=4, prefill=1024` inside `--memory_bytes=15000000000`)
- **Load time:** `2.55s` (Loom) vs `64.1s` (`llama.cpp` ROCm `b12973`)

| Case | Loom TTFT (ms) | `llama.cpp` TTFT (ms) | Loom dec (tok/s) | `llama.cpp` dec (tok/s) | Loom pp (tok/s) | `llama.cpp` pp (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `short` | 35.0 | 66.7 | 61.7 | 31.9 | 971.6 | 509.5 |
| `essay` | 35.6 | 144.4 | 61.7 | 50.7 | 1151.3 | 284.0 |
| `code` | 35.5 | 94.5 | 61.3 | 54.4 | 1325.3 | 497.4 |
| `1k_pp` | 313.8 | 463.8 | 59.9 | 52.9 | 3294.6 | 2229.2 |
| `2k_dec` | 569.1 | 943.3 | 57.1 | 52.2 | 3593.7 | 2168.0 |
| `8k_pp` | 2569.3 | 3754.7 | 51.0 | 47.1 | 3126.9 | 2139.7 |
| `8k_dec` | 2305.1 | 4179.1 | 49.6 | 47.7 | 3490.9 | 1925.5 |

## Validation Notes

- **72/72** GPU kernel tests passed (`43/43` launched kernels covered; native `q4_k` + `q6_k` kernels).
- **25.1× faster cold load** (`2.55s` vs `64.1s`), **+21.7%** essay decode, **+12.7%** code decode, **+46–81%** prefill throughput vs `llama.cpp` ROCm `b12973`.
- Greedy parity: `short` exact (`Paris`); `essay` 654-char exact prefix; `8k_dec` 568-char exact prefix; `1k_pp` 112-char exact prefix; `2k_dec` 125-char exact prefix. (On `code`, `llama.cpp` emitted `<think>` while Loom answered directly.)
- **Lemonade E2E:** cold chat (`Paris`), SSE stream (`ttft=62.8 ms` / `57.4 tok/s`), `get_weather` tool call (`0.54s`), multi-turn (`Teal.`, `0.08s`).
