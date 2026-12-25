#!/usr/bin/env fish
# =============================================================================
# Teaching Script: deploy-all.fish
# Purpose: Deploy all 8 Core RX 9070 XT Loom models into Lemonade Server.
# Usage: Run with no flags: ./scripts/deploy-all.fish
# Each model script downloads pinned GGUF weights (compressed AI model files)
# and registers the model with the local Lemonade HTTP server.
# =============================================================================

# Wrap commands in a function so local variables stay private to this function.
function deploy_all_loom_models
    # Find the folder that holds this script so relative paths always work.
    set -l sdir (status dirname)

    # Loop through all 8 Core model deploy scripts one by one.
    for script in \
        deploy-gpt-oss-20b.fish \
        deploy-gemma4-12b-mtp.fish \
        deploy-ministral-3-14b.fish \
        deploy-hermes-4-14b.fish \
        deploy-qwen3.5-9b.fish \
        deploy-gemma4-e4b-mtp.fish \
        deploy-qwen3.5-4b.fish \
        deploy-mellum2.1-instruct.fish
        echo "==> Running $script"
        # Run the model script and stop immediately if any model fails.
        fish "$sdir/$script"
        or return 1
    end
end

# Execute the function above.
deploy_all_loom_models
