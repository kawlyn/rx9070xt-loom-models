# Qwen3.5 4B (`Q8_0`) — RX 9070 XT Benchmarks

- **Presets:** `chat-16gb` (`ctx=65536, rows=4, pf=1024` @ 15 GB) · `chat-8gb` (`ctx=32768, rows=1, pf=512` @ 7.5 GB, for 8 GB RX 9060)
- **Load time:** `2.02s` (Loom) vs `3.61s` (`llama.cpp` ROCm `b12973`)

| Case | Loom TTFT (ms) | `llama.cpp` TTFT (ms) | Loom dec (tok/s) | `llama.cpp` dec (tok/s) | Loom pp (tok/s) | `llama.cpp` pp (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `short` | 16.5 | 91.5 | 113.1 | 60.4 | 1458.2 | 262.2 |
| `essay` | 15.5 | 92.4 | 112.4 | 81.8 | 1995.1 | 335.6 |
| `code` | 18.3 | 87.5 | 111.5 | 85.2 | 2020.4 | 423.0 |
| `1k_pp` | 104.1 | 228.4 | 111.1 | 83.9 | 9834.8 | 4484.3 |
| `2k_dec` | 202.3 | 372.6 | 109.3 | 84.1 | 10066.0 | 5463.6 |
| `8k_pp` | 865.2 | 1251.1 | 105.1 | 80.5 | 9273.8 | 6413.4 |
| `8k_dec` | 760.4 | 1205.7 | 104.4 | 81.5 | 10570.5 | 6666.5 |

## Validation Notes

- **70/70** GPU kernel tests passed (`54/54` launched kernels covered; pure `q8_0` Gated DeltaNet hybrid).
- **5.5× lower short TTFT** (`16.5` vs `91.5 ms`), **+37.4%** essay decode, **+30.9%** code decode, **1.79× faster cold load**, and **9.3K–10.6K tok/s prefill**.
- Greedy parity: `short` **EXACT**, `1k_pp` **EXACT**, `8k_pp` **EXACT**, `code` 236c prefix, `8k_dec` 195c prefix, `2k_dec` 188c prefix.
- **Lemonade E2E:** cold chat (`Paris`, `3.88s`), SSE stream (`ttft=24.2 ms` / `111.7 tok/s`), thinking (`rlen=1156` -> `'3'`), `get_weather` (`0.41s`), multi-turn (`Teal`, `0.04s`).
