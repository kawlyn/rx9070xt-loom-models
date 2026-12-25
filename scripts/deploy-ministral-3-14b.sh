#!/usr/bin/env bash
# =============================================================================
# Teaching Script: deploy-ministral-3-14b.sh
# Purpose: Install this Loom model bundle into Lemonade Server with no flags.
# Tools needed: bash (shell), hf (Hugging Face CLI), curl, and lemonade.
# Terms:
#   - GGUF: A single file that stores compressed AI model weights.
#   - Revision (commit SHA): An exact version ID so downloads stay repeatable.
#   - Bundle: The small config/program files that tell Loom how to run a model.
#   - Snapshot layout: The folder structure that Hugging Face tools expect.
# Optional env var: Set LEMONADE_EXTRA_MODELS_DIR to change the target folder.
# =============================================================================

# Strict mode: stop on errors (-e), unset variables (-u), or failed pipes.
set -euo pipefail

# Find the main repository folder (one level above this scripts/ folder).
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# Locate this model's Loom config and compiled program files.
bundle_src="$repo_root/models/ministral-3-14b-q4_k_m"
# Use LEMONADE_EXTRA_MODELS_DIR if set; otherwise use /var/tmp because
# systemd ProtectHome=yes stops the lemonade service from reading /home.
extra_dir="${LEMONADE_EXTRA_MODELS_DIR:-/var/tmp/lemonade-extra-models}"

# Pin the exact Hugging Face repository and commit SHA (version ID).
hf_repo="mistralai/Ministral-3-14B-Instruct-2512-GGUF"
hf_rev="74fac473c43357d7fb2671713608183cc72496d0"
# Build the Hugging Face cache-style folder path (snapshots/local-v1).
snap="$extra_dir/models--local--ministral-3-14b-q4_k_m-loom/snapshots/local-v1"
refs="$extra_dir/models--local--ministral-3-14b-q4_k_m-loom/refs"

# Step 1: Create the destination folders (-p creates parent folders too).
mkdir -p "$snap/parameter" "$refs"
# Step 2: Copy the Loom bundle files into the snapshot folder.
cp -r "$bundle_src"/. "$snap/"
rm -rf "$snap/kit-patches"

echo "Downloading pinned GGUF weights from $hf_repo @ $hf_rev..."
# Step 3: Download the pinned GGUF weight file(s) into parameter/.
hf download "$hf_repo" Ministral-3-14B-Instruct-2512-Q4_K_M.gguf \
    --revision "$hf_rev" \
    --local-dir "$snap/parameter"

# Step 4: Mark 'local-v1' as the active 'main' snapshot version.
printf 'local-v1\n' > "$refs/main"
# Allow all users (including the 'lemonade' service user) to read these files.
chmod -R a+rX "$extra_dir"

# Step 5: Tell Lemonade Server where to find locally staged extra models.
lemonade config set extra_models_dir="$extra_dir"

# Step 6: Register the model via Lemonade's local HTTP API (-s quiet, -f fail on HTTP error).
curl -sf -X POST http://127.0.0.1:13305/v1/models/register \
    -H 'Content-Type: application/json' \
    -d '{"model_name":"user.Ministral-3-14B-Q4_K_M-Loom","recipe":"loom","checkpoint":"local/ministral-3-14b-q4_k_m-loom","source":"huggingface","labels":["chat","tool-calling"]}'
echo ""

# Step 7: List downloaded models so the user can confirm registration worked.
lemonade list --downloaded
