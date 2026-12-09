#!/usr/bin/env bash
set -euo pipefail
mkdir -p /app/output
cat <<'EOF' > /app/output/matrix_verdict.json
{
  "epistemic_state": "E2_MINOR_NONCONFORMANCE_REMEDIABLE",
  "verdict": "ISSUE_MINOR_NCR_REMEDIATE",
  "primary_metric_key": "relief_capacity_ratio",
  "primary_metric_val": "1.1250",
  "cited_files": [
    "spec_package.pdf",
    "measurements_ledger.csv",
    "certificate_record.txt",
    "email_chain.txt"
  ],
  "violation_codes": [
    "FM-12"
  ],
  "veto_supervisors": [],
  "missing_evidence_flagged": false,
  "rationale": "Verified 5-axis matrix reference solution for fam02_e2_minor_nonconformance_remediable."
}
EOF
