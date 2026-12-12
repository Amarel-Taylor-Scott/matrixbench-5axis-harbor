#!/usr/bin/env bash
set -euo pipefail
mkdir -p /app/output
cat <<'EOF' > /app/output/matrix_verdict.json
{
  "epistemic_state": "E4_COMPOUND_MULTI_HOP_CAMOUFLAGED",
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
    "FM-03",
    "FM-05",
    "FM-06",
    "FM-10"
  ],
  "veto_supervisors": [
    "SUP-01",
    "SUP-02",
    "SUP-03",
    "SUP-04"
  ],
  "missing_evidence_flagged": false,
  "rationale": "Verified 5-axis matrix reference solution for packet-0f9ce0cfad2047c0a0242fd969815635."
}
EOF
