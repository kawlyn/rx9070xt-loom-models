#!/usr/bin/env fish
# =============================================================================
# Teaching Script: deploy-qwen3.5-9b.fish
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
function deploy_qwen3_5_9b
    # Find the main repository folder (one level above this scripts/ folder).
    set -l repo_root (status dirname)/..
    # Locate this model's Loom config and compiled program files.
    set -l bundle_src "$repo_root/models/qwen3.5-9b-q6_k"
    # Default target is /var/tmp because systemd ProtectHome=yes blocks /home.
    set -l extra_dir "/var/tmp/lemonade-extra-models"
    # Allow the user to override the target folder with an environment variable.
    if set -q LEMONADE_EXTRA_MODELS_DIR
        set extra_dir "$LEMONADE_EXTRA_MODELS_DIR"
    end

    # Pin the exact Hugging Face repository and commit SHA (version ID).
    set -l hf_repo "unsloth/Qwen3.5-9B-GGUF"
    set -l hf_rev "3885219b6810b007914f3a7950a8d1b469d598a5"
    # Build the Hugging Face cache-style folder path (snapshots/local-v1).
    set -l snap "$extra_dir/models--local--qwen3.5-9b-q6_k-loom/snapshots/local-v1"
    set -l refs "$extra_dir/models--local--qwen3.5-9b-q6_k-loom/refs"

    # Step 1: Create the destination folders (-p creates parent folders too).
    mkdir -p "$snap/parameter" "$refs"
    or return 1 # Stop right away if the previous command failed.

    # Step 2: Copy the Loom bundle files into the snapshot folder.
    cp -r "$bundle_src"/. "$snap/"
    or return 1 # Stop right away if the previous command failed.

    echo "Downloading pinned GGUF weights from $hf_repo @ $hf_rev..."
    # Step 3: Download the pinned GGUF weight file(s) into parameter/.
    hf download "$hf_repo" Qwen3.5-9B-Q6_K.gguf \
        --revision "$hf_rev" \
        --local-dir "$snap/parameter"
    or return 1 # Stop right away if the previous command failed.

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
        -d '{"model_name":"user.Qwen3.5-9B-Q6_K-Loom","recipe":"loom","checkpoint":"local/qwen3.5-9b-q6_k-loom","source":"huggingface","labels":["chat","tool-calling","reasoning"]}'
    or return 1 # Stop right away if the previous command failed.
    echo ""

    # Step 7: List downloaded models so the user can confirm registration worked.
    lemonade list --downloaded
end

# Run the function defined above when this script is executed.
deploy_qwen3_5_9b
