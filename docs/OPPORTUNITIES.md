# Engineering Opportunities & Known Gaps

Every item below was observed firsthand while benchmarking off-the-shelf AMD consumer hardware (**RX 9070 XT 16 GB**, **Radeon 780M iGPU**, and upcoming **Legion Go Z1 Extreme** & **8 GB RX 9060**) through **Lemonade Server `2026.51.5`**. Rather than hiding rough edges, we track them here as constructive, high-impact opportunities for **Lemonade**, **HRX Loom**, and **`llama.cpp` ROCm/Vulkan**.

---

## 1. Lemonade Server Opportunities

| Area | What We Observed | Opportunity / Impact |
| :--- | :--- | :--- |
| **`--loom-device` flag parity** | `lemonade load` supports `--llamacpp-device Vulkan1` to target the 780M iGPU, but Loom auto-injects the discrete GPU's `--device=amdgpu://...` and rejects a second `--device` in `--loom-args`. | Adding `--loom-device` unlocks seamless multi-GPU and iGPU Loom switching directly from the CLI & Web UI. |
| **Multi-arch TheRock wheels (`gfx1201` + `gfx1103`)** | On systems with an RDNA4 dGPU + RDNA3 iGPU, Lemonade caches only the `gfx1201` TheRock wheel. Targeting `ROCm1` (`gfx1103`) crashes `rocBLAS` (`TensileLibrary.dat: Illegal seek for GPU arch : gfx1103`). *(Silver lining: Lemonade's `BackendWatchdog` automatically detected the crash and failed over to Vulkan!)* | Pull per-device architecture wheels (or fall back cleanly to Vulkan with a clear UI notice) when targeting a secondary iGPU. |
| **Implicit Vulkan layer safety** | Running `llama-server` Vulkan directly from a gaming desktop shell with MangoHud enabled segfaults (`rc=-11`) unless `VK_LOADER_LAYERS_DISABLE=~implicit~` is set. Lemonade's `lemond.service` avoids this cleanly by running under `User=lemonade`. | Document or set `VK_LOADER_LAYERS_DISABLE=~implicit~` for user-session desktop launches so Vulkan stays crash-free on gaming Linux distros (CachyOS, Bazzite, SteamOS). |

---

## 2. HRX Loom (`v0.3.0`) Engine Opportunities

| Area | What We Observed | Opportunity / Impact |
| :--- | :--- | :--- |
| **Multi-chunk KV prefix caching** | Loom `v0.3.0` caches only the first prefill chunk (`512–1,024` tokens → `1.07×–1.14×` warm 8K speedup), whereas `llama.cpp` ROCm and Vulkan cache the full 8K prompt (`6.6×–89.7×` warm speedup). | Full multi-chunk prefix caching is the single biggest remaining win for Loom in multi-turn coding and agent workflows. |
| **KV cache quantization (`FP8` / `Q8_0` / `Q4_0`)** | Loom currently allocates `FP16` KV cache pages. On 8 GB cards (`RX 9060`) and 16 GB shared-RAM handhelds (`Legion Go Z1 Extreme`), KV size caps context length on 10–13 GB MoE models. | Quantized KV cache will unlock 32K–64K contexts on 8 GB GPUs and 16 GB handhelds while boosting long-context decode bandwidth. |
| **RDNA3 (`gfx1103`) wide `Q4_K` matvec (`AMDGPU/052`)** | 7 of 8 Core Loom bundles ran natively on the 780M iGPU via `@rdna3`, beating Vulkan across the board. Only `Hermes 4 14B` failed JIT compilation (`AMDGPU/052` on `g_mv_q4_k_k17408_*`). | Fixing LDS/register pressure on wide `k=17408` `Q4_K` projections gives 100% `@rdna3` coverage on 14B dense models. |
| **Native RDNA4 `Q3_K` matvec kernels** | `Q3_K_M` / `Q3_K_S` ports (`Devstral Small 2 24B`, `Qwen3.8-27B`) fall back to slower generic kernels on `gfx1201`, trailing `llama.cpp`. | Adding native RDNA4 `Q3_K` kernels would make 24B–27B dense models genuinely fast on 16 GB gaming GPUs. |
| **New architecture templates (`bailingmoe2`, `Mamba-2`, `LFM2`)** | Loom's starter kit already covers Gated DeltaNet (`Qwen3.5`/`Qwen4`) and standard MoE, but lacked 8-group top-4 routing (`bailingmoe2`) and `Mamba-2` (`granitehybrid`). Our custom Wave32 8-group router doubled `Ling-mini-2.0` greedy parity (`35.7%` → `67.7%`, `16/18` usability, `291.8 tok/s`!). | Upstreaming Wave32 group-limited routing and adding `Mamba-2` / short-conv (`LFM2`) support broadens Loom across the fastest emerging edge architectures. |
| **Gemma 4 12B+ Vision (`gemma4v`)** | `vision/add_vision.py` supports `E2B`/`E4B` (`hidden ∈ {1536, 2560}`) cleanly, but blocks 12B/26B/31B because they require bidirectional (non-causal) attention over image tokens on sliding-window layers. | Enabling bidirectional image-token masks unlocks native Loom vision on `Gemma 4 12B-it` and larger Gemma 4 models. |
| **HTTP `logprobs` support** | `loom-serve` performs device-side sampling and omits OpenAI `logprobs`, so automated perplexity (`PPL`) parity checks must fall back to greedy continuation matching. | Optional logits/logprobs readback enables automated ΔPPL / KL-divergence regression testing across Loom releases. |

---

## 3. Runtime & Model Ecosystem Observations

| Area | What We Observed | Opportunity / Impact |
| :--- | :--- | :--- |
| **ROCm `IQ4_XS` sparse MoE decode gap** | On `Qwen3-Coder-REAP-25B-A3B` (`IQ4_XS`), Vulkan RADV hit **`177.1 tok/s` (`1.111 tok/s/W`)** vs ROCm's **`98.4 tok/s` (`0.494 tok/s/W`)** — Vulkan was **`1.80×` faster** and **`2.25×` more efficient**! | Optimizing `llama.cpp`'s ROCm HIP `iq4_xs` `mul_mat_id` kernels on RDNA4 would recover massive MoE decode speed. |
| **Vulkan vs ROCm power efficiency** | Vulkan (Mesa RADV) beat ROCm and Loom on **`tok/s/W` across ALL 10 Core models** (peaking at **`2.804 tok/s/W` at `89W`** on `Ring-mini-2.0` and **`2.772 tok/s/W` at `88W`** on `Ling-mini-2.0`). | Huge opportunity to study why RADV keeps power draw 40–60% lower on sparse MoEs while sustaining 250+ tok/s. |
| **Model integrity & template traps caught by v2** | - `LFM2.5-8B-A1B` (`Q4_K_M`): **`0/6` Mini-NIAH** and **`7/18` usability** under `llama.cpp b12973` — its Jinja template ignores `enable_thinking: false` (always thinks).<br>- `IBM Granite-4.2-8B` (`Q4_K_M`, Mamba-2) & `MiniCPM5-15B-A2.5B`: both appeared to fail under `--thinking omit`, then jumped to **`6/6` NIAH + `17/18` usability** with `--thinking false`!<br>- `Ministral 3 14B`: **`12/18` usability** (`4/8` JSON/Tool) + 533-token default Jinja system prompt mismatch.<br>- `Ring-mini-2.0`: HF `tokenizer.json` leaves token `156895` named `<|reserved_token_0|>` instead of `<|role_end|>` and its official chat template ignores tools. | Always gate new models with automated NIAH + JSON/Tool + IFEval checks **and explicit `--thinking false`** rather than trusting `tok/s` or default templates alone. |
