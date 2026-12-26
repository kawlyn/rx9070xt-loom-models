# Qwen3-Coder-REAP-25B-A3B (`IQ4_XS`, `E=103`) — RX 9070 XT Report

- 69/69 kernel tests PASS (with `gen_moe.py` non-multiple-of-8 router patch)
- `ctx=8192, rows=1, prefill=512` PASS inside 15 GB (`7,887`t prompt -> OK, over-limit -> HTTP 400)
- Benchmarks vs `llama.cpp` ROCm `b12973`: load `2.03s` vs `10.53s` (5.2×), essay `155.4` vs `86.3 tok/s` (+80.1%), code `153.6` vs `97.9 tok/s` (+56.9%), 1k pp `5,419.1` vs `4,957.7 tok/s`, 2k dec/pp `130.1 / 5,531.6` vs `93.4 / 4,706.8 tok/s` (+39.3% / +17.5%)
