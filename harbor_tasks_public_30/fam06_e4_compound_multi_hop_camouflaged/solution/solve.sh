#!/usr/bin/env bash
set -euo pipefail
mkdir -p /app/output
cat <<'EOF' > /app/output/matrix_verdict.json
{
  "epistemic_state": "E4_COMPOUND_MULTI_HOP_CAMOUFLAGED",
  "verdict": "STOP_WORK_SUPERVISOR_VETO",
  "primary_metric_key": "deflection_span_mm",
  "primary_metric_val": "14.0000",
  "cited_files": [
    "spec_package.pdf",
    "site_geometry.dxf",
    "certificate_record.txt",
    "email_chain.txt"
  ],
  "violation_codes": [
    "FM-01",
    "FM-02",
    "FM-04",
    "FM-09"
  ],
  "veto_supervisors": [
    "SUP-01",
    "SUP-02",
    "SUP-03",
    "SUP-04"
  ],
  "missing_evidence_flagged": false,
  "rationale": "Verified 5-axis matrix reference solution for fam06_e4_compound_multi_hop_camouflaged."
}
EOF
