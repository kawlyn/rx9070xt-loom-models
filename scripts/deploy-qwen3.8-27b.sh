#!/usr/bin/env bash
# Deploy Qwen3.8-27B (`Q3_K_S`) Loom bundle into Lemonade Server (zero-flag ergonomics).
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
bundle_src="$repo_root/models/qwen3.8-27b-q3_k_s"
extra_dir="${LEMONADE_EXTRA_MODELS_DIR:-/var/tmp/lemonade-extra-models}"

hf_repo="bartowski/Qwen3.8-27B-GGUF"
hf_rev="87410e7b9a5c21e6ca70c0c9cc5237de909fe621"
snap="$extra_dir/models--local--qwen3.8-27b-q3_k_s-loom/snapshots/local-v1"
refs="$extra_dir/models--local--qwen3.8-27b-q3_k_s-loom/refs"

mkdir -p "$snap/parameter" "$refs"
cp -r "$bundle_src"/. "$snap/"

echo "Downloading pinned GGUF weights from $hf_repo @ $hf_rev..."
hf download "$hf_repo" Qwen3.8-27B-Q3_K_S.gguf \
    --revision "$hf_rev" \
    --local-dir "$snap/parameter"

printf 'local-v1\n' > "$refs/main"
chmod -R a+rX "$extra_dir"

lemonade config set extra_models_dir="$extra_dir"

curl -sf -X POST http://127.0.0.1:13305/v1/models/register \
    -H 'Content-Type: application/json' \
    -d '{"model_name":"user.Qwen3.8-27B-Q3_K_S-Loom","recipe":"loom","checkpoint":"local/qwen3.8-27b-q3_k_s-loom","source":"huggingface","labels":["chat","tool-calling","reasoning"]}'
echo ""

lemonade list --downloaded
