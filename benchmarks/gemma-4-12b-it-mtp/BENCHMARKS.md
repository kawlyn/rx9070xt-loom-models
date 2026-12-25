# Gemma 4 12B-it Q4_K_M + MTP — RX 9070 XT Benchmarks & Validation

## Environment & Versions

| Component | Version / Detail |
| :--- | :--- |
| **OS / Kernel** | CachyOS Linux (`7.3.10-1-cachyos`, `x86_64`) |
| **Target GPU** | AMD Radeon RX 9070 XT (`gfx1201`, Navi 48, 64 CUs, 15.92 GiB VRAM, `PCI 0000:03:00.0`, `linux_device:226:128`) |
| **Secondary iGPU** | AMD Radeon 780M Graphics (`gfx1103`, 2.0 GiB VRAM — excluded via `HAL_AMD_GPU_ASSIGNMENT` / `HIP_VISIBLE_DEVICES=0`) |
| **CPU / RAM** | AMD Ryzen 7 255 (8C/16T), 29.15 GB RAM |
| **Loom Runtime** | `hrx-loom 0.3.0` (`commit e2c41a720363911c04606ce0f4417e2d55630352`) |
| **Lemonade Server** | `lemonade-server 2026.51.5` (`loom:hrx v0.3.0` backend) |
| **llama.cpp Baseline** | `llama.cpp` ROCm `b12973` (`1.1.0-dev`, `commit 59b716523`) + TheRock `10.2.0` gfx1201 libs |
| **Model Weights** | `unsloth/gemma-4-12b-it-GGUF` @ `fc034cfff751157913579611efad8462ac1be606` |
| — Main | `gemma-4-12b-it-Q4_K_M.gguf` (7,121,861,440 B, SHA-256 `0a270ec9fe6b34f4a0d33992b6135117b484ebc4766ab76b51d4ae8c457e4c42`) |
| — MTP Drafter | `mtp-gemma-4-12b-it.gguf` (Q8_0 `gemma4-assistant`, 465,109,248 B, SHA-256 `145db9094bc0f85f1701e255a2ed216dcc9800fc8bc8631ad00905b456bd451b`) |
| — Tokenizer | `tokenizer.json` (15,142,596 B, SHA-256 `e92c51df732d012f3ba8a7dbd5f869dcefba01c555b140e21daec13bae102fe3`) |

---

## Key Memory Optimization: `SPEC_PROPOSE_SPANS=4`

Per-command workspace analysis of `program/llm.loom` at `tokens=1024` revealed:

| Command | Scratch Allocation | Notes |
| :--- | ---: | :--- |
| `llm_advance` | 0.838 GB | `%pacc` 536.9 MB |
| `llm_verify` | 0.843 GB | `%pacc` 536.9 MB |
| `llm_as_warm` | 0.000 GB | Reads no weights / no large buffers |
| `llm_as_propose` (default `SPEC_PROPOSE_SPANS=8192`) | **3.576 GB** | `%pacc` 2,147.5 MB + `%logits` 1,073.7 MB (`level_cap = 14`) |

Setting **`SPEC_PROPOSE_SPANS=4`** caps proposal cohorts in `prepare.loom` at 4 spans (`%level_cap = scalar.constant 3 : i32`), shrinking `llm_as_propose` scratch to `< 15 MB` and reclaiming **>3.5 GB** of VRAM for KV cache.

Without `SPEC_PROPOSE_SPANS=4`, `ctx=12288` failed with HTTP 503 (`retained state leaves insufficient completion capacity`) inside `--memory_bytes=15000000000`. With it, **`ctx=12288, prefill=1024, rows=4`** passed full-context admission immediately.

---

## Full-Context Admission Sweep (`SPEC_PROPOSE_SPANS=4`)

Every probe ran on a **fresh** `loom-serve` instance with `--device=amdgpu://?completion_spin_ns=4294967295 --state_slab_bytes=4mib --weight_slab_bytes=64mib`, sending the full-length prompt first (`max_tokens: 1`, thinking off), then a `"Paris"` sanity prompt, and (on passing configs) an over-limit prompt (`ctx + 1024` words) followed by `"Paris"` again.

