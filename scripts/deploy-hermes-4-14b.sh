#!/usr/bin/env bash
# Deploy Hermes-4-14B Q4_K_M Loom bundle into Lemonade Server (zero-flag ergonomics).
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
bundle_src="$repo_root/models/hermes-4-14b-q4_k_m"
extra_dir="${LEMONADE_EXTRA_MODELS_DIR:-/var/tmp/lemonade-extra-models}"

hf_repo="bartowski/NousResearch_Hermes-4-14B-GGUF"
hf_rev="0693c8f45031215d6734406947e6b43d1b3ee0de"
snap="$extra_dir/models--local--hermes-4-14b-q4_k_m-loom/snapshots/local-v1"
refs="$extra_dir/models--local--hermes-4-14b-q4_k_m-loom/refs"

mkdir -p "$snap/parameter" "$refs"
cp -r "$bundle_src"/. "$snap/"

echo "Downloading pinned GGUF weights from $hf_repo @ $hf_rev..."
hf download "$hf_repo" NousResearch_Hermes-4-14B-Q4_K_M.gguf \
    --revision "$hf_rev" \
    --local-dir "$snap/parameter"

printf 'local-v1\n' > "$refs/main"
chmod -R a+rX "$extra_dir"

lemonade config set extra_models_dir="$extra_dir"

curl -sf -X POST http://127.0.0.1:13305/v1/models/register \
    -H 'Content-Type: application/json' \
    -d '{"model_name":"user.Hermes-4-14B-Q4_K_M-Loom","recipe":"loom","checkpoint":"local/hermes-4-14b-q4_k_m-loom","source":"huggingface","labels":["chat","tool-calling","reasoning"]}'
echo ""

lemonade list --downloaded
