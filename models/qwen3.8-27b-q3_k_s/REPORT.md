# Qwen3.8-27B (`Q3_K_S`) — RX 9070 XT Report

- 91/91 kernel tests PASS (72/72 kernels covered, including Gated DeltaNet hybrid)
- `ctx=12288, rows=1, prefill=512` PASS inside 15 GB (`11,987`t prompt -> OK, over-limit -> HTTP 400)
- Greedy parity vs `llama.cpp` ROCm `b12973`: `short` exact (`5/5`), `code` **exact `1,027/1,027` chars**, `essay` 901c prefix, `2k` 688c prefix, `8k` 513c prefix
- Load: `2.60s` vs `7.43s` (2.86× faster); code TTFT `113.9 ms` vs `444.3 ms` (3.9× lower)
- Decode: `24.8` vs `35.4 tok/s`; 8k pp `691` vs `1,207 tok/s` (`q3_k` uses non-RDNA4 fallback kernels in v0.3.0 starter)
