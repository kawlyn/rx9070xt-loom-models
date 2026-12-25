# Mellum2.1-12B-A2.5B-Instruct (MTP-MXFP4_MOE) — Validation Report

- Target: RX 9070 XT (`gfx1201-16gb`, `ctx=65536, rows=4, pf=1024, d=3`)
- Kernel tests: **90/90 PASSED** (`57/59` covered; `mxfp4/mxfp4` 64-exp MoE + MTP + SWA)
- Load `2.67s` vs `4.12s`, essay `218.2` vs `124.8 tok/s` (+74.8%), code `258.0` vs `138.8 tok/s` (+85.9%), 1k/2k/8k pp `9,589/10,018/10,243-11,665 tok/s`.
