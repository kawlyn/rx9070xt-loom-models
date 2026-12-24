# RX 9070 XT (`gfx1201`, 16 GB) — Loom Conversion Guide

All models below are scoped to fit cleanly inside **16 GB VRAM** (targeting **~5–12.5 GB** in weights so Loom's fixed/elastic memory pool has room for KV cache and a drafter).

---

## 1. Install `loom-skills` (Fish)

Install all skills together so shared helper scripts work, then restart your coding agent (Claude Code, Codex, or Pi):

```fish
# Option A: via npx
npx skills add loom-fun/loom-skills --skill '*' -g

# Option B: via Python 3.12+
git clone https://github.com/loom-fun/loom-skills
python3 loom-skills/scripts/install_skills.py
```

---

## 2. Conversion Matrix (16 GB VRAM)

| Model | Target Quant | Est. Weights | Action Needed |
| :--- | :--- | :--- | :--- |
| **Gemma 4 12B-it + MTP** | `Q4_K_M` (or `Q6_K`) + MTP | ~7.5 GB (or ~9.8 GB) | **DONE** — ported with `Q8_0` `gemma4-assistant` MTP drafter + `SPEC_PROPOSE_SPANS=4` |
| **Qwen3-14B** | `Q4_K_M` | ~9.0 GB | **Retarget** from Strix Halo to `gfx1201-16gb` |
| **Qwen3-Coder-30B-A3B** | `IQ3_M` / Dynamic 3-bit | ~12.5–13.5 GB | **New 3-bit port** (official Q4 is ~18 GB) |
| **Qwen3.5-9B** | `Q6_K` | ~7.5 GB | **Re-quant port** (official `gfx1201-16gb` is Q4) |
| **gpt-oss-20b** | `Q4_K_M` / `MXFP4` | ~11.5–12.5 GB | **Tune & benchmark** existing `gfx1201-16gb` card |
| **Gemma 4 E4B-it + MTP** | `Q4_K_M`–`Q8_0` | ~4–6 GB | **Ready as-is** (`loom-fun/unsloth-gemma-4-E4B-it-loom`) |

---

## 3. Ready-to-Run `/loom` Conversion Prompts

### Priority 1: Gemma 4 12B-it + MTP (Dedicated Voice Assistant & Router) — **COMPLETED**
*Assumes STT is offloaded to the iGPU and Kokoro TTS to the CPU via Lemonade, leaving the full 16 GB VRAM dedicated to the LLM. Uses `gemma-4-E4B-it-loom` as the blueprint for Google's MTP assistant drafter and optimizes for low TTFT / snappy banter + handoff routing.*

```text
/loom Port unsloth/gemma-4-12b-it-GGUF (gemma-4-12b-it-Q4_K_M.gguf) with its MTP drafter (mtp-gemma-4-12b-it.gguf / MTP/gemma-4-12B-it-BF16-MTP.gguf) for my RX 9070 XT (gfx1201, 16 GB VRAM dedicated to the LLM). Use loom-fun/unsloth-gemma-4-E4B-it-loom as a reference for Gemma 4 MTP wiring. Optimize for single-stream voice-assistant latency (minimum TTFT, fast prefill, and maximum context inside 16 GB VRAM), validate correctness, and benchmark against llama.cpp. Spend up to 1 hour.
```

> **Key Porting Finding (`SPEC_PROPOSE_SPANS=4`):** By default, `prepare.loom` allows `SPEC_PROPOSE_SPANS` up to `8192` (`level_cap = 14`), causing `llm_as_propose` to reserve **3.58+ GB** of scratch workspace (`%pacc` 2.15 GB + `%logits` 1.07 GB). Building with `SPEC_PROPOSE_SPANS=4` caps proposal cohorts at 4 spans (`level_cap = 3`), reclaiming >3.5 GB of VRAM and unlocking **12,288 context @ `prefill=1024, rows=4`** (or **14,336 @ `prefill=512, rows=1`**) inside `--memory_bytes=15000000000`.

---

### Priority 2: Qwen3-14B (Dense Logic & Multi-File Refactors)
*Retargets the existing Strix Halo package down to RDNA 4 / 16 GB.*

```text
/loom Retarget loom-fun/ggml-org-Qwen3-14B-loom (Q4_K_M) for my RX 9070 XT (gfx1201, 16 GB VRAM). Optimize kernels for RDNA 4, configure a 32K context preset inside 16 GB VRAM, validate correctness, and benchmark against llama.cpp. Spend up to 45 minutes.
```

---

### Priority 3: Qwen3-Coder-30B-A3B (16 GB Stretch Coding MoE)
*Fits the 30B-A3B coding MoE inside 16 GB by porting a 3-bit quant instead of the ~18 GB Q4.*

```text
/loom Port unsloth/Qwen3-Coder-30B-A3B-Instruct-GGUF (IQ3_M or UD-Q3_K_XL that fits under 13.5 GB) for my RX 9070 XT (gfx1201, 16 GB VRAM). Use the existing loom-fun Qwen3-Coder-30B-A3B-loom card as a reference, target 16K-24K context within 16 GB VRAM, and benchmark against llama.cpp. Spend up to 1 hour.
```

---

### Priority 4: Qwen3.5-9B at Q6_K (High-Precision Coding + Vision)
*Upgrades the existing 16 GB Q4 card to `Q6_K` for sharper tool calling while keeping plenty of KV cache room.*

```text
/loom Port Qwen3.5-9B at Q6_K for my RX 9070 XT (gfx1201, 16 GB VRAM) using loom-fun/unsloth-Qwen3.5-9B-loom as a reference (keeping DFlash depth-3 and vision if supported). Tune for 16 GB VRAM with 64K context and benchmark against llama.cpp. Spend up to 45 minutes.
```

---

### Priority 5: `gpt-oss-20b` (Tune Existing 16 GB Card)
*Already has a `gfx1201-16gb` target, but hasn't been benchmarked/tuned specifically on a 16 GB 9070 XT.*

```text
/loom Pull loom-fun/unsloth-gpt-oss-20b-loom and run roofline analysis, 16 GB VRAM context tuning, and a full benchmark against llama.cpp on my RX 9070 XT (gfx1201, 16 GB VRAM). Spend up to 30 minutes.
```

---

## 4. Quick-Start (No Conversion Needed)

```fish
loom-serve --model=loom-fun/unsloth-gemma-4-E4B-it-loom \
    --device=amdgpu \
    --pool_backing=fixed \
    --listen=127.0.0.1:8080
```
