# Devstral Small 2 24B (`Q3_K_M`) — RX 9070 XT Report

- 74/74 kernel tests PASS (with `gen_llm.py` `%chbase` fix)
- `ctx=14336` PASS inside 15 GB (`14,026`t prompt -> OK, over-limit -> HTTP 400)
- Greedy parity vs `llama.cpp` ROCm `b12973`: `p9k` (`9,525`t, past `8,192` `attn_temp_scale`) **EXACT 279/279 chars**; `essay` 565-char exact prefix
- Load: `4.08s` vs `30.94s` (7.6× faster)
- Decode: `32.8` vs `41.7 tok/s`; 8k prefill: `967` vs `1,651 tok/s` (`q3_k` uses non-RDNA4 fallback kernels in v0.3.0 starter)
