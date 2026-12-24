---
base_model: unsloth/gpt-oss-20b-GGUF
license: mit
tags:
- loom
- loom-serve
- gguf
- strix-halo
- radeon-r9700
---

# gpt-oss-20b (Q4_K_M) for AMD Loom

A [Loom](https://github.com/ROCm/hrx-system) package (`.loom` programs and a `model.json` card) for the unmodified GGUF checkpoint [unsloth/gpt-oss-20b-GGUF](https://huggingface.co/unsloth/gpt-oss-20b-GGUF) (`gpt-oss-20b-Q4_K_M.gguf`), for the AMD Ryzen AI Max+ 395 "Strix Halo" and AMD Radeon AI PRO R9700 GPUs, generated with the [loom-skills](https://github.com/loom-fun/loom-skills) workflow. Learn more on the [Loom ecosystem website](https://loom-fun.github.io/loom-dev/).

## Quick start

With [Lemonade](https://lemonade-server.ai/docs/guide/install/):

```bash
lemonade pull loom-fun/unsloth-gpt-oss-20b-loom
```

To run with `loom-serve` directly, open your GPU and copy its commands:

<details>
<summary>AMD Ryzen AI Max+ 395 "Strix Halo" (gfx1151)</summary>

```bash
pipx install "hrx-loom[hf]==0.3.0"
loom-fetch huggingface:loom-fun/unsloth-gpt-oss-20b-loom:chat --output=gpt-oss-20b
loom-serve --model=gpt-oss-20b '--device=amdgpu://?completion_spin_ns=4294967295' --pool_backing=fixed
```

- `completion_spin_ns=4294967295` enables active waiting for GPU completions (uses CPU while GPU work is in flight); the card's performance measurements use this setting.
- `--pool_backing=fixed` commits the preset's memory pool up front instead of growing elastic backing.

</details>

<details>
<summary>AMD Radeon AI PRO R9700 (gfx1201, 32 GB)</summary>

```bash
pipx install "hrx-loom[hf]==0.3.0"
loom-fetch huggingface:loom-fun/unsloth-gpt-oss-20b-loom:chat --output=gpt-oss-20b
loom-serve --model=gpt-oss-20b '--device=amdgpu://?completion_spin_ns=4294967295' --pool_backing=fixed
```

- `completion_spin_ns=4294967295` enables active waiting for GPU completions (uses CPU while GPU work is in flight); the card's performance measurements use this setting.
- `--pool_backing=fixed` commits the preset's memory pool up front instead of growing elastic backing.

</details>

## Send a request

In another terminal (`reasoning_effort` is set to `low`):

```bash
curl http://127.0.0.1:8080/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model": "openai/gpt-oss-20b", "messages": [{"role": "user", "content": "Hello"}], "reasoning_effort": "low"}'
```

## Performance vs llama.cpp

### Strix Halo (gfx1151)

| metric | Loom | margin vs best llama.cpp | Loom % of roofline |
|---|---|---|---|
| decode tok/s, short prompt | 80.6 | +3 % | 87 % |
| decode tok/s, 2k context | 75.6 | +0 % | 83 % |
| decode tok/s, 32k context | 53.6 | -11 % | 77 % |
| prefill tok/s, 1k document | 2322.6 | +51 % | 24 % |
| prefill tok/s, 2k document | 2478.5 | +50 % | 26 % |
| prefill tok/s, 8k document | 2597.0 | +57 % | 30 % |
| prefill tok/s, 16k document | 2334.1 | +51 % | 30 % |
| prefill tok/s, 32k document | 1995.8 | +53 % | 31 % |
| 4 streams, aggregate decode tok/s | 173.4 | +19 % | 48 % |
| speculative decoding, drafted tokens accepted | n/a | n/a | n/a |

**Methodology**

- Compared: Loom against llama.cpp ROCm `llamacpp-rocm/b1374`, llama.cpp Vulkan `llamacpp-vulkan/b12211`; the same GGUF, the same DevLab runner type, different jobs, the same prompts; Loom served with the active wait. Values are the median of 3 sessions (4 streams: median of 2); Loom is timed by the client, llama.cpp by its server.
- llama.cpp measured on 2026-11-13 ([DevLab Dispatch run 43392400146](https://github.com/loom-fun/loom-skills/actions/runs/43392400146/job/131775276660)), Loom on 2026-12-01 ([DevLab Dispatch run 46557006880](https://github.com/loom-fun/loom-skills/actions/runs/46557006880)): same runner type, different jobs (llama.cpp was not re-measured for this package).
- Out of the box on both engines: Loom serves the preset shipped in this package; llama.cpp runs its build defaults plus only the server arguments listed below (offload, context and slots). No tuning sweep on either engine.
- Drafting, 1-stream rows (decode, decode_2k, decode_32k, prefill): no drafting on either engine (z-lab/gpt-oss-20b-DFlash exists but no llama.cpp-loadable GGUF upstream (Anbeeld repo has no .gguf files)). Each engine is loaded once for all these rows.
- 4 streams: both engines loaded with drafting off, 4 parallel requests, aggregate tokens per second.
- Rows: decode = short-context decode; decode_2k / decode_32k = decode after a ~2k / ~32k-token context; prefill_Nk = prompt processing of an N k-token prompt; streams4 = 4-stream aggregate decode. A margin within +-3 % (the measured same-runner noise) is a tie.
- llama.cpp ROCm server arguments: `1-stream rows: -ngl 99 -cram 0 -c 65536 -np 1; 4 streams: -ngl 99 -cram 0 -c 65536 -kvu -np 4`.
- llama.cpp Vulkan server arguments: `1-stream rows: -ngl 99 -cram 0 -c 36864 -np 1; 4 streams: -ngl 99 -cram 0 -c 147456 -np 4`.
- Measured on AMD DevLab Dispatch Strix Halo runners (`devlab-perf` jobs); runners differ between sessions.
- Margin vs best llama.cpp: (Loom / max(ROCm, Vulkan) - 1) × 100 %, using the available measured tokens/s for each row on this GPU. With only one valid backend, that backend is used.
- Raw throughput, roofline ceilings and measurement sources are in [info.json](info.json).
- Measured 2026-12-01; device not recorded; hrx-loom `0.3.0` (hrx-system commit unknown); source: [DevLab Dispatch run 46557006880](https://github.com/loom-fun/loom-skills/actions/runs/46557006880).
- llama.cpp Vulkan: measured 2026-11-13; source: [DevLab Dispatch run 43392400146](https://github.com/loom-fun/loom-skills/actions/runs/43392400146/job/131775276660). Archive sha256 `9759acd`.
- Roofline: the hardware ceiling for this GGUF on AMD Ryzen AI Max+ 395 "Strix Halo" (gfx1151) at 216 GB/s and 59 TFLOP/s, from loom-roofline `roofline.py` (loom-skills `a1745dc`); the 4-stream ceiling of this mixture-of-experts model assumes the four streams route to the same experts (the bound a run may not exceed).
- — not measured; n/a not applicable.

### Radeon AI PRO R9700 (gfx1201, 32 GB)

| metric | Loom | margin vs best llama.cpp | Loom % of roofline |
|---|---|---|---|
| decode tok/s, short prompt | 197.3 | +8 % | 75 % |
| decode tok/s, 2k context | 184.0 | +3 % | 72 % |
| decode tok/s, 32k context | 125.8 | -13 % | 64 % |
| prefill tok/s, 1k document | 6108.6 | +25 % | 18 % |
| prefill tok/s, 2k document | 6717.9 | +25 % | 20 % |
| prefill tok/s, 8k document | 6880.4 | +26 % | 22 % |
| prefill tok/s, 16k document | 6381.9 | +25 % | 23 % |
| prefill tok/s, 32k document | 5500.2 | +26 % | 24 % |
| 4 streams, aggregate decode tok/s | 351.0 | +1 % | 34 % |
| speculative decoding, drafted tokens accepted | n/a | n/a | n/a |

**Methodology**

- Compared: Loom against llama.cpp ROCm `llamacpp-rocm/b1375`, llama.cpp Vulkan `llamacpp-vulkan/b12211`; the same GGUF, the same DevLab runner type, different jobs, the same prompts; Loom served with the active wait. Values are the median of 6 sessions (4 streams: median of 4); Loom is timed by the client, llama.cpp by its server.
- llama.cpp measured on 2026-11-15 ([DevLab Dispatch run 43666323013](https://github.com/loom-fun/loom-skills/actions/runs/43666323013/job/132666426819)), Loom on 2026-12-01 ([DevLab Dispatch run 46557006880](https://github.com/loom-fun/loom-skills/actions/runs/46557006880)): same runner type, different jobs (llama.cpp was not re-measured for this package).
- Out of the box on both engines: Loom serves the preset shipped in this package; llama.cpp runs its build defaults plus only the server arguments listed below (offload, context and slots). No tuning sweep on either engine.
- Drafting, 1-stream rows (decode, decode_2k, decode_32k, prefill): no drafting on either engine (z-lab/gpt-oss-20b-DFlash exists but no llama.cpp-loadable GGUF upstream (Anbeeld repo has no .gguf files)). Each engine is loaded once for all these rows.
- 4 streams: both engines loaded with drafting off, 4 parallel requests, aggregate tokens per second.
- Rows: decode = short-context decode; decode_2k / decode_32k = decode after a ~2k / ~32k-token context; prefill_Nk = prompt processing of an N k-token prompt; streams4 = 4-stream aggregate decode. A margin within +-3 % (the measured same-runner noise) is a tie.
- llama.cpp ROCm server arguments: `-ngl 99 -cram 0 -c 65536 -np 1`.
- llama.cpp Vulkan server arguments: `-ngl 99 -cram 0 -c 36864 -np 1`.
- Measured on AMD DevLab Dispatch R9700 runners (`devlab-perf` jobs); runners differ between sessions.
- Margin vs best llama.cpp: (Loom / max(ROCm, Vulkan) - 1) × 100 %, using the available measured tokens/s for each row on this GPU. With only one valid backend, that backend is used.
- Raw throughput, roofline ceilings and measurement sources are in [info.json](info.json).
- Measured 2026-12-01; device not recorded; hrx-loom `0.3.0` (hrx-system commit unknown); source: [DevLab Dispatch run 46557006880](https://github.com/loom-fun/loom-skills/actions/runs/46557006880).
- llama.cpp Vulkan: measured 2026-11-15; source: [DevLab Dispatch run 43666323013](https://github.com/loom-fun/loom-skills/actions/runs/43666323013/job/132666426819). Archive sha256 `9759acd`.
- Roofline: the hardware ceiling for this GGUF on AMD Radeon AI PRO R9700S (gfx1201, 32 GB, 2.35 GHz) at 613 GB/s and 214 TFLOP/s, from loom-roofline `roofline.py` (loom-skills `203cf33`); the 4-stream ceiling of this mixture-of-experts model assumes the four streams route to the same experts (the bound a run may not exceed).
- — not measured; n/a not applicable.

### Radeon gfx1201, 16 GB (RX 9070 XT, RX 9070)

AMD Radeon gfx1201 16 GB class (RX 9070 XT, RX 9070) (gfx1201, 16 GB): not measured (no runner for this GPU yet).

## Features

| feature | status | detail |
|---|---|---|
| API | ✅ | OpenAI-style `/v1/chat/completions` |
| tool calling | ✅ | OpenAI-style `tools` and `tool_calls` |
| reasoning / thinking | ✅ | always on |
| reasoning effort | ✅ | `reasoning_effort`: high, low, medium (default medium) |
| speculative decoding | — | not applicable |
| image input | ? | not determined |
| audio input / output | ? | not determined |
| sampling | ✅ | `temperature`, `top_p`, `top_k`, `seed` |
| context size | ✅ | 131,072 tokens per request |
| concurrency | ✅ | 4 concurrent requests |
| max output tokens | ✅ | 4,096 (preset `max_tokens`) |

## Correctness

| gate | description | Strix Halo | Radeon AI PRO R9700 | Radeon gfx1201 16 GB |
|---|---|---|---|---|
| `kernel_tests` | Unit tests of the generated kernels against reference implementations | ✅ pass ¹ | ✅ pass ¹ | — not measured |
| `golden` | llama.cpp reference recorded on the same GGUF: greedy tokens and top-5 log-probs, short prompts and 1k-32k documents | ✅ pass ² | ✅ pass ² | — not measured |
| `compare` | Greedy output vs the llama.cpp reference, token by token; every divergence is a near-tie | ✅ pass ² | ✅ pass ² | — not measured |
| `vision` | Image input vs llama.cpp with the same projector: identical prompt tokens, replies equal up to near-ties | — not applicable | — not applicable | — not measured |
| `consistency` | Concurrent requests give the same output as the same requests run alone | ✅ pass ² | ✅ pass ² | — not measured |
| `spec` | Speculative decoding on gives exactly the output of speculative decoding off | — not applicable | — not applicable | — not measured |
| `agent` | Multi-turn tool-calling loop: exact prompt rendering, history reuse, valid tool calls, output vs llama.cpp | ✅ pass ² | ✅ pass ² | — not measured |
| `agent_think_off` | The tool-calling loop with thinking off | — not applicable | — not applicable | — not measured |
| `sampling` | temperature, top_k and seed behave as specified (and min_p and the presence / frequency / repeat penalties, in packages that have them); first-token distribution matches llama.cpp | ✅ pass ² | ✅ pass ² | — not measured |
| `logits` | Host logits readback (llm.logits on): at T=0 every returned row's argmax is the device's token, the top-k matches llama.cpp, greedy text is unchanged | ❌ fail ² | ✅ pass ² | — not measured |
| `decision` | Decision answers (choice, score, noul probabilities) vs llama.cpp on the same prompts | — not applicable | — not applicable | — not measured |

- ¹ [DevLab Dispatch run 46557006880](https://github.com/loom-fun/loom-skills/actions/runs/46557006880), 2026-12-01; device not recorded; hrx-loom `0.3.0` (hrx-system commit unknown).
- ² [DevLab Dispatch run 46557006880](https://github.com/loom-fun/loom-skills/actions/runs/46557006880), LEVEL=full, 2026-12-01; device not recorded; hrx-loom `0.3.0` (hrx-system commit unknown).
- Gates are the loom-benchmark correctness gates (`gates.sh`); a gate without a recorded run shows no evidence.

## Files

- `model.json` / `model.json.lock`: the card and the pinned source files (sha256 checked by `loom-fetch`).
- `program/*.loom`, `weights.loom`: the generated Loom programs.
- `tokenizer.json`: the tokenizer.
- `llm_config.json`: the configuration the programs were generated from.
- `info.json`: the measurements, gate evidence and versions this card shows; everything else comes from the files above.
- `REPORT.md`: how the values above were measured: setup, commands and the value of every run.

Versions: card schema `loom-card/3`; loom-skills `a6e5951`; hrx-loom `0.3.0` (hrx-system commit unknown); card generator `a6e5951`.

Source files, fetched by `loom-fetch` from their own repositories:

- checkpoint: [unsloth/gpt-oss-20b-GGUF](https://huggingface.co/unsloth/gpt-oss-20b-GGUF) @ `d449b42`, `gpt-oss-20b-Q4_K_M.gguf`
