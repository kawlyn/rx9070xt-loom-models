#!/usr/bin/env fish
# Run the Unified v2 benchmark suite across the RX 9070 XT Core 8 roster (zero-flag ergonomics).

function run_core8_v2
    set -l repo_root (status dirname)/..
    set -l log_dir "/tmp/bench_v2_logs"
    if set -q BENCH_V2_LOG_DIR
        set log_dir "$BENCH_V2_LOG_DIR"
    end

    echo "Ensuring Lemonade VRAM is unloaded before benchmarking..."
    lemonade unload; or true

    python3 "$repo_root/benchmarks/scripts/run_core8_v2.py" --log-dir "$log_dir"
    or return 1
end

run_core8_v2
