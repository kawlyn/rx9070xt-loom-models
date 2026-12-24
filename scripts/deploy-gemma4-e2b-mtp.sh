#!/usr/bin/env bash
# Deploy Gemma 4 E2B-it MTP Q4_K_M Loom bundle into Lemonade Server (zero-flag ergonomics).
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
bundle_src="$repo_root/models/gemma-4-e2b-it-mtp-q4_k_m"
extra_dir="${LEMONADE_EXTRA_MODELS_DIR:-/var/tmp/lemonade-extra-models}"
hf_repo="unsloth/gemma-4-E2B-it-GGUF"
hf_rev="0314792d7f1f7e229411f620751375812bb9faf2"
snap="$extra_dir/models--local--gemma-4-e2b-it-mtp-q4_k_m-loom/snapshots/local-v1"
refs="$extra_dir/models--local--gemma-4-e2b-it-mtp-q4_k_m-loom/refs"

mkdir -p "$snap/parameter" "$refs"
cp -r "$bundle_src"/. "$snap/"
hf download "$hf_repo" gemma-4-E2B-it-Q4_K_M.gguf mtp-gemma-4-E2B-it.gguf --revision "$hf_rev" --local-dir "$snap/parameter"
printf 'local-v1\n' > "$refs/main"
chmod -R a+rX "$extra_dir"
lemonade config set extra_models_dir="$extra_dir"
curl -sf -X POST http://127.0.0.1:13305/v1/models/register \
    -H 'Content-Type: application/json' \
    -d '{"model_name":"user.Gemma-4-E2B-it-MTP-Loom","recipe":"loom","checkpoint":"local/gemma-4-e2b-it-mtp-q4_k_m-loom","source":"huggingface","labels":["chat","tool-calling","reasoning"]}'
echo ""
lemonade list --downloaded
