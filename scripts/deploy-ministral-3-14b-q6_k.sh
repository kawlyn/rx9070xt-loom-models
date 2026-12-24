#!/usr/bin/env bash
# Deploy Ministral 3 14B Q6_K Loom bundle into Lemonade Server (zero-flag ergonomics).
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
bundle_src="$repo_root/models/ministral-3-14b-q6_k"
extra_dir="${LEMONADE_EXTRA_MODELS_DIR:-/var/tmp/lemonade-extra-models}"

hf_repo="unsloth/Ministral-3-14B-Instruct-2512-GGUF"
hf_rev="9b948841b705cc11285ff274b84ba6c885908b19"
snap="$extra_dir/models--local--ministral-3-14b-q6_k-loom/snapshots/local-v1"
refs="$extra_dir/models--local--ministral-3-14b-q6_k-loom/refs"

mkdir -p "$snap/parameter" "$refs"
cp -r "$bundle_src"/. "$snap/"

echo "Downloading pinned GGUF weights from $hf_repo @ $hf_rev..."
hf download "$hf_repo" Ministral-3-14B-Instruct-2512-Q6_K.gguf \
    --revision "$hf_rev" \
    --local-dir "$snap/parameter"

printf 'local-v1\n' > "$refs/main"
chmod -R a+rX "$extra_dir"

lemonade config set extra_models_dir="$extra_dir"

curl -sf -X POST http://127.0.0.1:13305/v1/models/register \
    -H 'Content-Type: application/json' \
    -d '{"model_name":"user.Ministral-3-14B-Q6_K-Loom","recipe":"loom","checkpoint":"local/ministral-3-14b-q6_k-loom","source":"huggingface","labels":["chat","tool-calling"]}'
echo ""

lemonade list --downloaded
