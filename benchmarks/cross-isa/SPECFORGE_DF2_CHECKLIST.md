# SpecForge `df2` (`d=3`) Training Checklist — Starting with `MiniCPM5-15B-A2.5B`

Target training host: **`Gibson`** (`x86_64`, RX 9070 XT `gfx1201`, 16 GB VRAM)  
Target artifact: **`Q8_0` GGUF (~250 MB)** deployable across all 7 machines (3 ISAs: `x86_64`, `aarch64`, `riscv64`).

---

## Phase 0 — Pre-Flight & Baseline Gate
- [ ] Confirm `llama.cpp >= b12847` on all target nodes (`llama-server --version`).
- [ ] Benchmark **`MiniCPM5-15B-A2.5B` (`Q8_0`)** on **`Gibson` iGPU (780M, 32 GB pool)** with `--min-p 0`:
  - [ ] No drafter (`drafter="none"`)
  - [ ] Official `DSpark` drafter (`--spec-type draft-dspark`) → record baseline `draft_acceptance_rate` and `gen_tps`.
- [ ] Benchmark **`IQ3_XXS`** (~6.1 GB) on `Gibson` & `Izanami` (`RX 9060 XT 8GB`) with `--spec-draft-n-max 2` to establish quantization-drift floor before training.

## Phase 1 — `Gibson` (`gfx1201`) SpecForge Environment
- [ ] Verify ROCm PyTorch sees `gfx1201` (`python3 -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"`).
- [ ] Install/verify `SpecForge` + `gguf` converter in an isolated `.venv`.
- [ ] Confirm disk headroom (>= 80 GB free for target safetensors + cached teacher hidden states).

## Phase 2 — Target Hook & Tokenizer Parity (`MiniCPM5-15B-A2.5B`)
- [ ] Pull `MiniCPM5-15B-A2.5B` base BF16/FP16 checkpoint + tokenizer.
- [ ] Verify `SpecForge` hidden-state tap hooks on the 160-expert sparse MoE architecture (2.5B active/token).
- [ ] Verify exact vocab size and special token IDs match the `llama.cpp` GGUF metadata (`gguf-dump`).

## Phase 3 — Teacher Hidden-State Generation & Corpus
- [ ] Assemble balanced calibration/training split (coding 40%, multi-turn chat 30%, reasoning/math 20%, JSON/tool-calling 10%).
- [ ] Pre-extract target hidden states (`last_hidden_state` + intermediate tap layers per `df2` spec) using CPU/RAM offload for inactive MoE weights if needed to stay within 16 GB VRAM.

## Phase 4 — Train `df2` (`d=3`) Draft Head
- [ ] Train `df2` (`d=3`) draft module on `Gibson` (`gfx1201`, BF16 mixed precision, gradient checkpointing).
- [ ] Track per-epoch top-1 / top-3 draft token accuracy and expected acceptance length ($\tau$).
- [ ] Stop when validation $\tau$ plateaus and top-1 agreement >= target threshold.

## Phase 5 — Export to `Q8_0` GGUF (~250 MB) & Greedy Parity Check
- [ ] Convert `df2` checkpoint to GGUF and quantize to **`Q8_0`** (~250 MB).
- [ ] Verify clean load on `llama-server b12973` with `--spec-type draft-dflash2 --spec-draft-model <df2-q8_0.gguf> --min-p 0`.
- [ ] Run deterministic greedy parity check (`temperature=0, seed=42`) against `drafter="none"` — output tokens must match 100%.

## Phase 6 — Un-Drifted Acceptance Control Gate (`Gibson` 780M, 32 GB)
- [ ] Run `bench_cross_isa.py --node gibson-780m --model minicpm5-15b-a2.5b --quant Q8_0` with custom `df2 (Q8_0)`.
- [ ] Compare `draft_acceptance_rate` directly against Phase 0 official `DSpark` on `Q8_0`:
  - **Pass:** `df2` matches or beats `DSpark` acceptance rate (or achieves higher net `gen_tps` with lower draft latency).
- [ ] Deploy `df2-q8_0.gguf` across all 7 machines (`Q4_K_M` on 16 GB+, `IQ3_XXS` with `--spec-draft-n-max 2` on 8 GB / CM5 / RV2).

## Next Targets After `MiniCPM5-15B-A2.5B`
1. **Clean GQA Dense:** `Qwen2.5-Coder 7B` (`Q4_K_M`), `Qwen3 8B` (`Q4_K_M`).
2. **Custom-Hook Hybrids:** `LFM2 8B-A1B` (conv/GQA MoE), `Qwen3.5 9B` (DeltaNet), `IBM Granite-4.0-H-Tiny` (Mamba2 + NoPE GQA + MoE — verify recurrent state rollback before acceptance testing).
