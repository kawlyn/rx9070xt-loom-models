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

## v2 Serving, Integrity & Efficiency

| Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- |
| **ITL (p50 / p95 / p99 ms)** | 17.15 / 32.39 / 48.12 | 19.02 / 21.54 / 24.39 | 16.84 / 18.85 / 19.74 |
| **Concurrency `N=1` agg / user** | 44.0 / 57.9 tok/s | 39.3 / 52.4 tok/s | 42.6 / 58.9 tok/s |
| **Concurrency `N=2` agg / user** | 77.9 / 54.2 tok/s (`eff=0.89`) | 65.8 / 48.6 tok/s (`eff=0.84`) | 71.1 / 55.1 tok/s (`eff=0.83`) |
| **Concurrency `N=4` agg / user** | 142.5 / 46.7 tok/s (`eff=0.81`) | 97.5 / 33.7 tok/s (`eff=0.62`) | 129.2 / 47.1 tok/s (`eff=0.76`) |
| **8K Prefix Cache (Cold → Warm TTFT)** | 2588.9 → **2319.7 ms** (`1.12×`, cached=`1024`) | 5102.5 → **56.4 ms** (`90.47×`) | 4796.6 → **69.5 ms** (`69.02×`) |
| **Mini-NIAH (Passkey 2×3)** | **6/6** (`lengths=[8192, 26624]`) | — | — |
| **Power (`tok/s/W` · `J/tok` · Avg W)** | **0.198** · 5.039 · 294.0W (peak 363.0W) | **0.182** · 5.49 · 287.7W | **0.229** · 4.366 · 258.8W |
| **Peak VRAM** | **13.59 GiB / 15.92 GiB** | 14.49 GiB / 15.92 GiB | 15.0 GiB / 15.92 GiB |
| **PPL / Greedy Parity** | `n/a` (greedy prefix match `89.2%`, exact `5/8`) | PPL `None` (`n/a`) | — |
| **Usability Smoke (18 prompts)** | **17/18** (JSON/Tool `8/8`, IFEval `9/10`, think leaks `0`) | — | — |
