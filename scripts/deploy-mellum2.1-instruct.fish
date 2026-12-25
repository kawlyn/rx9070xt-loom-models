#!/usr/bin/env fish
# =============================================================================
# Teaching Script: deploy-mellum2.1-instruct.fish
# Purpose: Install this Loom model bundle into Lemonade Server with no flags.
# Tools needed: fish (shell), hf (Hugging Face CLI), curl, and lemonade.
# Terms:
#   - GGUF: A single file that stores compressed AI model weights.
#   - Revision (commit SHA): An exact version ID so downloads stay repeatable.
#   - Bundle: The small config/program files that tell Loom how to run a model.
#   - Snapshot layout: The folder structure that Hugging Face tools expect.
# Optional env var: Set LEMONADE_EXTRA_MODELS_DIR to change the target folder.
# =============================================================================


# Wrap the steps inside a function so local variables stay inside it.
function deploy_mellum2_1_instruct
    # Find the main repository folder (one level above this scripts/ folder).
    set -l repo_root (status dirname)/..
    # Locate this model's Loom config and compiled program files.
    set -l bundle_src "$repo_root/models/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp"
    # Default target is /var/tmp because systemd ProtectHome=yes blocks /home.
    set -l extra_dir "/var/tmp/lemonade-extra-models"
    # Allow the user to override the target folder with an environment variable.
    if set -q LEMONADE_EXTRA_MODELS_DIR
        set extra_dir "$LEMONADE_EXTRA_MODELS_DIR"
    end

    # Pin the exact Hugging Face repository and commit SHA (version ID).
    set -l hf_repo "JetBrains/Mellum2.1-12B-A2.5B-Instruct-GGUF"
    set -l hf_rev "a7b59537ac5f9405d641b1dbef6ba3a6ba8c0ab1"
    set -l gguf_file "Mellum2.1-12B-A2.5B-Instruct-MTP-MXFP4_MOE.gguf"
    # Build the Hugging Face cache-style folder path (snapshots/local-v1).
    set -l snap "$extra_dir/models--local--mellum2.1-12b-a2.5b-instruct-mxfp4-mtp-loom/snapshots/local-v1"
    set -l refs "$extra_dir/models--local--mellum2.1-12b-a2.5b-instruct-mxfp4-mtp-loom/refs"

    # Step 1: Create the destination folders (-p creates parent folders too).
    mkdir -p "$snap/parameter" "$refs"
    or return 1 # Stop right away if the previous command failed.

    # Step 2: Copy the Loom bundle files into the snapshot folder.
    cp -r "$bundle_src"/. "$snap/"
    or return 1 # Stop right away if the previous command failed.

    echo "Downloading pinned GGUF weights from $hf_repo @ $hf_rev..."
    # Step 3: Download the pinned GGUF weight file(s) into parameter/.
    # Note: In this Hugging Face repo, the file sits inside an mtp/ subfolder.
    hf download "$hf_repo" "mtp/$gguf_file" \
        --revision "$hf_rev" \
        --local-dir "$snap/parameter"
    or return 1 # Stop right away if the previous command failed.

    # Step 3b: Move the downloaded file up from mtp/ so it matches model.json.
    if test -f "$snap/parameter/mtp/$gguf_file"
        mv "$snap/parameter/mtp/$gguf_file" "$snap/parameter/$gguf_file"
        or return 1 # Stop right away if the previous command failed.
        rmdir "$snap/parameter/mtp" 2>/dev/null; or true
    end

    # Step 4: Mark 'local-v1' as the active 'main' snapshot version.
    printf 'local-v1\n' > "$refs/main"
    # Allow all users (including the 'lemonade' service user) to read these files.
    chmod -R a+rX "$extra_dir"
    or return 1 # Stop right away if the previous command failed.

    # Step 5: Tell Lemonade Server where to find locally staged extra models.
    lemonade config set extra_models_dir="$extra_dir"
    or return 1 # Stop right away if the previous command failed.

    # Step 6: Register the model via Lemonade's local HTTP API (-s quiet, -f fail on HTTP error).
    curl -sf -X POST http://127.0.0.1:13305/v1/models/register \
        -H 'Content-Type: application/json' \
        -d '{"model_name":"user.Mellum2.1-12B-A2.5B-Instruct-MTP-Loom","recipe":"loom","checkpoint":"local/mellum2.1-12b-a2.5b-instruct-mxfp4-mtp-loom","source":"huggingface","labels":["chat","coding","tool-calling"]}'
    or return 1 # Stop right away if the previous command failed.
    echo ""

    # Step 7: List downloaded models so the user can confirm registration worked.
    lemonade list --downloaded
end

# Run the function defined above when this script is executed.
deploy_mellum2_1_instruct
