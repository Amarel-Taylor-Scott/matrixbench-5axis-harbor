#!/usr/bin/env bash
set -euo pipefail
mkdir -p /app/output
cat <<'EOF' > /app/output/matrix_verdict.json
{
  "epistemic_state": "E0_CLEAR_COMPLIANT",
  "verdict": "PASS_QUORUM_RELEASE_APPROVED",
  "primary_metric_key": "target_span_m",
  "primary_metric_val": "10.0000",
  "cited_files": [
    "spec_package.pdf",
    "site_geometry.dxf",
    "certificate_record.txt",
    "email_chain.txt"
  ],
  "violation_codes": [],
  "veto_supervisors": [],
  "missing_evidence_flagged": false,
  "rationale": "Verified 5-axis matrix reference solution for packet-07772635380d452ebe52d46693c09a20."
}
EOF
