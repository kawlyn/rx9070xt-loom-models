#!/usr/bin/env fish
# =============================================================================
# Teaching Script: run-core8-v2.fish
# Purpose: Run the v2 benchmark suite end-to-end through Lemonade Server
#          (http://127.0.0.1:13305) across all 8 Core RX 9070 XT models and
#          all three backends (loom, llamacpp ROCm, llamacpp Vulkan).
# Terms:
#   - VRAM: GPU video memory where the AI model is loaded.
#   - Benchmark suite: Repeatable speed, memory, power, and accuracy tests.
# Optional env var: Set BENCH_V2_LOG_DIR to choose where log files are saved.
# Extra flags (for example --only qwen3.5-4b) are forwarded to Python.
# =============================================================================

# Wrap commands in a function so local variables stay private to this function.
function run_core8_v2
    # Locate the main repository folder (one level above scripts/).
    set -l repo_root (status dirname)/..
    # Default folder where raw benchmark JSON and text logs are written.
    set -l log_dir "/tmp/bench_v2_logs"
    if set -q BENCH_V2_LOG_DIR
        set log_dir "$BENCH_V2_LOG_DIR"
    end

    # Ask Lemonade to unload any running model so the first test gets full VRAM.
    # '; or true' ignores errors if no model is currently loaded.
    echo "Ensuring Lemonade VRAM is unloaded before benchmarking..."
    lemonade unload; or true

    # Launch the Python orchestrator that loads and queries all 3 backends via Lemonade.
    python3 "$repo_root/benchmarks/scripts/run_core8_v2.py" --log-dir "$log_dir" $argv
    or return 1
end

# Execute the function above.
run_core8_v2
