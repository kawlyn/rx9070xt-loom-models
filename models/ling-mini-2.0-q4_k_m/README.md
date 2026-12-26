---
license: mit
base_model: inclusionAI/Ling-mini-2.0
tags:
  - hrx-loom
  - lemonade-server
  - amd
  - rdna4
  - rdna3
  - gfx1201
  - gfx1103
  - moe
  - bailingmoe2
---

# Ling-mini-2.0 (`Q4_K_M`) — Dual-Target Loom Bundle (`@rdna4` + `@rdna3`)

Native **HRX Loom (`v0.3.0`)** bundle for Ant Group's **`inclusionAI/Ling-mini-2.0`** (`bailingmoe2`, 16B total · **1.4B active** MoE, `256` experts, `8`-group top-`4` Wave32 sigmoid+bias routing, `1` shared expert, `1` leading dense layer, partial RoPE `64/128`).

- **No GGUF weights are stored in this repo** — `model.json.lock` pins `inclusionAI/Ling-mini-2.0-GGUF` (`Ling-mini-2.0-Q4_K_M.gguf`, `9.23 GiB`, commit `eaf4868610e601298e6f00381b2f7e6946a0e432`) for automatic download by Lemonade Server / `loom-fetch`.
- Ships both **`@rdna4` (`gfx12-generic`)** and **`@rdna3` (`gfx11-generic`)** kernels (`chat-16gb` at `32K` ctx / `rows=4`, and `chat-8gb` at `8K` ctx / `rows=1` for 8 GB GPUs & RDNA3 APUs).

## Quick Start (Lemonade Server)

```bash
lemonade pull Kawlyn/ling-mini-2.0-q4_k_m-loom
```

## Benchmarks (Lemonade Server `2026.51.5`)

| Metric | RX 9070 XT · **Loom `v0.3.0`** | RX 9070 XT · ROCm `b12973` | RX 9070 XT · Vulkan0 | Radeon 780M iGPU · **Loom `@rdna3`** | Radeon 780M iGPU · Vulkan1 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Cold Load** | **1.77 s** | 6.93 s | 5.83 s | **2.80 s** | 6.78 s |
| **Essay Decode** | **291.8 tok/s** (`3.42 ms` ITL) | 175.8 tok/s | 251.1 tok/s | 41.8 tok/s | **44.1 tok/s** |
| **Code Decode** | **286.4 tok/s** (`3.44 ms` ITL) | 226.2 tok/s | 251.7 tok/s | 42.6 tok/s | **44.3 tok/s** |
| **1K Prefill** | **13,544 tok/s** | 10,130 tok/s | 3,047 tok/s | **1,008 tok/s** | 995 tok/s |
| **8K Prefill** | **16,417 tok/s** (`489 ms` TTFT) | 11,299 tok/s | 8,225 tok/s | — | — |
| **`N=4` Aggregate** | **543.0 tok/s** (`179.8`/user) | 435.0 tok/s | 329.7 tok/s | — | — |
| **Power Efficiency** | `1.169 tok/s/W` (`224.9W`) | `1.176 tok/s/W` (`175.1W`) | **`2.772 tok/s/W`** (`87.8W`) | — | — |
| **Peak VRAM** | **12.25 GiB** | 13.54 GiB | 13.14 GiB | *(slab)* | *(GTT+UMA)* |
| **Mini-NIAH (2×3)** | **6/6** (`8K` & `31K`) | — | — | — | — |
| **Usability (18)** | **16/18** (`10/10` IFEval, `0` leaks) | — | — | — | — |
| **Greedy Parity vs ROCm** | `67.7%` prefix (`4/8` exact) | — | — | — | — |
