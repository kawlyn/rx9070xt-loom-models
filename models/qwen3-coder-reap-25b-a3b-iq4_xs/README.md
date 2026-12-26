---
base_model: bartowski/cerebras_Qwen3-Coder-REAP-25B-A3B-GGUF
license: mit
library_name: hrx-loom
pipeline_tag: text-generation
tags:
- loom
- loom-serve
- gguf
- rx-9070-xt
- gfx1201
- rdna4
- lemonade
- moe
- reap
- coding
---

# Qwen3-Coder-REAP-25B-A3B (`IQ4_XS`) for AMD Loom (RX 9070 XT)

An **AMD Loom (`hrx-loom 0.3.0`)** source package (`.loom` programs + `model.json` card) built and verified for the **AMD Radeon RX 9070 XT (`gfx1201`, 16 GB VRAM)** using the unmodified GGUF checkpoint [`bartowski/cerebras_Qwen3-Coder-REAP-25B-A3B-GGUF`](https://huggingface.co/bartowski/cerebras_Qwen3-Coder-REAP-25B-A3B-GGUF) (`cerebras_Qwen3-Coder-REAP-25B-A3B-IQ4_XS.gguf`).

> **Weights are not duplicated in this repo.** Pinned upstream file origins, sizes, and SHA-256 digests are locked in `model.json` and `model.json.lock`; `lemonade pull` and `loom-fetch` download them automatically from `bartowski/cerebras_Qwen3-Coder-REAP-25B-A3B-GGUF` @ `c279f99e1b6bd4b4afd300c07d4cb0614c67452b`.
>
> The `.loom` package files are licensed under MIT; model weights remain under their upstream Qwen / Cerebras Apache-2.0 terms.

## Pinned Checkpoint

- **Repository:** `bartowski/cerebras_Qwen3-Coder-REAP-25B-A3B-GGUF` @ `c279f99e1b6bd4b4afd300c07d4cb0614c67452b`
- **Main weights:** `cerebras_Qwen3-Coder-REAP-25B-A3B-IQ4_XS.gguf` (`13,440,072,288` B, SHA-256 `835a551fb77ffcd3a0518e107b647a4514db0d8f45c32c29ae18ba10c439eec8`)
- **Packaged tokenizer:** `tokenizer.json` (`5,969,576` B, SHA-256 `a15cda23be411de16c671b7e1c50a9c0ba1516a69f348d159e4c6ee6f3c02a26`)

## RX 9070 XT (`gfx1201-16gb`) Preset

- **Preset (`chat-16gb`):** `context_capacity: 8192`, `rows: 1`, `prefill_capacity: 512`, `max_tokens: 4096`
- **Serve flags:** `--device=amdgpu://?completion_spin_ns=4294967295 --memory_bytes=15000000000 --state_slab_bytes=4mib --weight_slab_bytes=64mib`

## Benchmarks vs `llama.cpp` ROCm `b12973` (RX 9070 XT)

- **Load time:** `2.03s` (Loom) vs `10.53s` (`llama.cpp` ROCm `b12973`)

| Case | Loom TTFT (ms) | `llama.cpp` TTFT (ms) | Loom dec (tok/s) | `llama.cpp` dec (tok/s) | Loom pp (tok/s) | `llama.cpp` pp (tok/s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `short` | 62.8 | 73.3 | 155.4 | 48.2 | 318.7 | 273.0 |
| `essay` | 64.6 | 46.8 | 155.4 | 86.3 | 417.8 | 577.3 |
| `code` | 39.8 | 47.0 | 153.6 | 97.9 | 829.3 | 702.2 |
| `1k_pp` | 188.2 | 205.7 | 142.7 | 93.0 | 5419.1 | 4957.7 |
| `2k_dec` | 367.2 | 431.5 | 130.1 | 93.4 | 5531.6 | 4706.8 |

## Validation Summary

- **69/69** GPU kernel tests passed (44/44 kernels covered; patched `gen_moe.py` to support `E=103` non-multiple-of-8 REAP experts).
- Native fast `iq4_xs` MoE kernels: **+80.1%** essay decode (`155.4` vs `86.3`), **+56.9%** code decode (`153.6` vs `97.9`), **+39.3%** 2k decode (`130.1` vs `93.4`), **5.2× faster cold load** (`2.03s` vs `10.53s`) vs `llama.cpp` ROCm `b12973`.
- `short` exact (`5/5`), `2k_dec` 546-char exact prefix.
- **Full-context admission (`ctx=8192, rows=1, prefill=512`):** PASS inside `--memory_bytes=15000000000` (over-limit HTTP 400 + recovery sanity `'Paris'`)
- **Lemonade Server E2E:** cold chat (`Paris`), SSE stream (`111.4 ms` / `117.2 tok/s`), `get_weather` tool call (`0.33s`), multi-turn (`Teal`).

## Quick Start

### Lemonade Server

```bash
lemonade pull Kawlyn/qwen3-coder-reap-25b-a3b-iq4_xs-loom
```

### Standalone Loom (`loom-fetch` + `loom-serve`)

```bash
pip install "hrx-loom[hf]==0.3.0"
loom-fetch huggingface:Kawlyn/qwen3-coder-reap-25b-a3b-iq4_xs-loom:chat-16gb --output=qwen3-coder-reap-25b-loom
HAL_AMD_GPU_ASSIGNMENT=linux_device:226:128 \
loom-serve \
  --model=qwen3-coder-reap-25b-loom/model.json \
  --preset=chat-16gb \
  --device='amdgpu://?completion_spin_ns=4294967295' \
  --memory_bytes=15000000000 \
  --state_slab_bytes=4mib \
  --weight_slab_bytes=64mib \
  --listen=127.0.0.1:8080 \
  --workers=8
```

- On hybrid iGPU + dGPU systems, verify which `/dev/dri/renderD*` minor belongs to your RX 9070 XT before setting `HAL_AMD_GPU_ASSIGNMENT` (omit if the RX 9070 XT is the only AMD GPU).
- No thinking mode toggle needed.
