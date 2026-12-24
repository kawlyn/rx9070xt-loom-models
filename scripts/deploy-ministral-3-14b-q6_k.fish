#!/usr/bin/env fish
# Deploy Ministral 3 14B Q6_K Loom bundle into Lemonade Server (zero-flag ergonomics).

function deploy_ministral_3_14b_q6_k
    set -l repo_root (status dirname)/..
    set -l bundle_src "$repo_root/models/ministral-3-14b-q6_k"
    set -l extra_dir "/var/tmp/lemonade-extra-models"
    if set -q LEMONADE_EXTRA_MODELS_DIR
        set extra_dir "$LEMONADE_EXTRA_MODELS_DIR"
    end

    set -l hf_repo "unsloth/Ministral-3-14B-Instruct-2512-GGUF"
    set -l hf_rev "9b948841b705cc11285ff274b84ba6c885908b19"
    set -l snap "$extra_dir/models--local--ministral-3-14b-q6_k-loom/snapshots/local-v1"
    set -l refs "$extra_dir/models--local--ministral-3-14b-q6_k-loom/refs"

    mkdir -p "$snap/parameter" "$refs"
    or return 1

    cp -r "$bundle_src"/. "$snap/"
    or return 1

    echo "Downloading pinned GGUF weights from $hf_repo @ $hf_rev..."
    hf download "$hf_repo" Ministral-3-14B-Instruct-2512-Q6_K.gguf \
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
        -d '{"model_name":"user.Ministral-3-14B-Q6_K-Loom","recipe":"loom","checkpoint":"local/ministral-3-14b-q6_k-loom","source":"huggingface","labels":["chat","tool-calling"]}'
    or return 1
    echo ""

    lemonade list --downloaded
end

deploy_ministral_3_14b_q6_k
