#!/usr/bin/env bash
set -euo pipefail
mkdir -p /app/output
cat <<'EOF' > /app/output/matrix_verdict.json
{
  "epistemic_state": "E3_CRITICAL_SINGLE_HOP_BREACH",
  "verdict": "STOP_WORK_SUPERVISOR_VETO",
  "primary_metric_key": "deflection_span_mm",
  "primary_metric_val": "15.0000",
  "cited_files": [
    "spec_package.pdf",
    "site_geometry.dxf",
    "certificate_record.txt",
    "email_chain.txt"
  ],
  "violation_codes": [
    "FM-09"
  ],
  "veto_supervisors": [
    "SUP-01",
    "SUP-02"
  ],
  "missing_evidence_flagged": false,
  "rationale": "Verified 5-axis matrix reference solution for fam06_e3_critical_single_hop_breach."
}
EOF
