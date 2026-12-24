#!/usr/bin/env fish
# Deploy Ministral 3 14B Instruct 2512 Q4_K_M Loom bundle into Lemonade Server (zero-flag ergonomics).

function deploy_ministral_3_14b
    set -l repo_root (status dirname)/..
    set -l bundle_src "$repo_root/models/ministral-3-14b-q4_k_m"
    set -l extra_dir "/var/tmp/lemonade-extra-models"
    if set -q LEMONADE_EXTRA_MODELS_DIR
        set extra_dir "$LEMONADE_EXTRA_MODELS_DIR"
    end

    set -l hf_repo "mistralai/Ministral-3-14B-Instruct-2512-GGUF"
    set -l hf_rev "74fac473c43357d7fb2671713608183cc72496d0"
    set -l snap "$extra_dir/models--local--ministral-3-14b-q4_k_m-loom/snapshots/local-v1"
    set -l refs "$extra_dir/models--local--ministral-3-14b-q4_k_m-loom/refs"

    mkdir -p "$snap/parameter" "$refs"
    or return 1

    cp -r "$bundle_src"/. "$snap/"
    or return 1
    rm -rf "$snap/kit-patches"

    echo "Downloading pinned GGUF weights from $hf_repo @ $hf_rev..."
    hf download "$hf_repo" Ministral-3-14B-Instruct-2512-Q4_K_M.gguf \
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
        -d '{"model_name":"user.Ministral-3-14B-Q4_K_M-Loom","recipe":"loom","checkpoint":"local/ministral-3-14b-q4_k_m-loom","source":"huggingface","labels":["chat","tool-calling"]}'
    or return 1
    echo ""

    lemonade list --downloaded
end

deploy_ministral_3_14b
