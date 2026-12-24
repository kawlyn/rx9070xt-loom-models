# Devstral Small 2 24B Instruct 2512 (`Q3_K_M`) — RX 9070 XT Benchmarks

- **Context (`chat-16gb`):** `14336` (`rows=4, prefill=1024` inside `--memory_bytes=15000000000`)
- **Load time:** `4.08s` (Loom) vs `30.94s` (`llama.cpp` ROCm `b12973`)

| Case | Loom TTFT (ms) | `llama.cpp` TTFT (ms) | Loom dec (tok/s) | `llama.cpp` dec (tok/s) | Loom pp (tok/s) | `llama.cpp` pp (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `short` | 135.3 | 56.8 | 33.2 | 40.5 | 110.9 | 9984.6 |
| `essay` | 253.9 | 58.4 | 32.5 | 41.6 | 86.6 | 9829.4 |
| `code` | 257.0 | 62.7 | 32.8 | 41.7 | 112.8 | 9266.3 |
| `1k_pp` | 1081.4 | 693.9 | 32.3 | 41.1 | 938.6 | 2258.2 |
| `2k_dec` | 2148.0 | 1500.9 | 31.4 | 40.4 | 943.2 | 1717.7 |
| `8k_pp` | 9100.2 | 5395.7 | 28.9 | 37.8 | 880.8 | 1587.7 |
| `8k_dec` | 8301.9 | 5196.6 | 29.5 | 37.9 | 967.0 | 1651.1 |

## Validation Notes

- **74/74** GPU kernel tests passed (45/45 kernels covered; includes `gen_llm.py` `%chbase` fix for the `t16` chunk loop).
- Greedy parity vs `llama.cpp` ROCm `b12973`: `p9k` (`9,525` tokens, past `8,192` `attn_temp_scale`) **EXACT 279/279 chars**; `essay` 565-char exact prefix.
- **7.6× faster cold load** (`4.08s` vs `30.94s`); `q3_k` uses Loom v0.3.0 starter non-RDNA4 fallback matvecs, so decode/prefill trail `llama.cpp` ROCm (`32.8` vs `41.7 tok/s`, `967` vs `1,651 tok/s`).
- **Lemonade E2E:** cold chat (`Paris`), SSE stream (`32.2 tok/s`), `get_weather` tool call (`0.74s`), multi-turn (`Teal.`).
