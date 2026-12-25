#!/usr/bin/env bash
# =============================================================================
# Teaching Script: deploy-all.sh
# Purpose: Deploy all 8 Core RX 9070 XT Loom models into Lemonade Server.
# Usage: Run with no flags: ./scripts/deploy-all.sh
# Each model script downloads pinned GGUF weights (compressed AI model files)
# and registers the model with the local Lemonade HTTP server.
# =============================================================================

# Strict mode: stop on errors (-e), unset variables (-u), or failed pipes.
set -euo pipefail

# Find the folder that holds this script so it works from any current directory.
sdir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Loop through all 8 Core model deploy scripts one by one.
for script in \
    deploy-gpt-oss-20b.sh \
    deploy-gemma4-12b-mtp.sh \
    deploy-ministral-3-14b.sh \
    deploy-hermes-4-14b.sh \
    deploy-qwen3.5-9b.sh \
    deploy-gemma4-e4b-mtp.sh \
    deploy-qwen3.5-4b.sh \
    deploy-mellum2.1-instruct.sh; do
    echo "==> Running $script"
    # Run the model script; strict mode stops the loop if a script fails.
    bash "$sdir/$script"
done
