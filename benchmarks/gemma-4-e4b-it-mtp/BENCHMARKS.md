# Gemma 4 E4B-it (`Q4_K_M` + MTP `d=3` + Vision) — RX 9070 XT Benchmarks

- **Presets:** `chat-16gb` (`ctx=32768, rows=4, pf=1024, d=3` @ 15 GB) · `chat-8gb` (`ctx=8192, rows=1, pf=512, d=3` @ 7.5 GB, for 8 GB RX 9060)
- **Weights:** `gemma-4-E4B-it-Q4_K_M.gguf` (`4.98 GB`) + `mtp-gemma-4-E4B-it.gguf` (`98.7 MB`) + `mmproj-F16.gguf` (`0.99 GB`, total `6.07 GB`)
- **Load time (text bench):** `3.66s` (Loom) vs `4.04s` (`llama.cpp` ROCm `b12973` `draft-mtp`, `n_max=4`)

| Case | Loom TTFT (ms) | `llama-mtp` TTFT (ms) | Loom dec (tok/s) | `llama-mtp` dec (tok/s) | Loom pp (tok/s) | `llama-mtp` pp (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `short` | 16.9 | 177.7 | 97.1 | 28.7 | 1242.4 | 118.2 |
| `essay` | 17.6 | 595.7 | 198.7 | 93.7 | 1588.0 | 47.0 |
| `code` | 20.9 | 43.5 | 280.5 | 147.7 | 1629.5 | 781.0 |
| `1k_pp` | 120.6 | 184.9 | 178.5 | 93.1 | 8469.3 | 5522.8 |
| `2k_dec` | 222.8 | 337.4 | 172.4 | 83.4 | 9122.9 | 6024.9 |
| `8k_pp` | 943.6 | 1223.1 | 138.0 | 74.4 | 8500.2 | 6558.1 |
| `8k_dec` | 828.4 | 1155.7 | 183.6 | 93.1 | 9698.3 | 6951.8 |

## Validation Notes

- **Vision (`gemma4v`, causal image attention):** `mmproj-F16.gguf` (`990,372,672` B, SHA-256 `ddf46c21d7078e95338cfc22306b19b276a29a5ad089023449dd54d4b6170a51`, encoder `16×768 → 2560`).
  - `loom-serve` `chat-16gb` (15 GB): `'Paris'` + PNG red circle on blue bg → **`'I see a **red circle** on a **blue background**.'`** (`0.74s`, `106` prompt tokens).
  - `loom-serve` `chat-8gb` (7.5 GB): `'Paris'` + PNG red circle on blue bg → **`'I see a **red circle** on a **blue background**.'`** (`0.73s`, `106` prompt tokens).
- **Lemonade E2E (with Vision wired):** cold chat (`Paris`, `4.96s`), SSE stream (`ttft=27.9 ms` / `122.9 tok/s`), thinking toggle (`0.04s` → `'3'`), `get_weather` tool call (`0.13s`), multi-turn (`Teal`, `0.04s`), multimodal PNG (`0.83s` → `'I see a large red circle on a blue background.'`).
- **132/132** GPU kernel tests passed (`105/109` covered; PLE streaming + `SPEC_PROPOSE_SPANS=4` + `as_*` + `mtp_*`).
- **10.5× lower short TTFT** (`16.9` vs `177.7 ms`), **2.12× essay decode** (`198.7` vs `93.7 tok/s`), **1.90× code decode** (`280.5` vs `147.7 tok/s`), **2.07× 2k decode**, **1.97× 8k decode**, and **8.5K–9.7K tok/s prefill** vs `llama.cpp` `draft-mtp`.
- Greedy parity: `short` **EXACT**, `1k_pp` **EXACT**, `8k_pp` **EXACT**, `code` 670/877 exact prefix, `8k_dec` 415/1199 exact prefix.

## v2 Serving, Integrity & Efficiency

| Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- |
| **ITL (p50 / p95 / p99 ms)** | 11.83 / 16.06 / 16.17 | 5.58 / 32.37 / 33.7 | 4.46 / 20.88 / 21.77 |
| **Concurrency `N=1` agg / user** | 144.2 / 178.7 tok/s | 58.5 / 89.7 tok/s | 79.3 / 101.3 tok/s |
| **Concurrency `N=2` agg / user** | 200.1 / 113.1 tok/s (`eff=0.69`) | 136.1 / 81.1 tok/s (`eff=1.16`) | 85.5 / 49.6 tok/s (`eff=0.54`) |
| **Concurrency `N=4` agg / user** | 347.9 / 104.0 tok/s (`eff=0.6`) | 180.0 / 51.9 tok/s (`eff=0.77`) | 153.4 / 46.8 tok/s (`eff=0.48`) |
| **8K Prefix Cache (Cold → Warm TTFT)** | 939.8 → **830.3 ms** (`1.13×`, cached=`1024`) | 1534.6 → **87.9 ms** (`17.46×`) | 1695.2 → **79.7 ms** (`21.27×`) |
| **Mini-NIAH (Passkey 2×3)** | **6/6** (`lengths=[8192, 31744]`) | — | — |
| **Power (`tok/s/W` · `J/tok` · Avg W)** | **0.925** · 1.081 · 214.3W (peak 330.0W) | **0.613** · 1.63 · 168.6W | **1.311** · 0.763 · 101.2W |
| **Peak VRAM** | **7.62 GiB / 15.92 GiB** | 5.95 GiB / 15.92 GiB | 6.23 GiB / 15.92 GiB |
| **PPL / Greedy Parity** | `n/a` (greedy prefix match `93.8%`, exact `7/8`) | PPL `None` (`n/a`) | — |
| **Usability Smoke (18 prompts)** | **18/18** (JSON/Tool `8/8`, IFEval `10/10`, think leaks `0`) | — | — |