| `context_capacity` | `prefill_capacity` | `rows` | `--memory_bytes` | Registration | Full Prompt Result | Sanity | Over-limit | Post-error Sanity |
| ---: | ---: | ---: | ---: | :--- | :--- | :--- | :--- | :--- |
| 20480 | 1024 | 1 | 15,000,000,000 | ready | HTTP 503 (insufficient capacity) | `"Paris"` (2.19s) | — | — |
| 16384 | 1024 | 1 | 15,000,000,000 | ready | HTTP 503 (insufficient capacity) | `"Paris"` (2.21s) | — | — |
| 15360 | 1024 | 1 | 15,000,000,000 | ready | HTTP 503 (insufficient capacity) | `"Paris"` (2.19s) | — | — |
| 14336 | 1024 | 1 | 15,000,000,000 | ready | HTTP 503 (insufficient capacity) | `"Paris"` (2.19s) | — | — |
| 13312 | 1024 | 1 | 15,000,000,000 | ready | HTTP 503 (insufficient capacity) | `"Paris"` (2.19s) | — | — |
| **12288** | **1024** | **1** | **15,000,000,000** | ready | **HTTP 200 (12,109t, 5.72s cold)** | **`"Paris"` (0.05s)** | **HTTP 400 (`INVALID_ARGUMENT`)** | **`"Paris"` (0.05s)** |
| **12288** | **1024** | **4** | **15,000,000,000** | ready | **HTTP 200 (12,109t, 5.74s cold)** | **`"Paris"` (0.05s)** | — | — |
| 12288 | 1024 | 1 | 14,000,000,000 | ready | HTTP 503 (insufficient capacity) | `"Paris"` | — | — |
| **14336** | **512** | **1** | **15,000,000,000** | ready | **HTTP 200 (14,157t, 6.52s cold)** | **`"Paris"`** | — | — |
| **13312** | **512** | **1** | **15,000,000,000** | ready | **HTTP 200 (13,133t, 6.14s cold)** | **`"Paris"`** | — | — |

**Shipped preset (`chat-16gb`):** `context_capacity: 12288, prefill_capacity: 1024, rows: 4, max_tokens: 4096, draft_depth: 3` (matches upstream `loom-fun/unsloth-gemma-4-12B-it-loom` `chat-16gb` context while adding native MTP and 4-row concurrency).

---

## MTP `draft_depth` & Prefill Tuning (Loom)

Measured via `bench_loom.py` (streaming SSE, `temperature: 0`, `enable_thinking: false`, active wait enabled):

| Config | Essay dec (tok/s) | Code dec (tok/s) | 1k pp (tok/s) | 2k dec (tok/s) | 2k pp (tok/s) | 8k dec (tok/s) | 8k pp (tok/s) | Short TTFT |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `depth=0` (`12K, p=1024, r=4`) | 66.8 | 66.8 | 3,721.5 | 62.3 | 3,828.1 | 61.2 | 3,519.0 | 29.5 ms |
| `depth=2` (`12K, p=1024, r=4`) | 119.7 | 155.0 | 3,717.4 | 106.9 | 3,816.5 | **69.9** | 3,531.9 | **29.4 ms** |
| **`depth=3` (`12K, p=1024, r=4`)** | **122.3** | **178.3** | **3,721.2** | **108.2** | **3,831.2** | **69.2** | **3,527.5** | **29.9 ms** |
| `depth=4` (`12K, p=1024, r=4`) | 124.6 | 192.5 | 3,754.1 | 99.5 | 3,829.1 | 61.4 | 3,531.7 | 29.9 ms |
| `depth=3` (`14K, p=512, r=1`) | 121.7 | 177.1 | 3,660.1 | 107.9 | 3,719.3 | 68.9 | 3,468.0 | 29.9 ms |

**Winner: `depth=3`** — 1.83× essay decode, 2.67× code decode, 1.74× 2k decode over no-MTP, and strictly faster than `depth=4` at 2k (`108.2` vs `99.5`) and 8k (`69.2` vs `61.4`).

---

## Head-to-Head vs `llama.cpp` ROCm `b12973`

Same weights (`gemma-4-12b-it-Q4_K_M.gguf` + `mtp-gemma-4-12b-it.gguf`), same RX 9070 XT (`ROCm0`), same prompts, `temperature: 0`, `enable_thinking: false`:

| Metric | **Loom MTP (`depth=3`)** | Loom (`depth=0`) | `llama.cpp` (`n_max=0`) | `llama.cpp` (`n_max=3`) | `llama.cpp` (`n_max=4`) | **Loom vs best `llama.cpp`** |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Cold load time (s) | **3.99 s** | — | 8.07 s | — | 6.97 s | **1.75× faster** |
| Short TTFT (essay) | **29.9 ms** | 29.5 ms | 167.9 ms | 144.9 ms | 139.7 ms | **4.67× lower** |
| Essay decode (tok/s) | **122.3** | 66.8 | 58.0 | 81.1 (50% acc) | 81.6 (42% acc) | **+49.9%** |
| Code decode (tok/s) | **178.3** | 66.8 | 60.0 | 122.5 (83% acc) | 134.9 (79% acc) | **+32.2%** |
| 1k prefill (tok/s / TTFT) | **3,721.2** (275.5 ms) | 3,721.5 | 1,508.5 (679.5 ms) | 1,515.9 (676.2 ms) | 1,518.8 (674.9 ms) | **2.45× faster** |
| 2k ctx decode (tok/s) | **108.2** | 62.3 | 56.7 | 75.1 (41% acc) | 81.4 (40% acc) | **+32.9%** |
| 2k prefill (tok/s / TTFT) | **3,831.2** (531.7 ms) | 3,828.1 | 1,595.3 (1,276.9 ms) | 1,590.6 (1,280.7 ms) | 1,602.6 (1,271.0 ms) | **2.39× faster** |
| 8k ctx decode (tok/s) | **69.2** | 61.2 | 55.2 | 61.5 (33% acc) | 62.1 (31% acc) | **+11.4%** |
| 8k prefill (tok/s / TTFT) | **3,527.5** (2,275.0 ms) | 3,519.0 | 1,941.2 (4,134.1 ms) | 1,945.7 (4,124.5 ms) | 1,950.9 (4,113.4 ms) | **1.81× faster** |

