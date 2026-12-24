#!/usr/bin/env fish
# Deploy Qwen3.5-4B Q8_0 Loom bundle into Lemonade Server (zero-flag ergonomics).

function deploy_qwen3_5_4b
    set -l repo_root (status dirname)/..
    set -l bundle_src "$repo_root/models/qwen3.5-4b-q8_0"
    set -l extra_dir "/var/tmp/lemonade-extra-models"
    if set -q LEMONADE_EXTRA_MODELS_DIR
        set extra_dir "$LEMONADE_EXTRA_MODELS_DIR"
    end

    set -l hf_repo "unsloth/Qwen3.5-4B-GGUF"
    set -l hf_rev "e87f176479d0855a907a41277aca2f8ee7a09523"
    set -l snap "$extra_dir/models--local--qwen3.5-4b-q8_0-loom/snapshots/local-v1"
    set -l refs "$extra_dir/models--local--qwen3.5-4b-q8_0-loom/refs"

    mkdir -p "$snap/parameter" "$refs"
    or return 1
    cp -r "$bundle_src"/. "$snap/"
    or return 1
    hf download "$hf_repo" Qwen3.5-4B-Q8_0.gguf --revision "$hf_rev" --local-dir "$snap/parameter"
    or return 1
    printf 'local-v1\n' > "$refs/main"
    chmod -R a+rX "$extra_dir"
    or return 1
    lemonade config set extra_models_dir="$extra_dir"
    or return 1
    curl -sf -X POST http://127.0.0.1:13305/v1/models/register \
        -H 'Content-Type: application/json' \
        -d '{"model_name":"user.Qwen3.5-4B-Q8_0-Loom","recipe":"loom","checkpoint":"local/qwen3.5-4b-q8_0-loom","source":"huggingface","labels":["chat","tool-calling","reasoning"]}'
    or return 1
    echo ""
    lemonade list --downloaded
end

deploy_qwen3_5_4b
