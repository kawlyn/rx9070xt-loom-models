#!/usr/bin/env fish
# Deploy the RX 9070 XT Core 8 Loom roster (incl. both Slot 08 Mellum2.1 candidates) into Lemonade Server.

function deploy_all_loom_models
    set -l sdir (status dirname)
    for script in \
        deploy-gpt-oss-20b.fish \
        deploy-gemma4-12b-mtp.fish \
        deploy-ministral-3-14b.fish \
        deploy-hermes-4-14b.fish \
        deploy-qwen3.5-9b.fish \
        deploy-gemma4-e4b-mtp.fish \
        deploy-qwen3.5-4b.fish \
        deploy-mellum2.1-instruct.fish \
        deploy-mellum2.1-thinking.fish
        echo "==> Running $script"
        fish "$sdir/$script"
        or return 1
    end
end

deploy_all_loom_models
