#!/usr/bin/env bash
# Deploy all fourteen RX 9070 XT Loom bundles into Lemonade Server (zero-flag ergonomics).
set -euo pipefail

sdir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
for script in deploy-gemma4-12b-mtp.sh deploy-gemma4-e4b-mtp.sh deploy-gemma4-e2b-mtp.sh deploy-qwen3-14b.sh deploy-gpt-oss-20b.sh deploy-ministral-3-14b.sh deploy-ministral-3-14b-q6_k.sh deploy-devstral-small-2-24b.sh deploy-devstral-small-2-24b-iq4_xs.sh deploy-qwen3-coder-reap-25b.sh deploy-qwen3.8-27b.sh deploy-hermes-4-14b.sh deploy-qwen3.5-9b.sh deploy-qwen3.5-4b.sh; do
    echo "==> Running $script"
    bash "$sdir/$script"
done
