#!/usr/bin/env fish
# Deploy Mellum2.1-12B-A2.5B-Thinking MTP MXFP4_MOE Loom bundle into Lemonade Server (zero-flag ergonomics).

function deploy_mellum2_1_thinking
    set -l repo_root (status dirname)/..
    set -l bundle_src "$repo_root/models/mellum2.1-12b-a2.5b-thinking-mxfp4-mtp"
    set -l extra_dir "/var/tmp/lemonade-extra-models"
    if set -q LEMONADE_EXTRA_MODELS_DIR
        set extra_dir "$LEMONADE_EXTRA_MODELS_DIR"
    end

    set -l hf_repo "JetBrains/Mellum2.1-12B-A2.5B-Thinking-GGUF"
    set -l hf_rev "42f68c5f53975b7b88bd6dca61161ae88dc3c149"
    set -l gguf_file "Mellum2.1-12B-A2.5B-Thinking-MTP-MXFP4_MOE.gguf"
    set -l snap "$extra_dir/models--local--mellum2.1-12b-a2.5b-thinking-mxfp4-mtp-loom/snapshots/local-v1"
    set -l refs "$extra_dir/models--local--mellum2.1-12b-a2.5b-thinking-mxfp4-mtp-loom/refs"

    mkdir -p "$snap/parameter" "$refs"
    or return 1

    cp -r "$bundle_src"/. "$snap/"
    or return 1

    echo "Downloading pinned GGUF weights from $hf_repo @ $hf_rev..."
    hf download "$hf_repo" "mtp/$gguf_file" \
        --revision "$hf_rev" \
        --local-dir "$snap/parameter"
    or return 1

    if test -f "$snap/parameter/mtp/$gguf_file"
        mv "$snap/parameter/mtp/$gguf_file" "$snap/parameter/$gguf_file"
        or return 1
        rmdir "$snap/parameter/mtp" 2>/dev/null; or true
    end

    printf 'local-v1\n' > "$refs/main"
    chmod -R a+rX "$extra_dir"
    or return 1

    lemonade config set extra_models_dir="$extra_dir"
    or return 1

    curl -sf -X POST http://127.0.0.1:13305/v1/models/register \
        -H 'Content-Type: application/json' \
        -d '{"model_name":"user.Mellum2.1-12B-A2.5B-Thinking-MTP-Loom","recipe":"loom","checkpoint":"local/mellum2.1-12b-a2.5b-thinking-mxfp4-mtp-loom","source":"huggingface","labels":["chat","coding","tool-calling","reasoning"]}'
    or return 1
    echo ""

    lemonade list --downloaded
end

deploy_mellum2_1_thinking
