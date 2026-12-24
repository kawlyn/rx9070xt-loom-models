#!/usr/bin/env fish
# Deploy Devstral Small 2 24B Instruct 2512 (`Q3_K_M`) Loom bundle into Lemonade Server (zero-flag ergonomics).

function deploy_devstral_small_2_24b
    set -l repo_root (status dirname)/..
    set -l bundle_src "$repo_root/models/devstral-small-2-24b-q3_k_m"
    set -l extra_dir "/var/tmp/lemonade-extra-models"
    if set -q LEMONADE_EXTRA_MODELS_DIR
        set extra_dir "$LEMONADE_EXTRA_MODELS_DIR"
    end

    set -l hf_repo "unsloth/Devstral-Small-2-24B-Instruct-2512-GGUF"
    set -l hf_rev "6e458b8add42681bfd023de5eab93637694aaf82"
    set -l snap "$extra_dir/models--local--devstral-small-2-24b-q3_k_m-loom/snapshots/local-v1"
    set -l refs "$extra_dir/models--local--devstral-small-2-24b-q3_k_m-loom/refs"

    mkdir -p "$snap/parameter" "$refs"
    or return 1

    cp -r "$bundle_src"/. "$snap/"
    or return 1

    echo "Downloading pinned GGUF weights from $hf_repo @ $hf_rev..."
    hf download "$hf_repo" Devstral-Small-2-24B-Instruct-2512-Q3_K_M.gguf \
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
        -d '{"model_name":"user.Devstral-Small-2-24B-Q3_K_M-Loom","recipe":"loom","checkpoint":"local/devstral-small-2-24b-q3_k_m-loom","source":"huggingface","labels":["chat","tool-calling","coding"]}'
    or return 1
    echo ""

    lemonade list --downloaded
end

deploy_devstral_small_2_24b
