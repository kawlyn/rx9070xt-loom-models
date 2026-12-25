# Qwen3.5 9B (`Q6_K`) — RX 9070 XT Benchmarks

- **Context (`chat-16gb`):** `65536` (`rows=4, prefill=1024` inside `--memory_bytes=15000000000`)
- **Load time:** `2.54s` (Loom) vs `5.02s` (`llama.cpp` ROCm `b12973`)

| Case | Loom TTFT (ms) | `llama.cpp` TTFT (ms) | Loom dec (tok/s) | `llama.cpp` dec (tok/s) | Loom pp (tok/s) | `llama.cpp` pp (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `short` | 33.8 | 185.4 | 73.6 | 52.4 | 710.8 | 129.4 |
| `essay` | 34.3 | 148.7 | 74.2 | 66.6 | 904.4 | 208.4 |
| `code` | 24.4 | 130.8 | 73.7 | 68.1 | 1513.6 | 282.9 |
| `1k_pp` | 174.0 | 539.7 | 73.2 | 67.3 | 5884.5 | 1897.3 |
| `2k_dec` | 341.2 | 956.0 | 72.7 | 67.2 | 5966.7 | 2129.8 |
| `8k_pp` | 1406.4 | 3067.3 | 70.6 | 65.4 | 5705.3 | 2616.0 |
| `8k_dec` | 1238.2 | 3170.0 | 70.5 | 65.6 | 6491.5 | 2535.6 |

## Validation Notes

- **73/73** GPU kernel tests passed (`54/54` launched kernels covered; Gated DeltaNet hybrid + native `q6_k` + `q8_0` kernels).
- Full **64K context (`65536`)** with **`rows=4`** inside `--memory_bytes=15000000000` (`2.0 GiB` KV pool + `50.2 MiB/row` recurrent state).
- **2.0× faster cold load** (`2.54s` vs `5.02s`), **5.4×–5.5× lower short/code TTFT**, **+7.5%–11.4%** faster decode, and **2.2×–3.1× faster prefill** (`5,705–6,492 tok/s`!) vs `llama.cpp` ROCm `b12973`.
- Greedy parity: `short` **EXACT**, `1k_pp` **EXACT**, `8k_pp` **EXACT**, `essay` 226c exact prefix, `2k_dec` 313c exact prefix, `code` 85c exact prefix, `8k_dec` 50c exact prefix.
- **Lemonade E2E:** cold chat (`Paris`, `5.44s`), SSE stream (`ttft=59.1 ms` / `66.2 tok/s`), thinking toggle (`reasoning_len=1039` -> `'3'`), `get_weather` tool call (`0.62s`), multi-turn (`Teal`, `0.05s`).

## v2 Serving, Integrity & Efficiency

| Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- |
| **ITL (p50 / p95 / p99 ms)** | 13.78 / 40.54 / 52.97 | 14.89 / 16.73 / 17.55 | 14.09 / 15.1 / 15.34 |
| **Concurrency `N=1` agg / user** | 62.9 / 72.1 tok/s | 46.6 / 67.1 tok/s | 49.8 / 70.6 tok/s |
| **Concurrency `N=2` agg / user** | 119.8 / 65.5 tok/s (`eff=0.95`) | 76.1 / 49.9 tok/s (`eff=0.82`) | 93.6 / 63.6 tok/s (`eff=0.94`) |
| **Concurrency `N=4` agg / user** | 205.5 / 59.2 tok/s (`eff=0.82`) | 129.9 / 42.1 tok/s (`eff=0.7`) | 126.1 / 49.0 tok/s (`eff=0.63`) |
| **8K Prefix Cache (Cold → Warm TTFT)** | 1425.0 → **1259.0 ms** (`1.13×`, cached=`1024`) | 3819.2 → **376.1 ms** (`10.15×`) | 3472.8 → **323.4 ms** (`10.74×`) |
| **Mini-NIAH (Passkey 2×3)** | **6/6** (`lengths=[8192, 64512]`) | — | — |
| **Power (`tok/s/W` · `J/tok` · Avg W)** | **0.242** · 4.134 · 297.0W (peak 336.0W) | **0.256** · 3.905 · 260.1W | **0.279** · 3.582 · 252.7W |
| **Peak VRAM** | **10.3 GiB / 15.92 GiB** | 10.64 GiB / 15.92 GiB | 10.94 GiB / 15.92 GiB |
| **PPL / Greedy Parity** | `n/a` (greedy prefix match `100.0%`, exact `8/8`) | PPL `None` (`n/a`) | — |
| **Usability Smoke (18 prompts)** | **18/18** (JSON/Tool `8/8`, IFEval `10/10`, think leaks `0`) | — | — |
