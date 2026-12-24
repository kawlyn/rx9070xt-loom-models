# Gemma 4 12B-it Q4_K_M + MTP for AMD Loom (RX 9070 XT `gfx1201-16gb`)

Local Loom package for `unsloth/gemma-4-12b-it-GGUF` (`gemma-4-12b-it-Q4_K_M.gguf`) paired with its native `gemma4-assistant` MTP drafter (`mtp-gemma-4-12b-it.gguf`, Q8_0), built with `loom-skills` (`gemma4` kit) and `SPEC_PROPOSE_SPANS=4` for `hrx-loom 0.3.0`.

## Preset (`chat-16gb`)
- **Context**: `12288` tokens (`rows: 4`, `prefill_capacity: 1024`, `max_tokens: 4096`)
- **Speculative decoding**: MTP (`assist`), `draft_depth: 3`
- **Serve flags**: `--device=amdgpu://?completion_spin_ns=4294967295 --memory_bytes=15000000000 --state_slab_bytes=4mib --weight_slab_bytes=64mib`
