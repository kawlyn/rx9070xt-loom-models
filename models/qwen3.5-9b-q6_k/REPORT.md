# Qwen3.5 9B (`Q6_K`) — Validation Report

- Target: AMD Radeon RX 9070 XT (`gfx1201`, 16 GB VRAM)
- Preset: `chat-16gb` (`ctx=65536, rows=4, prefill=1024, max_tokens=4096` inside `--memory_bytes=15000000000`)
- Kernel tests: **73/73 PASSED** (`54/54` launched kernels covered; Gated DeltaNet hybrid + `q6_k` + `q8_0`)
- Benchmark vs `llama.cpp` ROCm `b12973`: load `2.54s` vs `5.02s`, essay `74.2` vs `66.6 tok/s`, code `73.7` vs `68.1 tok/s`, 1k pp `5,884.5` vs `1,897.3 tok/s`, 2k pp `5,966.7` vs `2,129.8 tok/s`, 8k pp `5,705.3-6,491.5` vs `2,535.6-2,616.0 tok/s`.
