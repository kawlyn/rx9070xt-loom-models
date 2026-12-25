# Mellum2.1-12B-A2.5B-Thinking (MTP-MXFP4_MOE) — Validation Report

- Target: RX 9070 XT (`gfx1201-16gb`, `ctx=65536, rows=4, pf=1024, d=3`)
- Kernel tests: **90/90 PASSED** (`57/59` covered; `mxfp4/mxfp4` 64-exp MoE + MTP + SWA)
- Load `2.47s` vs `3.70s`, essay `185.3` vs `125.8 tok/s` (+47.3%), code `207.1` vs `139.2 tok/s` (+48.8%), 1k/2k/8k pp `8,976/10,020/10,194-11,571 tok/s`.
