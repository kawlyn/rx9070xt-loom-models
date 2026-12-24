# Qwen3-Coder-REAP-25B-A3B (`IQ4_XS`) — RX 9070 XT Benchmarks

- **Context (`chat-16gb`):** `8192` (`rows=1, prefill=512` inside `--memory_bytes=15000000000`)
- **Load time:** `2.03s` (Loom) vs `10.53s` (`llama.cpp` ROCm `b12973`)

| Case | Loom TTFT (ms) | `llama.cpp` TTFT (ms) | Loom dec (tok/s) | `llama.cpp` dec (tok/s) | Loom pp (tok/s) | `llama.cpp` pp (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `short` | 62.8 | 73.3 | 155.4 | 48.2 | 318.7 | 273.0 |
| `essay` | 64.6 | 46.8 | 155.4 | 86.3 | 417.8 | 577.3 |
| `code` | 39.8 | 47.0 | 153.6 | 97.9 | 829.3 | 702.2 |
| `1k_pp` | 188.2 | 205.7 | 142.7 | 93.0 | 5419.1 | 4957.7 |
| `2k_dec` | 367.2 | 431.5 | 130.1 | 93.4 | 5531.6 | 4706.8 |

## Validation Notes

- **69/69** GPU kernel tests passed (44/44 kernels covered; patched `gen_moe.py` to support `E=103` non-multiple-of-8 REAP experts).
- Native fast `iq4_xs` MoE kernels: **+80.1%** essay decode (`155.4` vs `86.3`), **+56.9%** code decode (`153.6` vs `97.9`), **+39.3%** 2k decode (`130.1` vs `93.4`), **5.2× faster cold load** (`2.03s` vs `10.53s`) vs `llama.cpp` ROCm `b12973`.
- `short` exact (`5/5`), `2k_dec` 546-char exact prefix.
- **Lemonade E2E:** cold chat (`Paris`), SSE stream (`111.4 ms` / `117.2 tok/s`), `get_weather` tool call (`0.33s`), multi-turn (`Teal`).
