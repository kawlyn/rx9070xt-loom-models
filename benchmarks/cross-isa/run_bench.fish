# Native Fish wrapper for cross-ISA benchmarking on Fish hosts (Gibson, Izanami, Mora)
# Usage: source github/benchmarks/cross-isa/run_bench.fish
#        bench_cross_isa <model_key> <model_gguf> [draft_gguf] [backend]

function bench_cross_isa --description "Run standardized cross-ISA llama-server benchmark and append JSONL"
    set -l model_key $argv[1]
    set -l model_gguf $argv[2]
    set -l draft_gguf $argv[3]
    set -l backend $argv[4]

    if test -z "$model_key" -o -z "$model_gguf"
        echo "Usage: bench_cross_isa <model_key> <model_gguf> [draft_gguf] [backend]"
        return 1
    end

    set -l host (hostname | string lower)
    set -l node "gibson-9070xt"
    switch $host
        case "*izanami*"
            set node "izanami-9060xt"
        case "*mora*"
            set node "mora-z1e"
        case "*nostromo*"
            set node "nostromo-cm5"
    end

    set -l script_dir (dirname (status -f))
    set -l cmd python3 "$script_dir/bench_cross_isa.py" --node "$node" --model "$model_key" --model-path "$model_gguf"
    if test -n "$draft_gguf" -a "$draft_gguf" != "none"
        set cmd $cmd --draft-path "$draft_gguf"
    end
    if test -n "$backend"
        set cmd $cmd --backend "$backend"
    end

    echo "Running: $cmd"
    $cmd
end
