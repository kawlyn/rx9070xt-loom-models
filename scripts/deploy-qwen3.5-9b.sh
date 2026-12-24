#!/usr/bin/env bash
# Deploy Qwen3.5-9B Q6_K Loom bundle into Lemonade Server (zero-flag ergonomics).
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
bundle_src="$repo_root/models/qwen3.5-9b-q6_k"
extra_dir="${LEMONADE_EXTRA_MODELS_DIR:-/var/tmp/lemonade-extra-models}"

hf_repo="unsloth/Qwen3.5-9B-GGUF"
hf_rev="3885219b6810b007914f3a7950a8d1b469d598a5"
snap="$extra_dir/models--local--qwen3.5-9b-q6_k-loom/snapshots/local-v1"
refs="$extra_dir/models--local--qwen3.5-9b-q6_k-loom/refs"

mkdir -p "$snap/parameter" "$refs"
cp -r "$bundle_src"/. "$snap/"

echo "Downloading pinned GGUF weights from $hf_repo @ $hf_rev..."
hf download "$hf_repo" Qwen3.5-9B-Q6_K.gguf \
    --revision "$hf_rev" \
    --local-dir "$snap/parameter"

printf 'local-v1\n' > "$refs/main"
chmod -R a+rX "$extra_dir"

lemonade config set extra_models_dir="$extra_dir"

curl -sf -X POST http://127.0.0.1:13305/v1/models/register \
    -H 'Content-Type: application/json' \
    -d '{"model_name":"user.Qwen3.5-9B-Q6_K-Loom","recipe":"loom","checkpoint":"local/qwen3.5-9b-q6_k-loom","source":"huggingface","labels":["chat","tool-calling","reasoning"]}'
echo ""

lemonade list --downloaded
