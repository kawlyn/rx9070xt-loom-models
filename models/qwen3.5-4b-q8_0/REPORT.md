# Qwen3.5 4B (`Q8_0`) — Validation Report

- Target: AMD Radeon RX 9070 XT (`gfx1201`, 16 GB VRAM) + 8 GB RX 9060 preset
- Presets: `chat-16gb` (`ctx=65536, rows=4, pf=1024` @ 15 GB), `chat-8gb` (`ctx=32768, rows=1, pf=512` @ 7.5 GB)
- Kernel tests: **70/70 PASSED** (`54/54` launched kernels covered; pure `q8_0` Gated DeltaNet hybrid)
- Benchmark vs `llama.cpp` ROCm `b12973`: load `2.02s` vs `3.61s`, TTFT `16.5ms` vs `91.5ms`, essay `112.4` vs `81.8 tok/s`, code `111.5` vs `85.2 tok/s`, 1k pp `9,834.8` vs `4,484.3`, 2k pp `10,066.0` vs `5,463.6`, 8k pp `9,273.8-10,570.5` vs `6,413.4-6,666.5`.
