# Ministral 3 14B Instruct 2512 (`Q4_K_M`, Loom port)

Custom **AMD Loom (`hrx-loom v0.3.0`)** port of `mistralai/Ministral-3-14B-Instruct-2512` (`Q4_K_M`) tuned for the **AMD Radeon RX 9070 XT (`gfx1201`, 16 GB VRAM)**.

- **GGUF origin:** `mistralai/Ministral-3-14B-Instruct-2512-GGUF` @ `74fac473c43357d7fb2671713608183cc72496d0` (`Ministral-3-14B-Instruct-2512-Q4_K_M.gguf`, `8,239,593,024` B)
- **Tokenizer origin:** `mistralai/Ministral-3-14B-Instruct-2512` @ `d5c22c88d8d86ab6a1eb7a0a804720a111810dee` (`tokenizer.json`, `17,077,420` B)
- **Verified `chat-16gb` preset:** `ctx=32768, rows=4, prefill=1024, max_tokens=4096` inside `--memory_bytes=15000000000`
- **Architecture extensions:** `mistral3` (`norm` RoPE, YaRN factor `16.0` / `orig_ctx=16384`, `attention.temperature_scale=0.1`, custom `chat/mistral3.loom` controller for `[SYSTEM_PROMPT]` / `[AVAILABLE_TOOLS]` / `[INST]` / `[TOOL_CALLS]...` `[ARGS]...` / `[TOOL_RESULTS]`).
