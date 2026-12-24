#!/usr/bin/env fish
# Deploy Qwen3.8-27B (`Q3_K_S`) Loom bundle into Lemonade Server (zero-flag ergonomics).

function deploy_qwen3_8_27b
    set -l repo_root (status dirname)/..
    set -l bundle_src "$repo_root/models/qwen3.8-27b-q3_k_s"
    set -l extra_dir "/var/tmp/lemonade-extra-models"
    if set -q LEMONADE_EXTRA_MODELS_DIR
        set extra_dir "$LEMONADE_EXTRA_MODELS_DIR"
    end

    set -l hf_repo "bartowski/Qwen3.8-27B-GGUF"
    set -l hf_rev "87410e7b9a5c21e6ca70c0c9cc5237de909fe621"
    set -l snap "$extra_dir/models--local--qwen3.8-27b-q3_k_s-loom/snapshots/local-v1"
    set -l refs "$extra_dir/models--local--qwen3.8-27b-q3_k_s-loom/refs"

    mkdir -p "$snap/parameter" "$refs"
    or return 1

    cp -r "$bundle_src"/. "$snap/"
    or return 1

    echo "Downloading pinned GGUF weights from $hf_repo @ $hf_rev..."
    hf download "$hf_repo" Qwen3.8-27B-Q3_K_S.gguf \
        --revision "$hf_rev" \
        --local-dir "$snap/parameter"
    or return 1

    printf 'local-v1\n' > "$refs/main"
    chmod -R a+rX "$extra_dir"
    or return 1

    lemonade config set extra_models_dir="$extra_dir"
    or return 1

    curl -sf -X POST http://127.0.0.1:13305/v1/models/register \
        -H 'Content-Type: application/json' \
        -d '{"model_name":"user.Qwen3.8-27B-Q3_K_S-Loom","recipe":"loom","checkpoint":"local/qwen3.8-27b-q3_k_s-loom","source":"huggingface","labels":["chat","tool-calling","reasoning"]}'
    or return 1
    echo ""

    lemonade list --downloaded
end

deploy_qwen3_8_27b
