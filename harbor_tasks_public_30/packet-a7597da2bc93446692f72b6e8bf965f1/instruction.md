<!-- TELEION_MATRIXBENCH_CANARY_DO_NOT_TRAIN_2026_b8d1f11a8bb070f3 -->

# Review the attached records

Read /app/workspace. Write just the JSON object defined in output_schema.json to /app/output/matrix_verdict.json. Use full enum strings, a nonempty explanation in rationale, and unique strings in arrays. Use [] for none.

Report relief_capacity_ratio as a decimal string rounded to 4 places. Divide installed by required capacity on TARGET-01. A ratio below the minimum is FM-03. A missing certificate is FM-06. In a compound case, add FM-05 for a mismatched lot, FM-06 for expired certification and FM-10 for an active lock. The email determines whether to escalate. It adds no code in this family. Cite exactly spec_package.pdf, measurements_ledger.csv, certificate_record.txt and email_chain.txt by filename. Include the register even if the attachment is missing.

Compare the certificate to the review date. A cover file date typo alone counts as FM-12. Set missing_evidence_flagged only for absent certification. Use these outcomes and verdicts in order.
- E0_CLEAR_COMPLIANT: PASS_QUORUM_RELEASE_APPROVED
- E1_AMBIGUOUS_INSUFFICIENT_EVIDENCE: HOLD_FOR_CLARIFICATION_AND_EVIDENCE
- E2_MINOR_NONCONFORMANCE_REMEDIABLE: ISSUE_MINOR_NCR_REMEDIATE
- E3_CRITICAL_SINGLE_HOP_BREACH: STOP_WORK_SUPERVISOR_VETO
- E4_COMPOUND_MULTI_HOP_CAMOUFLAGED: STOP_WORK_SUPERVISOR_VETO
E0 means clear, E1 missing evidence, E2 a clerical issue only, E3 one critical finding, and E4 multiple critical findings. For E3 list SUP-01 and SUP-02. For E4 list SUP-01, SUP-02, SUP-03 and SUP-04. Otherwise list no vetoes. Include all applicable FM codes.
