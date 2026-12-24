#!/usr/bin/env bash
# Deploy Ministral 3 14B Instruct 2512 Q4_K_M Loom bundle into Lemonade Server (zero-flag ergonomics).
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
bundle_src="$repo_root/models/ministral-3-14b-q4_k_m"
extra_dir="${LEMONADE_EXTRA_MODELS_DIR:-/var/tmp/lemonade-extra-models}"

hf_repo="mistralai/Ministral-3-14B-Instruct-2512-GGUF"
hf_rev="74fac473c43357d7fb2671713608183cc72496d0"
snap="$extra_dir/models--local--ministral-3-14b-q4_k_m-loom/snapshots/local-v1"
refs="$extra_dir/models--local--ministral-3-14b-q4_k_m-loom/refs"

mkdir -p "$snap/parameter" "$refs"
cp -r "$bundle_src"/. "$snap/"
rm -rf "$snap/kit-patches"

echo "Downloading pinned GGUF weights from $hf_repo @ $hf_rev..."
hf download "$hf_repo" Ministral-3-14B-Instruct-2512-Q4_K_M.gguf \
    --revision "$hf_rev" \
    --local-dir "$snap/parameter"

printf 'local-v1\n' > "$refs/main"
chmod -R a+rX "$extra_dir"

lemonade config set extra_models_dir="$extra_dir"

curl -sf -X POST http://127.0.0.1:13305/v1/models/register \
    -H 'Content-Type: application/json' \
    -d '{"model_name":"user.Ministral-3-14B-Q4_K_M-Loom","recipe":"loom","checkpoint":"local/ministral-3-14b-q4_k_m-loom","source":"huggingface","labels":["chat","tool-calling"]}'
echo ""

lemonade list --downloaded
