# Ministral 3 14B Instruct 2512 (`Q4_K_M`) — RX 9070 XT (`gfx1201-16gb`) Report

- **Runtime:** `hrx-loom 0.3.0` (`e2c41a720363911c04606ce0f4417e2d55630352`)
- **Hardware:** AMD Radeon RX 9070 XT (`gfx1201`, 15.92 GiB VRAM)
- **Kernel tests:** **77/77 PASSED** (`47/47` launched kernels covered, including `qk_rope` and `qk_rope_attn_temp`)
- **Admission (`chat-16gb`):** `ctx=32768, rows=4, prefill=1024, max_tokens=4096` inside `--memory_bytes=15000000000` (PASS: `32,458`-token prompt -> `OK`, over-limit -> HTTP 400, sanity -> `Paris.`)
- **Greedy parity vs `llama.cpp` ROCm `b12973` (matched system prompt):**
  - `essay` (`pt=21`): **EXACT 608/608 chars**
  - `p17k` (`pt=17525`, past `16,384` `attn_temp_scale` floor-scale threshold): **EXACT 463/463 chars**

## Benchmarks vs `llama.cpp` ROCm `b12973`

| Metric | Loom (`chat-16gb`) | `llama.cpp` ROCm `b12973` | Ratio |
| :--- | ---: | ---: | ---: |
| **Load time** | 2.03 s | 4.67 s | 2.30× faster |
| **Short TTFT** | 25.7 ms | 46.5 ms | 1.81× lower |
| **Essay decode (tok/s)** | 66.1 | 55.5 | +19.1% |
| **Code decode (tok/s)** | 66.0 | 55.7 | +18.5% |
| **1k prefill (tok/s)** | 3,904.5 (260 ms TTFT) | 3,793.8* (408 ms TTFT) | 1.57× lower TTFT |
| **2k decode / prefill** | 61.4 / 3,905.3 | 53.7 / 2,778.4 | +14.3% / 1.41× |
| **8k prefill (tok/s)** | 3,465.4 | 2,516.1 | 1.38× |
| **8k decode / prefill** | 55.6 / 3,895.7 | 49.2 / 2,260.5 | +13.0% / 1.72× |

\* `llama.cpp` prepended the 533-token default Jinja system prompt (cached across `short`/`essay`/`code`), inflating short prompt throughput numbers relative to TTFT.
