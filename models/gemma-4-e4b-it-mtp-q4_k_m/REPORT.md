# Gemma 4 E4B-it (`Q4_K_M` + MTP) — Validation Report

- Target: AMD Radeon RX 9070 XT (`gfx1201`, 16 GB VRAM) + 8 GB RX 9060 preset
- Presets: `chat-16gb` (`ctx=32768, rows=4, pf=1024, d=3` @ 15 GB), `chat-8gb` (`ctx=8192, rows=1, pf=512, d=3` @ 7.5 GB)
- Kernel tests: **132/132 PASSED** (`105/109` covered; PLE streaming + `SPEC_PROPOSE_SPANS=4` + `as_*` + `mtp_*`)
- Benchmark vs `llama.cpp` ROCm `b12973` (`draft-mtp`, `n_max=4`): load `3.66s` vs `4.04s`, TTFT `16.9ms` vs `177.7ms`, essay `198.7` vs `93.7 tok/s` (+112%), code `280.5` vs `147.7 tok/s` (+90%), 2k dec `172.4` vs `83.4`, 8k dec `183.6` vs `93.1`, 8k pp `8,500-9,698` vs `6,558-6,952`.
