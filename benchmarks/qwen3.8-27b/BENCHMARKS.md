# Qwen3.8-27B (`Q3_K_S`) — RX 9070 XT Benchmarks

- **Context (`chat-16gb`):** `12288` (`rows=1, prefill=512` inside `--memory_bytes=15000000000`)
- **Load time:** `2.6s` (Loom) vs `7.43s` (`llama.cpp` ROCm `b12973`)

| Case | Loom TTFT (ms) | `llama.cpp` TTFT (ms) | Loom dec (tok/s) | `llama.cpp` dec (tok/s) | Loom pp (tok/s) | `llama.cpp` pp (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `short` | 427.1 | 483.5 | 24.8 | 27.3 | 56.2 | 49.6 |
| `essay` | 427.9 | 437.3 | 24.8 | 35.1 | 72.5 | 70.9 |
| `code` | 113.9 | 444.3 | 24.7 | 35.4 | 324.7 | 83.3 |
| `1k_pp` | 1559.5 | 1267.8 | 24.6 | 35.2 | 656.6 | 807.7 |
| `2k_dec` | 3116.1 | 2096.3 | 24.4 | 35.1 | 653.4 | 971.2 |
| `8k_pp` | 11632.9 | 6942.1 | 23.9 | 33.9 | 689.8 | 1155.8 |
| `8k_dec` | 11633.2 | 6657.7 | 23.9 | 34.2 | 691.0 | 1207.3 |

## Validation Notes

- **91/91** GPU kernel tests passed (72/72 kernels covered, including Gated DeltaNet hybrid layers).
- Greedy parity vs `llama.cpp` ROCm `b12973`: `short` exact (`5/5`), `code` **EXACT 1,027/1,027 chars**, `essay` 901c prefix, `2k` 688c prefix, `8k` 513c prefix.
- **2.86× faster cold load** (`2.60s` vs `7.43s`) and **3.9× lower code TTFT** (`113.9 ms` vs `444.3 ms`); `q3_k` uses Loom v0.3.0 starter non-RDNA4 fallback matvecs, so decode/prefill trail `llama.cpp` ROCm (`24.8` vs `35.4 tok/s`, `691` vs `1,207 tok/s`).
- **Lemonade E2E:** cold chat (`Paris`), SSE stream (`25.0 tok/s`), thinking toggle (`reasoning_len=286` -> `3`), `get_weather` tool call, multi-turn (`Teal`).
