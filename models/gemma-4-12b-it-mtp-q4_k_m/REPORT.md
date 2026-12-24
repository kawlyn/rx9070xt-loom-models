# Validation & Benchmark Report (RX 9070 XT `gfx1201`, 16 GB)

## Validation
- **Kernel unit tests**: 116/116 PASSED (including all `as_*` Gemma 4 MTP assistant kernels and `flash_prefill*_d512`/`swa`).
- **Speculative equivalence**: Byte-for-byte exact match across `draft_depth = 2, 3, 4` vs `draft_depth = 0` on essay (1374 chars), code (933 chars), and 2k prompt (1116 chars).
- **Reference comparison vs `llama.cpp` ROCm `b12973`**: Code generation 933/933 chars exact match; 2k prompt 517-char exact prefix match.
- **Full-context admission (`chat-16gb`, 15 GB budget)**: 12,109-token prompt completed (HTTP 200, 5.74s cold) with `rows=4`, followed by `"Paris"` sanity (0.05s), clean HTTP 400 over-limit rejection (`INVALID_ARGUMENT`), and post-error sanity (`"Paris"`).

## Performance (RX 9070 XT, `gfx1201`)

| Metric | Loom MTP (`depth=3`) | Loom (`depth=0`) | `llama.cpp` ROCm (`n_max=3`) | `llama.cpp` ROCm (`n_max=4`) |
|---|---:|---:|---:|---:|
| Short TTFT | **29.9 ms** | 29.5 ms | 144.9 ms | 139.7 ms |
| Essay decode (tok/s) | **122.3** | 66.8 | 81.1 | 81.6 |
| Code decode (tok/s) | **178.3** | 66.8 | 122.5 | 134.9 |
| 2k ctx decode (tok/s) | **108.2** | 62.3 | 75.1 | 81.4 |
| 8k ctx decode (tok/s) | **69.2** | 61.2 | 61.5 | 62.1 |
| 1k prefill (tok/s) | **3,721.2** | 3,721.5 | 1,515.9 | 1,518.8 |
| 2k prefill (tok/s) | **3,831.2** | 3,828.1 | 1,590.6 | 1,602.6 |
| 8k prefill (tok/s) | **3,527.5** | 3,519.0 | 1,945.7 | 1,950.9 |
