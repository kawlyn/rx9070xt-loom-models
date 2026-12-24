#!/usr/bin/env fish
# Deploy Gemma 4 12B-it Q4_K_M + MTP Loom bundle into Lemonade Server (zero-flag ergonomics).

function deploy_gemma4_12b_mtp
    set -l repo_root (status dirname)/..
    set -l bundle_src "$repo_root/models/gemma-4-12b-it-mtp-q4_k_m"
    set -l extra_dir "/var/tmp/lemonade-extra-models"
    if set -q LEMONADE_EXTRA_MODELS_DIR
        set extra_dir "$LEMONADE_EXTRA_MODELS_DIR"
    end

    set -l hf_repo "unsloth/gemma-4-12b-it-GGUF"
    set -l hf_rev "fc034cfff751157913579611efad8462ac1be606"
    set -l snap "$extra_dir/models--local--gemma-4-12B-it-mtp-loom/snapshots/local-v1"
    set -l refs "$extra_dir/models--local--gemma-4-12B-it-mtp-loom/refs"

    mkdir -p "$snap/parameter" "$refs"
    or return 1

    cp -r "$bundle_src"/. "$snap/"
    or return 1

    echo "Downloading pinned GGUF weights from $hf_repo @ $hf_rev..."
    hf download "$hf_repo" gemma-4-12b-it-Q4_K_M.gguf mtp-gemma-4-12b-it.gguf \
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
        -d '{"model_name":"user.Gemma-4-12B-it-MTP-Loom","recipe":"loom","checkpoint":"local/gemma-4-12B-it-mtp-loom","source":"huggingface","labels":["chat","tool-calling","reasoning","mtp"]}'
    or return 1
    echo ""

    lemonade load Gemma-4-12B-it-MTP-Loom
    or return 1
    lemonade status
end

deploy_gemma4_12b_mtp
