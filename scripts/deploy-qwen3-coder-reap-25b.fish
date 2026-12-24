#!/usr/bin/env fish
# Deploy Qwen3-Coder-REAP-25B-A3B (`IQ4_XS`) Loom bundle into Lemonade Server (zero-flag ergonomics).

function deploy_qwen3_coder_reap_25b
    set -l repo_root (status dirname)/..
    set -l bundle_src "$repo_root/models/qwen3-coder-reap-25b-a3b-iq4_xs"
    set -l extra_dir "/var/tmp/lemonade-extra-models"
    if set -q LEMONADE_EXTRA_MODELS_DIR
        set extra_dir "$LEMONADE_EXTRA_MODELS_DIR"
    end

    set -l hf_repo "bartowski/cerebras_Qwen3-Coder-REAP-25B-A3B-GGUF"
    set -l hf_rev "c279f99e1b6bd4b4afd300c07d4cb0614c67452b"
    set -l snap "$extra_dir/models--local--qwen3-coder-reap-25b-a3b-iq4_xs-loom/snapshots/local-v1"
    set -l refs "$extra_dir/models--local--qwen3-coder-reap-25b-a3b-iq4_xs-loom/refs"

    mkdir -p "$snap/parameter" "$refs"
    or return 1

    cp -r "$bundle_src"/. "$snap/"
    or return 1

    echo "Downloading pinned GGUF weights from $hf_repo @ $hf_rev..."
    hf download "$hf_repo" cerebras_Qwen3-Coder-REAP-25B-A3B-IQ4_XS.gguf \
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
        -d '{"model_name":"user.Qwen3-Coder-REAP-25B-A3B-IQ4_XS-Loom","recipe":"loom","checkpoint":"local/qwen3-coder-reap-25b-a3b-iq4_xs-loom","source":"huggingface","labels":["chat","tool-calling","coding"]}'
    or return 1
    echo ""

    lemonade list --downloaded
end

deploy_qwen3_coder_reap_25b
