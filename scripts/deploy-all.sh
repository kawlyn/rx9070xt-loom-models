#!/usr/bin/env bash
# Deploy the RX 9070 XT Core 8 Loom roster (incl. both Slot 08 Mellum2.1 candidates) into Lemonade Server.
set -euo pipefail

sdir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
for script in \
    deploy-gpt-oss-20b.sh \
    deploy-gemma4-12b-mtp.sh \
    deploy-ministral-3-14b.sh \
    deploy-hermes-4-14b.sh \
    deploy-qwen3.5-9b.sh \
    deploy-gemma4-e4b-mtp.sh \
    deploy-qwen3.5-4b.sh \
    deploy-mellum2.1-instruct.sh \
    deploy-mellum2.1-thinking.sh; do
    echo "==> Running $script"
    bash "$sdir/$script"
done