---

## Validation Gates

1. **Kernel unit tests (`run_kernel_tests.sh`, `gfx1201`):** **116 / 116 PASSED** in 21 s (including `as_argmax`, `as_visible`, `as_norm_11`, `as_norm_00`, `as_gather_d256`, `as_gather_d512`, `as_qrope_d256`, `as_qrope_d512`, all `mtp_*`, `flash_prefill*_d512`/`swa`, and `flash_prefill_d512_negcontrol` failing as expected).
2. **Speculative equivalence (Loom MTP vs Loom `depth=0`):** **100% byte-for-byte exact match** across `depth = 2, 3, 4`:
   - `essay`: 1,374 / 1,374 chars exact
   - `code`: 933 / 933 chars exact
   - `p2k`: 1,116 / 1,116 chars exact
3. **Reference comparison vs `llama.cpp` ROCm `b12973`:**
   - `code`: **933 / 933 chars byte-for-byte identical** to both `n_max=0` and `n_max=3`
   - `p2k`: **517-char exact prefix match** to `n_max=0` (diverging at a floating-point near-tie; closer than `llama.cpp` MTP itself at 246 chars)
   - `essay`: minor heading wording near-tie after `"### "` (`"The Architecture of Virtual Memory..."` vs `"Virtual Memory and Page Tables..."`)
4. **End-to-End Lemonade Server (`http://127.0.0.1:13305/v1/chat/completions`, `Gemma-4-12B-it-MTP-Loom`):**
   - Cold non-streaming chat (`enable_thinking: false`): `'Paris'` in **2.65 s**
   - Streaming SSE (`stream: true`, `enable_thinking: false`): **48.6 ms TTFT**, **118.8 tok/s** (79 tokens in 0.71 s)
   - Thinking enabled (`enable_thinking: true`): `reasoning_content` (294 chars) + `'There are 3.'` in **0.76 s** (`finish_reason: stop`)
   - Structured tool calling: `get_weather({"city":"Winnipeg","unit":"celsius"})` in **0.17 s**
   - Multi-turn follow-up: `'Teal'` in **0.05 s**

## v2 Serving, Integrity & Efficiency

| Metric | Loom (`v0.3.0`) | `llama.cpp` ROCm `b12973` | `llama.cpp` Vulkan `b12973` |
| :--- | :--- | :--- | :--- |
| **ITL (p50 / p95 / p99 ms)** | 20.75 / 24.42 / 26.12 | 0.04 / 39.49 / 46.18 | 0.05 / 36.07 / 37.59 |
| **Concurrency `N=1` agg / user** | 87.5 / 124.8 tok/s | 50.6 / 91.2 tok/s | 44.5 / 84.4 tok/s |
| **Concurrency `N=2` agg / user** | 99.3 / 57.0 tok/s (`eff=0.57`) | 88.1 / 67.8 tok/s (`eff=0.87`) | 56.9 / 42.4 tok/s (`eff=0.64`) |
| **Concurrency `N=4` agg / user** | 165.6 / 50.5 tok/s (`eff=0.47`) | 84.9 / 36.8 tok/s (`eff=0.42`) | 70.9 / 33.4 tok/s (`eff=0.4`) |
| **8K Prefix Cache (Cold → Warm TTFT)** | 2346.0 → **2070.2 ms** (`1.13×`, cached=`1024`) | 5373.3 → **544.9 ms** (`9.86×`) | 4781.8 → **740.7 ms** (`6.46×`) |
| **Mini-NIAH (Passkey 2×3)** | **6/6** (`lengths=[8192, 11264]`) | — | — |
| **Power (`tok/s/W` · `J/tok` · Avg W)** | **0.487** · 2.053 · 270.2W (peak 366.0W) | **0.446** · 2.243 · 213.4W | **0.671** · 1.491 · 147.6W |
| **Peak VRAM** | **14.86 GiB / 15.92 GiB** | 9.96 GiB / 15.92 GiB | 10.49 GiB / 15.92 GiB |
| **PPL / Greedy Parity** | `n/a` (greedy prefix match `79.3%`, exact `6/8`) | PPL `None` (`n/a`) | — |
| **Usability Smoke (18 prompts)** | **18/18** (JSON/Tool `8/8`, IFEval `10/10`, think leaks `0`) | — | — |
