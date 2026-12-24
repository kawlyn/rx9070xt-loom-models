# Gemma 4 E2B-it (`Q4_K_M` + MTP) — Validation Report

- Target: AMD Radeon RX 9070 XT (`gfx1201`, 16 GB VRAM) + 8 GB RX 9060 preset
- Presets: `chat-16gb` (`ctx=32768, rows=4, pf=1024, d=3` @ 15 GB), `chat-8gb` (`ctx=32768, rows=1, pf=512, d=3` @ 7.5 GB)
- Kernel tests: **154/154 PASSED** (`115/119` covered; PLE streaming + `SPEC_PROPOSE_SPANS=4` + `e2b_mvf32_*` + `as_*` + `mtp_*`)
- Benchmark vs `llama.cpp` ROCm `b12973` (`draft-mtp`, `n_max=4`): load `3.22s` vs `3.42s`, TTFT `11.0ms` vs `191.1ms` (17.4x lower), essay `247.0` vs `103.1 tok/s` (2.40x), code `357.4` vs `163.0 tok/s` (2.19x), 2k dec `199.4` vs `96.8`, 8k dec `289.6` vs `127.6`, 8k pp `14,246-16,052` vs `13,263-13,269`.
