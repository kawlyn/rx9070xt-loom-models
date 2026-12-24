# Hermes 4 14B (`Q4_K_M`) — Validation Report

- Target: AMD Radeon RX 9070 XT (`gfx1201`, 16 GB VRAM)
- Preset: `chat-16gb` (`ctx=27648, rows=4, prefill=1024, max_tokens=4096` inside `--memory_bytes=15000000000`)
- Kernel tests: **72/72 PASSED** (`43/43` launched kernels covered)
- Benchmark vs `llama.cpp` ROCm `b12973`: load `2.55s` vs `64.1s` (25.1x), essay `61.7` vs `50.7 tok/s`, code `61.3` vs `54.4 tok/s`, 2k pp `3,593.7` vs `2,168.0 tok/s`, 8k pp `3,126.9-3,490.9` vs `1,925.5-2,139.7 tok/s`.
