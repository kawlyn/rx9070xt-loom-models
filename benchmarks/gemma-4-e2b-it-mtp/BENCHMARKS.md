# Gemma 4 E2B-it (`Q4_K_M` + MTP, `d=3`) — RX 9070 XT Benchmarks

- **Presets:** `chat-16gb` (`ctx=32768, rows=4, pf=1024, d=3` @ 15 GB) · `chat-8gb` (`ctx=32768, rows=1, pf=512, d=3` @ 7.5 GB, for 8 GB RX 9060)
- **Load time:** `3.22s` (Loom) vs `3.42s` (`llama.cpp` ROCm `b12973` `draft-mtp`, `n_max=4`)

| Case | Loom TTFT (ms) | `llama-mtp` TTFT (ms) | Loom dec (tok/s) | `llama-mtp` dec (tok/s) | Loom pp (tok/s) | `llama-mtp` pp (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `short` | 11.0 | 191.1 | 129.3 | 34.0 | 1908.2 | 109.9 |
| `essay` | 11.4 | 450.9 | 247.0 | 103.1 | 2459.3 | 62.1 |
| `code` | 13.9 | 25.9 | 357.4 | 163.0 | 2442.5 | 1311.1 |
| `1k_pp` | 74.6 | 95.2 | 222.1 | 74.4 | 13691.2 | 10719.8 |
| `2k_dec` | 132.5 | 165.1 | 199.4 | 96.8 | 15338.3 | 12311.9 |
| `8k_pp` | 563.0 | 604.8 | 168.8 | 81.0 | 14245.8 | 13262.6 |
| `8k_dec` | 500.5 | 605.5 | 289.6 | 127.6 | 16052.1 | 13269.1 |

## Validation Notes

- **154/154** GPU kernel tests passed (`115/119` covered; PLE streaming + `SPEC_PROPOSE_SPANS=4` + `e2b_mvf32_*` + `as_*` + `mtp_*`).
- **17.4× lower short TTFT** (`11.0` vs `191.1 ms`), **2.40× essay decode** (`247.0` vs `103.1 tok/s`), **2.19× code decode** (**`357.4 tok/s`**!), **2.27× 8k decode** (**`289.6 tok/s`**), and **13.7K–16.1K tok/s prefill** vs `llama.cpp` `draft-mtp`.
- Greedy parity: `short` **EXACT**, `8k_pp` **EXACT**, `code` 286c prefix, `essay` 193c prefix.
- **Lemonade E2E:** cold chat (`Paris`, `4.46s`), SSE stream (`ttft=18.1 ms` / `157.2 tok/s`), thinking (`rlen=349` -> `'3'`), `get_weather` tool call (`0.08s`), multi-turn (`Teal`, `0.03s`).
