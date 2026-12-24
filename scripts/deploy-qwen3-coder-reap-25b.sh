#!/usr/bin/env bash
# Deploy Qwen3-Coder-REAP-25B-A3B (`IQ4_XS`) Loom bundle into Lemonade Server (zero-flag ergonomics).
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
bundle_src="$repo_root/models/qwen3-coder-reap-25b-a3b-iq4_xs"
extra_dir="${LEMONADE_EXTRA_MODELS_DIR:-/var/tmp/lemonade-extra-models}"

hf_repo="bartowski/cerebras_Qwen3-Coder-REAP-25B-A3B-GGUF"
hf_rev="c279f99e1b6bd4b4afd300c07d4cb0614c67452b"
snap="$extra_dir/models--local--qwen3-coder-reap-25b-a3b-iq4_xs-loom/snapshots/local-v1"
refs="$extra_dir/models--local--qwen3-coder-reap-25b-a3b-iq4_xs-loom/refs"

mkdir -p "$snap/parameter" "$refs"
cp -r "$bundle_src"/. "$snap/"

echo "Downloading pinned GGUF weights from $hf_repo @ $hf_rev..."
hf download "$hf_repo" cerebras_Qwen3-Coder-REAP-25B-A3B-IQ4_XS.gguf \
    --revision "$hf_rev" \
    --local-dir "$snap/parameter"

printf 'local-v1\n' > "$refs/main"
chmod -R a+rX "$extra_dir"

lemonade config set extra_models_dir="$extra_dir"

curl -sf -X POST http://127.0.0.1:13305/v1/models/register \
    -H 'Content-Type: application/json' \
    -d '{"model_name":"user.Qwen3-Coder-REAP-25B-A3B-IQ4_XS-Loom","recipe":"loom","checkpoint":"local/qwen3-coder-reap-25b-a3b-iq4_xs-loom","source":"huggingface","labels":["chat","tool-calling","coding"]}'
echo ""

lemonade list --downloaded
