# Ministral 3 14B Instruct 2512 (`Q6_K`) — Validation Report

- Target: AMD Radeon RX 9070 XT (`gfx1201`, 16 GB VRAM)
- Preset: `chat-16gb` (`ctx=16384, rows=4, prefill=1024, max_tokens=4096` inside `--memory_bytes=15000000000`)
- Kernel tests: **66/66 PASSED** (`39/39` launched kernels covered; pure `q6_k` + `qk_rope_attn_temp`)
- Benchmark vs `llama.cpp` ROCm `b12973`: load `2.52s` vs `5.65s`, essay `46.7` vs `43.7 tok/s`, code `46.9` vs `44.2 tok/s`, 1k pp `3,659.6` vs `2,443.5 tok/s`, 2k pp `3,659.0` vs `1,857.3 tok/s`, 8k pp `3,266.9-3,643.1` vs `1,531.5-1,656.2 tok/s`.
