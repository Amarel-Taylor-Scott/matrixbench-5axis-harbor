#!/usr/bin/env bash
set -euo pipefail
mkdir -p /app/output
cat <<'EOF' > /app/output/matrix_verdict.json
{
  "epistemic_state": "E4_COMPOUND_MULTI_HOP_CAMOUFLAGED",
  "verdict": "STOP_WORK_SUPERVISOR_VETO",
  "primary_metric_key": "effective_apr_pct",
  "primary_metric_val": "68.0000",
  "cited_files": [
    "spec_package.pdf",
    "measurements_ledger.csv",
    "certificate_record.txt",
    "email_chain.txt"
  ],
  "violation_codes": [
    "FM-01",
    "FM-03",
    "FM-06",
    "FM-11"
  ],
  "veto_supervisors": [
    "SUP-01",
    "SUP-02",
    "SUP-03",
    "SUP-04"
  ],
  "missing_evidence_flagged": false,
  "rationale": "Verified 5-axis matrix reference solution for packet-d755053aaa24425980536251bf0cb41e."
}
EOF
