#!/usr/bin/env fish
# Deploy all fourteen RX 9070 XT Loom bundles into Lemonade Server (zero-flag ergonomics).

function deploy_all_loom_models
    set -l sdir (status dirname)
    for script in deploy-gemma4-12b-mtp.fish deploy-gemma4-e4b-mtp.fish deploy-gemma4-e2b-mtp.fish deploy-qwen3-14b.fish deploy-gpt-oss-20b.fish deploy-ministral-3-14b.fish deploy-ministral-3-14b-q6_k.fish deploy-devstral-small-2-24b.fish deploy-devstral-small-2-24b-iq4_xs.fish deploy-qwen3-coder-reap-25b.fish deploy-qwen3.8-27b.fish deploy-hermes-4-14b.fish deploy-qwen3.5-9b.fish deploy-qwen3.5-4b.fish
        echo "==> Running $script"
        fish "$sdir/$script"
        or return 1
    end
end

deploy_all_loom_models
