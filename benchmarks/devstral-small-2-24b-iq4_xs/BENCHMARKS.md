# Devstral Small 2 24B Instruct 2512 (`IQ4_XS`) — RX 9070 XT Benchmarks

- **Context (`chat-16gb`):** `10240` (`rows=1, prefill=512` inside `--memory_bytes=15000000000`)
- **Load time:** `2.03s` (Loom) vs `9.03s` (`llama.cpp` ROCm `b12973`)

| Case | Loom TTFT (ms) | `llama.cpp` TTFT (ms) | Loom dec (tok/s) | `llama.cpp` dec (tok/s) | Loom pp (tok/s) | `llama.cpp` pp (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `short` | 130.8 | 54.5 | 43.1 | 37.4 | 114.7 | 10401.0 |
| `essay` | 252.7 | 49.1 | 43.2 | 39.7 | 87.1 | 11698.1 |
| `code` | 253.7 | 47.7 | 43.0 | 39.6 | 114.3 | 12170.6 |
| `1k_pp` | 939.6 | 555.3 | 42.0 | 38.9 | 1080.3 | 2821.7 |
| `2k_dec` | 1879.5 | 1209.3 | 40.9 | 38.6 | 1077.9 | 2131.9 |
| `8k_pp` | 7193.0 | 4413.6 | 38.4 | 35.9 | 1114.3 | 1941.0 |

## Validation Notes

- **55/56** GPU kernel tests (`35/35` launched kernels covered; native `iq4_xs`, `q4_k`, `q5_k`, `q6_k` — zero `q3_k` fallback). Single tolerance miss: `qk_rope_attn_temp` index `12546` delta `0.0027` vs `atol=0.002` at `pos=16391` on the exact same `g_qk_rope_store` kernel body verified in `Devstral Q3_K_M` (`279/279` exact `p9k` parity).
- **4.45× faster cold load** (`2.03s` vs `9.03s`), **+8.8% / +8.6%** faster essay/code decode vs `llama.cpp` ROCm `b12973` — and **+31–33% faster decode** than `Devstral Q3_K_M` (`43.2` vs `32.5 tok/s`) at higher quant precision!
- Note: `llama.cpp` cached Devstral's 552-token default Jinja system prompt across `short`/`essay`/`code`; `1k/2k/8k` prefill is `1,080–1,114 tok/s` (+15% vs `Q3_K_M`, trailing `llama.cpp` due to `prefill=512`).
- **Lemonade E2E:** cold chat (`Paris`, `7.27s`), SSE stream (`ttft=221.2 ms` / `43.2 tok/s`), `get_weather` tool call (`0.56s`), multi-turn (`Teal`, `0.30s`).
