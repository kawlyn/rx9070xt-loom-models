#!/usr/bin/env fish
# Deploy gpt-oss-20b Q4_K_M Loom bundle into Lemonade Server (zero-flag ergonomics).

function deploy_gpt_oss_20b
    set -l repo_root (status dirname)/..
    set -l bundle_src "$repo_root/models/gpt-oss-20b-q4_k_m"
    set -l extra_dir "/var/tmp/lemonade-extra-models"
    if set -q LEMONADE_EXTRA_MODELS_DIR
        set extra_dir "$LEMONADE_EXTRA_MODELS_DIR"
    end

    set -l hf_repo "unsloth/gpt-oss-20b-GGUF"
    set -l hf_rev "d449b42d93e1c2c7bda5312f5c25c8fb91dfa9b4"
    set -l snap "$extra_dir/models--local--gpt-oss-20b-q4_k_m-loom/snapshots/local-v1"
    set -l refs "$extra_dir/models--local--gpt-oss-20b-q4_k_m-loom/refs"

    mkdir -p "$snap/parameter" "$refs"
    or return 1

    cp -r "$bundle_src"/. "$snap/"
    or return 1

    echo "Downloading pinned GGUF weights from $hf_repo @ $hf_rev..."
    hf download "$hf_repo" gpt-oss-20b-Q4_K_M.gguf \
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
        -d '{"model_name":"user.gpt-oss-20b-Q4_K_M-Loom","recipe":"loom","checkpoint":"local/gpt-oss-20b-q4_k_m-loom","source":"huggingface","labels":["chat","tool-calling","reasoning"]}'
    or return 1
    echo ""

    lemonade list --downloaded
end

deploy_gpt_oss_20b
