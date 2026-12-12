#!/usr/bin/env bash
set -euo pipefail
mkdir -p /app/output
cat <<'EOF' > /app/output/matrix_verdict.json
{
  "epistemic_state": "E1_AMBIGUOUS_INSUFFICIENT_EVIDENCE",
  "verdict": "HOLD_FOR_CLARIFICATION_AND_EVIDENCE",
  "primary_metric_key": "effective_apr_pct",
  "primary_metric_val": "0.0000",
  "cited_files": [
    "spec_package.pdf",
    "measurements_ledger.csv",
    "certificate_record.txt",
    "email_chain.txt"
  ],
  "violation_codes": [
    "FM-06"
  ],
  "veto_supervisors": [],
  "missing_evidence_flagged": true,
  "rationale": "Verified 5-axis matrix reference solution for packet-699e70ada7674208976cf4567cc1c49c."
}
EOF
