#!/usr/bin/env fish
# Deploy all four RX 9070 XT Loom bundles into Lemonade Server (zero-flag ergonomics).

function deploy_all_loom_models
    set -l sdir (status dirname)
    for script in deploy-gemma4-12b-mtp.fish deploy-qwen3-14b.fish deploy-gpt-oss-20b.fish deploy-ministral-3-14b.fish
        echo "==> Running $script"
        fish "$sdir/$script"
        or return 1
    end
end

deploy_all_loom_models
