#!/usr/bin/env bash
# Deploy Gemma 4 12B-it Q4_K_M + MTP Loom bundle into Lemonade Server (zero-flag ergonomics).
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
bundle_src="$repo_root/models/gemma-4-12b-it-mtp-q4_k_m"
extra_dir="${LEMONADE_EXTRA_MODELS_DIR:-/var/tmp/lemonade-extra-models}"

hf_repo="unsloth/gemma-4-12b-it-GGUF"
hf_rev="fc034cfff751157913579611efad8462ac1be606"
snap="$extra_dir/models--local--gemma-4-12B-it-mtp-loom/snapshots/local-v1"
refs="$extra_dir/models--local--gemma-4-12B-it-mtp-loom/refs"

mkdir -p "$snap/parameter" "$refs"
cp -r "$bundle_src"/. "$snap/"

echo "Downloading pinned GGUF weights from $hf_repo @ $hf_rev..."
hf download "$hf_repo" gemma-4-12b-it-Q4_K_M.gguf mtp-gemma-4-12b-it.gguf \
    --revision "$hf_rev" \
    --local-dir "$snap/parameter"

printf 'local-v1\n' > "$refs/main"
chmod -R a+rX "$extra_dir"

lemonade config set extra_models_dir="$extra_dir"

curl -sf -X POST http://127.0.0.1:13305/v1/models/register \
    -H 'Content-Type: application/json' \
    -d '{"model_name":"user.Gemma-4-12B-it-MTP-Loom","recipe":"loom","checkpoint":"local/gemma-4-12B-it-mtp-loom","source":"huggingface","labels":["chat","tool-calling","reasoning","mtp"]}'
echo ""

lemonade load Gemma-4-12B-it-MTP-Loom
lemonade status
