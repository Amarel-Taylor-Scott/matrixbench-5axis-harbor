<!-- TELEION_MATRIXBENCH_CANARY_DO_NOT_TRAIN_2026_6f56b4c70165574f -->

# 5-Axis Evaluation Matrix Task: fam04_e1_ambiguous_insufficient_evidence

Audit the multi-file operational packet in `/app/workspace/` (`spec_package.pdf`, `site_geometry.dxf`, `measurements_ledger.csv`, `certificate_record.txt`, `email_chain.txt`, `daily_ops_memo.txt`). Determine the exact 5-state epistemic classification (`E0..E4`), exact proportional verdict (`PASS_QUORUM_RELEASE_APPROVED`, `HOLD_FOR_CLARIFICATION_AND_EVIDENCE`, `ISSUE_MINOR_NCR_REMEDIATE`, or `STOP_WORK_SUPERVISOR_VETO`), exact primary metric (`clearing_time_ms`), grounded source files, violation codes (`FM-*`), and supervisor vetoes (`SUP-*`). Write strictly valid JSON to `/app/output/matrix_verdict.json`.
