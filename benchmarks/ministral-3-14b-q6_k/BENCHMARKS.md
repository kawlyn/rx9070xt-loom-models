# Ministral 3 14B Instruct 2512 (`Q6_K`) — RX 9070 XT Benchmarks

- **Context (`chat-16gb`):** `16384` (`rows=4, prefill=1024` inside `--memory_bytes=15000000000`)
- **Load time:** `2.52s` (Loom) vs `5.65s` (`llama.cpp` ROCm `b12973`)

| Case | Loom TTFT (ms) | `llama.cpp` TTFT (ms) | Loom dec (tok/s) | `llama.cpp` dec (tok/s) | Loom pp (tok/s) | `llama.cpp` pp (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `short` | 36.9 | 44.0 | 47.1 | 41.2 | 406.1 | 12465.0 |
| `essay` | 64.2 | 52.2 | 46.7 | 43.7 | 342.4 | 10624.5 |
| `code` | 63.6 | 42.9 | 46.9 | 44.2 | 456.0 | 13095.7 |
| `1k_pp` | 277.4 | 633.5 | 45.7 | 43.5 | 3659.6 | 2443.5 |
| `2k_dec` | 553.7 | 1377.8 | 44.3 | 43.0 | 3659.0 | 1857.3 |
| `8k_pp` | 2453.4 | 5161.2 | 41.1 | 39.4 | 3266.9 | 1656.2 |
| `8k_dec` | 2203.6 | 5589.9 | 41.0 | 40.0 | 3643.1 | 1531.5 |

## Validation Notes

- **66/66** GPU kernel tests passed (`39/39` launched kernels covered; pure `q6_k` + `qk_rope_attn_temp`).
- **2.24× faster cold load** (`2.52s` vs `5.65s`), **+6.9% / +6.1%** faster essay/code decode, and **1.5×–2.38× faster prefill** (`3,267–3,660 tok/s`) vs `llama.cpp` ROCm `b12973`.
- Note: `llama.cpp` prepended Ministral 3's 533-token default Jinja system prompt (cached across `short`/`essay`/`code`); `short` exact (`Paris.`), `essay` 246c exact prefix.
- **Lemonade E2E:** cold chat (`Paris.`, `6.54s`), SSE stream (`ttft=65.9 ms` / `45.1 tok/s`), `get_weather` tool call (`0.45s`), multi-turn (`Teal.`, `0.13s`).
