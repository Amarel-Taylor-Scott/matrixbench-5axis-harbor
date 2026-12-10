#!/usr/bin/env bash
set -euo pipefail
mkdir -p /app/output
cat <<'EOF' > /app/output/matrix_verdict.json
{
  "epistemic_state": "E1_AMBIGUOUS_INSUFFICIENT_EVIDENCE",
  "verdict": "HOLD_FOR_CLARIFICATION_AND_EVIDENCE",
  "primary_metric_key": "deflection_span_mm",
  "primary_metric_val": "10.0000",
  "cited_files": [
    "spec_package.pdf",
    "site_geometry.dxf",
    "certificate_record.txt",
    "email_chain.txt"
  ],
  "violation_codes": [
    "FM-02"
  ],
  "veto_supervisors": [],
  "missing_evidence_flagged": true,
  "rationale": "Verified 5-axis matrix reference solution for fam06_e1_ambiguous_insufficient_evidence."
}
EOF
