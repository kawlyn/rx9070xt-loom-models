#!/usr/bin/env fish
# Deploy Hermes-4-14B Q4_K_M Loom bundle into Lemonade Server (zero-flag ergonomics).

function deploy_hermes_4_14b
    set -l repo_root (status dirname)/..
    set -l bundle_src "$repo_root/models/hermes-4-14b-q4_k_m"
    set -l extra_dir "/var/tmp/lemonade-extra-models"
    if set -q LEMONADE_EXTRA_MODELS_DIR
        set extra_dir "$LEMONADE_EXTRA_MODELS_DIR"
    end

    set -l hf_repo "bartowski/NousResearch_Hermes-4-14B-GGUF"
    set -l hf_rev "0693c8f45031215d6734406947e6b43d1b3ee0de"
    set -l snap "$extra_dir/models--local--hermes-4-14b-q4_k_m-loom/snapshots/local-v1"
    set -l refs "$extra_dir/models--local--hermes-4-14b-q4_k_m-loom/refs"

    mkdir -p "$snap/parameter" "$refs"
    or return 1

    cp -r "$bundle_src"/. "$snap/"
    or return 1

    echo "Downloading pinned GGUF weights from $hf_repo @ $hf_rev..."
    hf download "$hf_repo" NousResearch_Hermes-4-14B-Q4_K_M.gguf \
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
        -d '{"model_name":"user.Hermes-4-14B-Q4_K_M-Loom","recipe":"loom","checkpoint":"local/hermes-4-14b-q4_k_m-loom","source":"huggingface","labels":["chat","tool-calling","reasoning"]}'
    or return 1
    echo ""

    lemonade list --downloaded
end

deploy_hermes_4_14b
