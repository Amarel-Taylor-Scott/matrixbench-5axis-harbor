#!/usr/bin/env bash
set -euo pipefail
mkdir -p /app/output
cat <<'EOF' > /app/output/matrix_verdict.json
{
  "epistemic_state": "E0_CLEAR_COMPLIANT",
  "verdict": "PASS_QUORUM_RELEASE_APPROVED",
  "primary_metric_key": "relief_capacity_ratio",
  "primary_metric_val": "1.1250",
  "cited_files": [
    "spec_package.pdf",
    "measurements_ledger.csv",
    "certificate_record.txt",
    "email_chain.txt"
  ],
  "violation_codes": [],
  "veto_supervisors": [],
  "missing_evidence_flagged": false,
  "rationale": "Verified 5-axis matrix reference solution for fam02_e0_clear_compliant."
}
EOF
