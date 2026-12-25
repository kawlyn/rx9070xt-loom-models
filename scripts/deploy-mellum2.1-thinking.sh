#!/usr/bin/env bash
# Deploy Mellum2.1-12B-A2.5B-Thinking MTP MXFP4_MOE Loom bundle into Lemonade Server (zero-flag ergonomics).
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
bundle_src="$repo_root/models/mellum2.1-12b-a2.5b-thinking-mxfp4-mtp"
extra_dir="${LEMONADE_EXTRA_MODELS_DIR:-/var/tmp/lemonade-extra-models}"

hf_repo="JetBrains/Mellum2.1-12B-A2.5B-Thinking-GGUF"
hf_rev="42f68c5f53975b7b88bd6dca61161ae88dc3c149"
gguf_file="Mellum2.1-12B-A2.5B-Thinking-MTP-MXFP4_MOE.gguf"
snap="$extra_dir/models--local--mellum2.1-12b-a2.5b-thinking-mxfp4-mtp-loom/snapshots/local-v1"
refs="$extra_dir/models--local--mellum2.1-12b-a2.5b-thinking-mxfp4-mtp-loom/refs"

mkdir -p "$snap/parameter" "$refs"
cp -r "$bundle_src"/. "$snap/"

echo "Downloading pinned GGUF weights from $hf_repo @ $hf_rev..."
hf download "$hf_repo" "mtp/$gguf_file" \
    --revision "$hf_rev" \
    --local-dir "$snap/parameter"

if [[ -f "$snap/parameter/mtp/$gguf_file" ]]; then
    mv "$snap/parameter/mtp/$gguf_file" "$snap/parameter/$gguf_file"
    rmdir "$snap/parameter/mtp" 2>/dev/null || true
fi

printf 'local-v1\n' > "$refs/main"
chmod -R a+rX "$extra_dir"

lemonade config set extra_models_dir="$extra_dir"

curl -sf -X POST http://127.0.0.1:13305/v1/models/register \
    -H 'Content-Type: application/json' \
    -d '{"model_name":"user.Mellum2.1-12B-A2.5B-Thinking-MTP-Loom","recipe":"loom","checkpoint":"local/mellum2.1-12b-a2.5b-thinking-mxfp4-mtp-loom","source":"huggingface","labels":["chat","coding","tool-calling","reasoning"]}'
echo ""

lemonade list --downloaded
