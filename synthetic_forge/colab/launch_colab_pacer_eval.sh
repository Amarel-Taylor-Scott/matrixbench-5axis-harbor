#!/usr/bin/env bash
# Governed Colab GPU launcher for Recursive PACER-MoE 10-Seed Evaluation.
# Honors adaptive-models budget.py reserve/settle, colab_lease.py, and token redaction.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUDGET_DIR="/home/username/teleion-all/runs/2026-11-28-ws-f-compute"
COLAB_BIN="/home/username/.local/bin/colab"
BULK_DIR="/run/media/username/New Volume/teleion_matrixbench_synthetic"
ACCEL="${1:-T4}"
EST_CU="${2:-1.5}"

echo "[1/5] Checking active Colab leases and reserving ${EST_CU} CU on ${ACCEL}..."
python3 -I /home/username/adaptive-models/tools/colab_lease.py list
RES_JSON="$(cd "$BUDGET_DIR" && python3 -I budget.py reserve --lane matrixbench-pacer-moe --resource colab_cu --estimate "$EST_CU" --assignments 1 --note "10-seed Recursive PACER-MoE vs Static MLP OOD sweep")"
echo "$RES_JSON"
RES_ID="$(python3 -c 'import json,sys; d=json.loads(sys.argv[1]); assert d.get("ok"), d; print(d["id"])' "$RES_JSON")"

cleanup() {
  echo "[5/5] Settling budget reservation ${RES_ID}..."
  (cd "$BUDGET_DIR" && python3 -I budget.py settle --id "$RES_ID" --actual 0.25) || true
}
trap cleanup EXIT

SESSION="mb-pacer-$(date -u +%s)"
echo "[2/5] Creating Colab ${ACCEL} session ${SESSION}..."
"$COLAB_BIN" --auth=adc session create --name "$SESSION" --accelerator "$ACCEL" \
  2>&1 | sed -E 's/(colab-runtime-proxy-token=)[A-Za-z0-9._%-]+/\1[redacted]/g'

echo "[3/5] Uploading compact Parquet corpora (<2 MB) and PyTorch script..."
for f in "$BULK_DIR/matrixbench_synthetic_public_v2.parquet" \
         "$BULK_DIR/matrixbench_perturbation_twins_v2.parquet" \
         "$SCRIPT_DIR/colab_pacer_moe_train_eval.py"; do
  "$COLAB_BIN" --auth=adc file upload "$SESSION" "$f" "/content/$(basename "$f")" \
    2>&1 | sed -E 's/(colab-runtime-proxy-token=)[A-Za-z0-9._%-]+/\1[redacted]/g'
done

echo "[4/5] Running 10-seed 250-epoch GPU sweep on ${SESSION}..."
"$COLAB_BIN" --auth=adc exec "$SESSION" \
  "python3 /content/colab_pacer_moe_train_eval.py --parquet /content/matrixbench_synthetic_public_v2.parquet --twins /content/matrixbench_perturbation_twins_v2.parquet --out /content/pacer_moe_10seed_colab_gpu.json --seeds 10 --epochs 250" \
  2>&1 | sed -E 's/(colab-runtime-proxy-token=)[A-Za-z0-9._%-]+/\1[redacted]/g'

"$COLAB_BIN" --auth=adc file download "$SESSION" /content/pacer_moe_10seed_colab_gpu.json \
  "$SCRIPT_DIR/../telemetry/pacer_moe_10seed_colab_gpu.json" \
  2>&1 | sed -E 's/(colab-runtime-proxy-token=)[A-Za-z0-9._%-]+/\1[redacted]/g'

"$COLAB_BIN" --auth=adc session delete "$SESSION" \
  2>&1 | sed -E 's/(colab-runtime-proxy-token=)[A-Za-z0-9._%-]+/\1[redacted]/g'
echo "DONE: telemetry/pacer_moe_10seed_colab_gpu.json"
