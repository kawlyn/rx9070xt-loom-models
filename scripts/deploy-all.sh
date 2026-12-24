#!/usr/bin/env bash
# Deploy all four RX 9070 XT Loom bundles into Lemonade Server (zero-flag ergonomics).
set -euo pipefail

sdir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
for script in deploy-gemma4-12b-mtp.sh deploy-qwen3-14b.sh deploy-gpt-oss-20b.sh deploy-ministral-3-14b.sh; do
    echo "==> Running $script"
    bash "$sdir/$script"
done
