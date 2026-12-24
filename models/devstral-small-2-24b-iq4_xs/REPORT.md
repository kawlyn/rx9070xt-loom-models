# Devstral Small 2 24B Instruct 2512 (`IQ4_XS`) — Validation Report

- Target: AMD Radeon RX 9070 XT (`gfx1201`, 16 GB VRAM)
- Preset: `chat-16gb` (`ctx=10240, rows=1, prefill=512, max_tokens=4096` inside `--memory_bytes=15000000000`)
- Kernel tests: **55/56** (`35/35` launched kernels covered; `qk_rope_attn_temp` index 12546 delta 0.0027 vs atol 0.002 on identical `g_qk_rope_store` kernel body as `Q3_K_M`, which passed)
- Benchmark vs `llama.cpp` ROCm `b12973`: load `2.03s` vs `9.03s` (4.45x faster), essay `43.2` vs `39.7 tok/s`, code `43.0` vs `39.6 tok/s`, 2k dec `40.9` vs `38.6 tok/s`, 8k dec `38.4` vs `35.9 tok/s`, 1k/2k/8k pp `1,080/1,078/1,114 tok/s`.
