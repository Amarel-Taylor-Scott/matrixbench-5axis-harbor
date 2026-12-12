#!/usr/bin/env bash
set -euo pipefail
mkdir -p /app/output
cat <<'EOF' > /app/output/matrix_verdict.json
{
  "epistemic_state": "E3_CRITICAL_SINGLE_HOP_BREACH",
  "verdict": "STOP_WORK_SUPERVISOR_VETO",
  "primary_metric_key": "relief_capacity_ratio",
  "primary_metric_val": "0.8625",
  "cited_files": [
    "spec_package.pdf",
    "measurements_ledger.csv",
    "certificate_record.txt",
    "email_chain.txt"
  ],
  "violation_codes": [
    "FM-03"
  ],
  "veto_supervisors": [
    "SUP-01",
    "SUP-02"
  ],
  "missing_evidence_flagged": false,
  "rationale": "Verified 5-axis matrix reference solution for packet-157a6f61b7344edb81c81c8fe092dc02."
}
EOF
