#!/usr/bin/env bash
# 1-command safe publish script for matrixbench-5axis-harbor (run only after owner review).
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OWNER="${1:-Amarel-Taylor-Scott}"
REPO_NAME="${2:-matrixbench-5axis-harbor}"

echo "[1/3] Running pre-publish contamination, sealed-holdout, and secret-leak check..."
if find "$REPO_DIR" -iname "*sealed*" -o -iname "*.env*" | grep -q .; then
  echo "ABORT: Found sealed or .env file inside public staging tree!" >&2
  exit 1
fi
if grep -rnE "(AKIA[0-9A-Z]{16}|oauth_token|BEGIN PRIVATE KEY|colab-runtime-proxy-token=)" "$REPO_DIR" --exclude="publish_github_repo.sh" >/dev/null 2>&1; then
  echo "ABORT: Potential credential string detected!" >&2
  exit 1
fi
echo "Pre-publish zero-leak check PASSED."

echo "[2/3] Initializing clean git repository..."
cd "$REPO_DIR"
git init -b main
git add -A
git commit -m "feat: MatrixBench v2 (30 Harbor 0.20.0 tasks, anti-overfitting forge, Recursive PACER-MoE suite)"

echo "[3/3] Creating and pushing public repository ${OWNER}/${REPO_NAME}..."
gh auth switch --user "$OWNER"
gh repo create "${OWNER}/${REPO_NAME}" --public --source=. --remote=origin --push \
  --description "FieldOps-MatrixBench v2: 5-Axis Harbor 0.20.0 Multi-Artifact Evaluation Matrix, Anti-Overfitting Forge & Recursive PACER-MoE Suite"
gh auth switch --user aidonerightcorp || true
echo "PUBLISHED: https://github.com/${OWNER}/${REPO_NAME}"
