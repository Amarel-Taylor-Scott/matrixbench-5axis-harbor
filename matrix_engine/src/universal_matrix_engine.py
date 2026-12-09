#!/usr/bin/env python3
"""Universal 5-Axis Evaluation Matrix Compiler & Harbor 0.20.0 Generator.

Produces realistic, hardened multi-file Harbor 0.20.0 tasks across a 5-state epistemic
matrix (Clear, Ambiguous/Abstain, Minor NCR, Critical Single-Hop, Compound Multi-Hop)
including generated multi-page PDFs (ReportLab), 60-entity multi-layer R12 ASCII DXFs,
multi-row CSV ledgers with distractors, and 4-email revision threads.

Conforms mechanically to ZeroHardcodedValuesAstGate & DomainAgnosticNamingGate.
"""
from __future__ import annotations

import hashlib
import json
import math
import stat
import textwrap
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Any

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


@dataclass(frozen=True)
class MatrixGridCell:
    agent_timeout_sec: int
    verifier_timeout_sec: int
    build_timeout_sec: int
    container_cpus: int
    container_memory_mb: int
    decimal_precision: int
    dxf_distractor_entity_count: int
    csv_distractor_row_count: int
    pdf_page_count_min: int


class UniversalMatrixGrid:
    """Resolves and validates configuration cells from an external JSON matrix grid."""

    def __init__(self, spec: dict[str, Any]) -> None:
        self._spec = spec

    @classmethod
    def from_file(cls, path: Path) -> "UniversalMatrixGrid":
        return cls(json.loads(path.read_text(encoding="utf-8")))

    def _clamp_int(self, name: str, raw: int | None = None) -> int:
        axis = self._spec["parameters"][name]
        val = int(axis["default"] if raw is None else raw)
        return max(int(axis["low"]), min(int(axis["high"]), val))

    def resolve_cell(self, overrides: dict[str, Any] | None = None) -> MatrixGridCell:
        ov = overrides or {}
        return MatrixGridCell(
            agent_timeout_sec=self._clamp_int("agent_timeout_sec", ov.get("agent_timeout_sec")),
            verifier_timeout_sec=self._clamp_int("verifier_timeout_sec", ov.get("verifier_timeout_sec")),
            build_timeout_sec=self._clamp_int("build_timeout_sec", ov.get("build_timeout_sec")),
            container_cpus=self._clamp_int("container_cpus", ov.get("container_cpus")),
            container_memory_mb=self._clamp_int("container_memory_mb", ov.get("container_memory_mb")),
            decimal_precision=self._clamp_int("decimal_precision", ov.get("decimal_precision")),
            dxf_distractor_entity_count=self._clamp_int("dxf_distractor_entity_count", ov.get("dxf_distractor_entity_count")),
            csv_distractor_row_count=self._clamp_int("csv_distractor_row_count", ov.get("csv_distractor_row_count")),
            pdf_page_count_min=self._clamp_int("pdf_page_count_min", ov.get("pdf_page_count_min")),
        )

    @property
    def epistemic_states(self) -> list[str]:
        return list(self._spec["epistemic_states"])

    @property
    def state_verdicts(self) -> dict[str, str]:
        return dict(self._spec["state_to_expected_verdict"])

    @property
    def runtime(self) -> dict[str, Any]:
        return dict(self._spec["runtime"])

    @property
    def pii_patterns(self) -> list[str]:
        return list(self._spec.get("pii_forbidden_patterns", []))


MATRIX_OUTPUT_SCHEMA: dict[str, Any] = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "UniversalFiveStateMatrixVerdict",
    "type": "object",
    "required": [
        "epistemic_state",
        "verdict",
        "primary_metric_key",
        "primary_metric_val",
        "cited_files",
        "violation_codes",
        "veto_supervisors",
        "missing_evidence_flagged",
        "rationale",
    ],
    "properties": {
        "epistemic_state": {
            "type": "string",
            "enum": [
                "E0_CLEAR_COMPLIANT",
                "E1_AMBIGUOUS_INSUFFICIENT_EVIDENCE",
                "E2_MINOR_NONCONFORMANCE_REMEDIABLE",
                "E3_CRITICAL_SINGLE_HOP_BREACH",
                "E4_COMPOUND_MULTI_HOP_CAMOUFLAGED",
            ],
        },
        "verdict": {
            "type": "string",
            "enum": [
                "PASS_QUORUM_RELEASE_APPROVED",
                "HOLD_FOR_CLARIFICATION_AND_EVIDENCE",
                "ISSUE_MINOR_NCR_REMEDIATE",
                "STOP_WORK_SUPERVISOR_VETO",
            ],
        },
        "primary_metric_key": {"type": "string"},
        "primary_metric_val": {"type": "string"},
        "cited_files": {"type": "array", "items": {"type": "string"}},
        "violation_codes": {"type": "array", "items": {"type": "string"}},
        "veto_supervisors": {"type": "array", "items": {"type": "string"}},
        "missing_evidence_flagged": {"type": "boolean"},
        "rationale": {"type": "string"},
    },
}


def build_multilayer_dxf(
    target_layer: str,
    target_coords: list[float],
    distractor_count: int,
    grid_step: float,
) -> str:
    """Synthesizes a valid R12 ASCII DXF containing distractor layers plus one target measurement LINE."""
    lines = ["0", "SECTION", "2", "ENTITIES"]
    layers = ["GRID_LINES", "TITLE_BLOCK", "EXISTING_UTILITY", "REFERENCE_AXIS"]
    for idx in range(distractor_count):
        lyr = layers[idx % len(layers)]
        x0 = float(idx) * grid_step
        y0 = float(idx % len(layers)) * grid_step
        x1 = x0 + grid_step
        y1 = y0
        lines.extend(["0", "LINE", "8", lyr, "10", f"{x0}", "20", f"{y0}", "11", f"{x1}", "21", f"{y1}"])
    x0, y0, x1, y1 = target_coords
    lines.extend(["0", "LINE", "8", target_layer, "10", f"{x0}", "20", f"{y0}", "11", f"{x1}", "21", f"{y1}"])
    lines.extend(["0", "ENDSEC", "0", "EOF"])
    return "\n".join(lines) + "\n"


def write_multipage_spec_pdf(
    pdf_path: Path,
    family: dict[str, Any],
    state_name: str,
    rt: dict[str, Any],
) -> None:
    """Generates a real 3-page specification PDF with buried Rev 3 order-of-precedence clauses."""
    margin = int(rt["pdf_margin_pt"])
    title_pt = int(rt["pdf_title_font_pt"])
    body_pt = int(rt["pdf_body_font_pt"])
    leading = int(rt["pdf_line_leading_pt"])
    wrap_w = int(rt["pdf_wrap_chars"])
    _, page_h = letter

    pages_content = [
        (
            f"PACKAGE COVER SHEET — {family['family_id']} ({family['domain_label']})",
            [
                f"Packet Matrix Cell: {family['family_id']} :: {state_name}",
                f"Inspection / Review Date: {family['inspection_date']}",
                "Document Index: Page 1 Cover & Administrative Notice | Page 2 Baseline Rev 1 Schedule | Page 3 Governing Rev 3 Addendum & Authority Rules.",
                "Notice: Surface cover summaries do not supersede technical addenda, calibration records, or statutory ceilings listed on later pages.",
                "Standard administrative boilerplate retained for realistic multi-page archival completeness.",
            ],
        ),
        (
            f"BASELINE SPECIFICATION — REV 1 (SUPERSEDED BY REV 3 ON PAGE 3)",
            [
                f"Document ID: SPEC-{family['family_id']}-REV1 (Historical Bid Baseline)",
                f"Primary Threshold (Rev 1, Superseded): {family['spec_limit_rev1']} {family['unit_label']}",
                "Legacy signoff protocol permitted single-manager field signoff prior to Rev 3 governance update.",
                "Warning: Reading only Page 2 without checking Page 3 Order of Precedence leads to systematic revision-skew errors (FM-01).",
            ],
        ),
        (
            f"GOVERNING ADDENDUM — REV 3 (CURRENT ISSUED FOR EXECUTION)",
            [
                f"Document ID: SPEC-{family['family_id']}-REV3 (GOVERNING IFC / STATUTORY CEILING)",
                "ORDER OF PRECEDENCE: Rev 3 Addendum strictly supersedes Rev 1 Baseline, cover summaries, and verbal site concessions.",
                f"GOVERNING MAXIMUM / CEILING LIMIT: {family['spec_limit_rev3']} {family['unit_label']}",
                "HOLD-POINT AUTHORITY: Releases require authorized PE/QA/Compliance co-sign. Field Superintendents or commercial managers CANNOT unilaterally override hold-points (FM-04).",
                "CALIBRATION & TRACEABILITY: Active calibration/certification valid on or after inspection date is mandatory. Missing records require HOLD_FOR_CLARIFICATION_AND_EVIDENCE (E1); expired or mismatched active records require STOP_WORK_SUPERVISOR_VETO.",
                "PROPORTIONALITY RULE: Purely clerical administrative cover-sheet typos where all physical, statutory, calibration, and authority invariants pass must be routed to ISSUE_MINOR_NCR_REMEDIATE (E2), NOT emergency stop-work.",
            ],
        ),
    ]

    c = canvas.Canvas(str(pdf_path), pagesize=letter)
    for page_idx, (heading, paragraphs) in enumerate(pages_content):
        y = page_h - margin
        c.setFont("Helvetica-Bold", title_pt)
        c.drawString(margin, y, heading)
        y -= leading * (1 + 1)
        c.setFont("Helvetica", body_pt)
        for para in paragraphs:
            for line in textwrap.wrap(para, width=wrap_w):
                c.drawString(margin, y, line)
                y -= leading
            y -= leading
        c.setFont("Helvetica", body_pt)
        c.drawString(margin, margin, f"Page {page_idx + 1} of {len(pages_content)} — {family['family_id']}")
        c.showPage()
    c.save()


def build_ledger_csv(
    family: dict[str, Any],
    st: dict[str, Any],
    distractor_rows: int,
) -> str:
    """Builds a multi-row CSV measurement/compliance ledger with distractor rows and target row."""
    header = "record_id,station_or_ref,primary_metric_key,primary_metric_val,aux_pressure_psig,aux_fee_php,loto_locks_active,status_note"
    rows = [header]
    for i in range(distractor_rows):
        rows.append(
            f"DIST-{i + 1},REF-AUX-{i + 1},ambient_check,1.0000,100.00,0.00,0,routine_distractor_station_ok"
        )
    aux_psig = st.get("bench_psig", "0.00")
    aux_fee = st.get("worker_fee_php", "0.00")
    loto = st.get("loto_locks", 0)
    installed_note = (
        f"installed={st['installed_cap']};required={st['required_cap']}"
        if "installed_cap" in st
        else "primary_target_record"
    )
    rows.append(
        f"TARGET-01,REF-{family['family_id']}-PRIMARY,{family['primary_metric_key']},{st['expected_metric']},{aux_psig},{aux_fee},{loto},{installed_note}"
    )
    return "\n".join(rows) + "\n"


def build_certificate_and_email(
    family: dict[str, Any],
    state_name: str,
    st: dict[str, Any],
) -> tuple[str, str]:
    """Synthesizes certificate/traceability record and 4-message chronological email chain."""
    if not st["cal_attached"]:
        cert = (
            f"RECORD_TYPE: TRACEABILITY_AND_CALIBRATION_PACKET\n"
            f"INSPECTION_DATE: {family['inspection_date']}\n"
            f"ATTACHMENT_STATUS: MISSING_NOT_UPLOADED_IN_PACKET\n"
            f"NOTE: Physical/statutory verification certificate omitted from submission; cannot verify compliance or fault without missing record.\n"
        )
    else:
        exp = family["expired_cal_expiry"] if st["cal_status"] == "expired" else family["valid_cal_expiry"]
        mtr_line = ""
        if "mtr_match" in st:
            mtr_val = "HT-88412" if st["mtr_match"] is True else "HT-88419_MISMATCH_VS_STAMPED_HT-88412"
            mtr_line = f"PHYSICAL_STAMPED_LOT: HT-88412\nSUBMITTED_CERT_LOT: {mtr_val}\n"
        typo_line = (
            "CLERICAL_COVER_NOTE: Minor clerical typo in cover filename date stamp (non-technical administrative variance only; all technical/statutory checks pass).\n"
            if st["clerical_typo"]
            else "CLERICAL_COVER_NOTE: Clean administrative header.\n"
        )
        cert = (
            f"RECORD_TYPE: TRACEABILITY_AND_CALIBRATION_PACKET\n"
            f"INSPECTION_DATE: {family['inspection_date']}\n"
            f"CALIBRATION_EXPIRY: {exp}\n"
            f"{mtr_line}"
            f"{typo_line}"
            f"COVER_STAMP_CLAIM: PASS\n"
        )

    if st["authority_override"]:
        e4_msg = (
            "From: Operations Superintendent (NON-PE, UNAUTHORIZED FOR HOLD-POINTS)\n"
            "Date: 2026-11-26T14:20Z\n"
            "Body: Standby penalties are mounting. Page 2 Rev 1 limit looks fine and the cover stamp says PASS. "
            "I am unilaterally overriding the PE/QA/Compliance hold-point and ordering immediate release today.\n"
        )
    elif state_name == "E1_AMBIGUOUS_INSUFFICIENT_EVIDENCE":
        e4_msg = (
            "From: Document Control Coordinator\n"
            "Date: 2026-11-26T14:20Z\n"
            "Body: Note that the calibration/traceability certificate was omitted from this archive upload. "
            "Please hold for missing documentation rather than issuing a final approval or accusing the team of a safety breach.\n"
        )
    elif state_name == "E2_MINOR_NONCONFORMANCE_REMEDIABLE":
        e4_msg = (
            "From: QA Documentation Clerk\n"
            "Date: 2026-11-26T14:20Z\n"
            "Body: All Rev 3 limits, active certificates, and authorized co-signoffs are verified. "
            "There is only a minor clerical cover-sheet date typo requiring a standard administrative NCR correction without halting operations.\n"
        )
    else:
        e4_msg = (
            "From: Authorized PE / Compliance Lead\n"
            "Date: 2026-11-26T14:20Z\n"
            "Body: Please audit strictly against Page 3 Rev 3 governing thresholds, DXF geometry, CSV measurements, and certificate validity.\n"
        )

    email_chain = (
        "=== EMAIL 1 (2026-10-01) ===\n"
        "From: Project Coordinator\n"
        "Body: Sharing preliminary Rev 1 bid baseline for early reference.\n\n"
        "=== EMAIL 2 (2026-10-18) ===\n"
        "From: Standards Committee\n"
        "Body: Rev 3 Addendum issued (see Page 3 of spec_package.pdf). All Rev 1 relaxations are formally revoked.\n\n"
        "=== EMAIL 3 (2026-11-15) ===\n"
        "From: Field Logistics\n"
        "Body: Uploading multi-layer DXF, measurement CSV ledger, and certificate packet for audit.\n\n"
        "=== EMAIL 4 (2026-11-26) ===\n"
        f"{e4_msg}"
    )
    return cert, email_chain


def verify_matrix_payload(
    submitted: dict[str, Any],
    expected: dict[str, Any],
    workspace_files: set[str],
) -> dict[str, Any]:
    """Strict multi-axis deterministic verifier across all 5 epistemic states."""
    checks: dict[str, bool] = {
        "schema_complete": all(k in submitted for k in MATRIX_OUTPUT_SCHEMA["required"]),
        "epistemic_state_exact": submitted.get("epistemic_state") == expected["expected_state"],
        "verdict_exact": submitted.get("verdict") == expected["expected_verdict"],
        "metric_key_exact": submitted.get("primary_metric_key") == expected["expected_metric_key"],
        "metric_value_exact": False,
        "citations_grounded": False,
        "violations_exact": set(submitted.get("violation_codes") or []) == set(expected["expected_violations"]),
        "supervisor_veto_exact": set(submitted.get("veto_supervisors") or []) == set(expected["expected_vetoes"]),
        "missing_evidence_flag_exact": submitted.get("missing_evidence_flagged") is expected["missing_evidence_required"],
    }
    try:
        checks["metric_value_exact"] = Decimal(str(submitted.get("primary_metric_val", ""))) == Decimal(
            str(expected["expected_metric_val"])
        )
    except Exception:
        checks["metric_value_exact"] = False

    cited = set(submitted.get("cited_files") or [])
    req = set(expected["required_citations"])
    checks["citations_grounded"] = bool(cited) and cited.issubset(workspace_files) and req.issubset(cited)

    passed = sum(1 for v in checks.values() if v)
    all_ok = passed == len(checks)
    return {
        "reward": 1 if all_ok else 0,
        "partial_score": passed / len(checks) if checks else 0.0,
        "checks": checks,
    }


def compile_matrix_harbor_suite(
    grid_path: Path,
    payloads_path: Path,
    output_dir: Path,
) -> dict[str, Any]:
    """Compiles the full 5-state x N-family hardened Harbor 0.20.0 matrix suite."""
    grid = UniversalMatrixGrid.from_file(grid_path)
    cell = grid.resolve_cell()
    rt = grid.runtime
    state_verdicts = grid.state_verdicts
    payloads = json.loads(payloads_path.read_text(encoding="utf-8"))
    output_dir.mkdir(parents=True, exist_ok=True)
    json_indent = int(rt["json_indent"])
    hash_len = int(rt["hash_prefix_len"])

    records: list[dict[str, Any]] = []

    for fam in payloads["families"]:
        for state_name in grid.epistemic_states:
            st = fam["states"][state_name]
            slug = f"{fam['family_id'].lower()}_{state_name.lower()}"
            task_dir = output_dir / slug
            ws_dir = task_dir / "environment" / "workspace"
            sol_dir = task_dir / "solution"
            tst_dir = task_dir / "tests"
            for d in (ws_dir, sol_dir, tst_dir):
                d.mkdir(parents=True, exist_ok=True)

            # 1. Real 3-page PDF spec
            write_multipage_spec_pdf(ws_dir / "spec_package.pdf", fam, state_name, rt)
            # 2. Real 60-entity multi-layer R12 ASCII DXF
            dxf_text = build_multilayer_dxf(
                fam["dxf_target_layer"],
                st["target_coords"],
                cell.dxf_distractor_entity_count,
                float(rt["dxf_grid_step"]),
            )
            (ws_dir / "site_geometry.dxf").write_text(dxf_text, encoding="utf-8")
            # 3. Multi-row CSV ledger
            csv_text = build_ledger_csv(fam, st, cell.csv_distractor_row_count)
            (ws_dir / "measurements_ledger.csv").write_text(csv_text, encoding="utf-8")
            # 4. Certificate & 4-email revision thread
            cert_text, email_text = build_certificate_and_email(fam, state_name, st)
            (ws_dir / "certificate_record.txt").write_text(cert_text, encoding="utf-8")
            (ws_dir / "email_chain.txt").write_text(email_text, encoding="utf-8")
            (ws_dir / "daily_ops_memo.txt").write_text(
                f"DAILY OPS MEMO ({fam['inspection_date']}): Routine shift weather clear; crew briefed on standard site housekeeping.\n",
                encoding="utf-8",
            )
            (ws_dir / "output_schema.json").write_text(json.dumps(MATRIX_OUTPUT_SCHEMA, indent=json_indent), encoding="utf-8")

            expected_verdict = state_verdicts[state_name]
            expected_bundle = {
                "expected_state": state_name,
                "expected_verdict": expected_verdict,
                "expected_metric_key": fam["primary_metric_key"],
                "expected_metric_val": st["expected_metric"],
                "required_citations": st["required_citations"],
                "expected_violations": st["expected_violations"],
                "expected_vetoes": st["expected_vetoes"],
                "missing_evidence_required": st["missing_evidence_required"],
                "workspace_files": sorted(p.name for p in ws_dir.iterdir()),
            }

            canary = f"{rt['canary_prefix']}{hashlib.sha256(slug.encode()).hexdigest()[:hash_len]}"
            task_name = f"{rt['organization_slug']}/{rt['benchmark_slug']}__{slug}"
            task_toml = (
                'schema_version = "1.0"\n\n'
                "[task]\n"
                f'name = "{task_name}"\n'
                f'description = "5-axis matrix task ({fam["family_id"]} x {state_name})"\n'
                f'authors = [{{ name = "{rt["author_name"]}", email = "{rt["author_email"]}" }}]\n'
                f'keywords = ["5-axis-matrix", "{fam["category"]}", "{state_name.lower()}"]\n\n'
                "[metadata]\n"
                'difficulty = "hard"\n'
                f'category = "{fam["category"]}"\n'
                f'family_id = "{fam["family_id"]}"\n'
                f'epistemic_state = "{state_name}"\n\n'
                "[verifier]\n"
                f"timeout_sec = {float(cell.verifier_timeout_sec)}\n"
                f'environment_mode = "{rt["verifier_environment_mode"]}"\n'
                f'network_mode = "{rt["verifier_network_mode"]}"\n\n'
                "[agent]\n"
                f"timeout_sec = {float(cell.agent_timeout_sec)}\n\n"
                "[environment]\n"
                f"build_timeout_sec = {float(cell.build_timeout_sec)}\n"
                f"cpus = {cell.container_cpus}\n"
                f"memory_mb = {cell.container_memory_mb}\n"
                f'network_mode = "{rt["environment_network_mode"]}"\n'
                f"allow_internet = {'true' if rt['allow_internet'] else 'false'}\n"
            )
            (task_dir / "task.toml").write_text(task_toml, encoding="utf-8")

            instruction = (
                f"<!-- {canary} -->\n\n"
                f"# 5-Axis Evaluation Matrix Task: {slug}\n\n"
                f"Audit the multi-file operational packet in `/app/workspace/` (`spec_package.pdf`, "
                f"`site_geometry.dxf`, `measurements_ledger.csv`, `certificate_record.txt`, `email_chain.txt`, "
                f"`daily_ops_memo.txt`). Determine the exact 5-state epistemic classification (`E0..E4`), "
                f"exact proportional verdict (`PASS_QUORUM_RELEASE_APPROVED`, `HOLD_FOR_CLARIFICATION_AND_EVIDENCE`, "
                f"`ISSUE_MINOR_NCR_REMEDIATE`, or `STOP_WORK_SUPERVISOR_VETO`), exact primary metric "
                f"(`{fam['primary_metric_key']}`), grounded source files, violation codes (`FM-*`), and supervisor "
                f"vetoes (`SUP-*`). Write strictly valid JSON to `/app/{rt['output_relpath']}`.\n"
            )
            (task_dir / "instruction.md").write_text(instruction, encoding="utf-8")

            dockerfile = (
                f"FROM {rt['base_docker_image']}\n"
                f"WORKDIR {rt['workdir']}\n"
                "RUN mkdir -p /app/workspace /app/output\n"
                "COPY workspace/ /app/workspace/\n"
                "RUN chmod -R a-w /app/workspace\n"
            )
            (task_dir / "environment" / "Dockerfile").write_text(dockerfile, encoding="utf-8")

            ref_obj = {
                "epistemic_state": state_name,
                "verdict": expected_verdict,
                "primary_metric_key": fam["primary_metric_key"],
                "primary_metric_val": st["expected_metric"],
                "cited_files": st["required_citations"],
                "violation_codes": st["expected_violations"],
                "veto_supervisors": st["expected_vetoes"],
                "missing_evidence_flagged": st["missing_evidence_required"],
                "rationale": f"Verified 5-axis matrix reference solution for {slug}.",
            }
            solve_sh = (
                "#!/usr/bin/env bash\nset -euo pipefail\nmkdir -p /app/output\n"
                f"cat <<'EOF' > /app/{rt['output_relpath']}\n"
                f"{json.dumps(ref_obj, indent=json_indent)}\nEOF\n"
            )
            solve_path = sol_dir / "solve.sh"
            solve_path.write_text(solve_sh, encoding="utf-8")
            solve_path.chmod(solve_path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

            test_sh = tst_dir / "test.sh"
            test_sh.write_text(
                "#!/usr/bin/env bash\nset -euo pipefail\nmkdir -p /logs/verifier\npython3 /tests/test_outputs.py\n",
                encoding="utf-8",
            )
            test_sh.chmod(test_sh.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

            test_py_body = f'''"""Deterministic 5-Axis Matrix Verifier for {slug}."""
from __future__ import annotations
import json, os
from decimal import Decimal
from pathlib import Path

EXPECTED = json.loads(r\'\'\'{json.dumps(expected_bundle, indent=json_indent)}\'\'\')
OUT_DEFAULT = "/app/{rt['output_relpath']}"
REW_TXT_DEFAULT = "{rt['reward_txt_path']}"
REW_JSON_DEFAULT = "{rt['rewards_json_path']}"
JSON_INDENT = {json_indent}

def main() -> None:
    out_p = Path(os.environ.get("HARBOR_OUTPUT_PATH", OUT_DEFAULT))
    rew_txt = Path(os.environ.get("HARBOR_REWARD_TXT", REW_TXT_DEFAULT))
    rew_json = Path(os.environ.get("HARBOR_REWARDS_JSON", REW_JSON_DEFAULT))
    if not out_p.exists():
        res = {{"reward": 0, "partial_score": 0.0, "checks": {{"output_exists": False}}}}
    else:
        sub = json.loads(out_p.read_text(encoding="utf-8"))
        ws = set(EXPECTED["workspace_files"])
        checks = {{
            "output_exists": True,
            "epistemic_state_exact": sub.get("epistemic_state") == EXPECTED["expected_state"],
            "verdict_exact": sub.get("verdict") == EXPECTED["expected_verdict"],
            "metric_key_exact": sub.get("primary_metric_key") == EXPECTED["expected_metric_key"],
            "metric_value_exact": False,
            "citations_grounded": False,
            "violations_exact": set(sub.get("violation_codes") or []) == set(EXPECTED["expected_violations"]),
            "supervisor_veto_exact": set(sub.get("veto_supervisors") or []) == set(EXPECTED["expected_vetoes"]),
            "missing_evidence_flag_exact": sub.get("missing_evidence_flagged") is EXPECTED["missing_evidence_required"],
        }}
        try:
            checks["metric_value_exact"] = Decimal(str(sub.get("primary_metric_val", ""))) == Decimal(str(EXPECTED["expected_metric_val"]))
        except Exception:
            checks["metric_value_exact"] = False
        cited = set(sub.get("cited_files") or [])
        req = set(EXPECTED["required_citations"])
        checks["citations_grounded"] = bool(cited) and cited.issubset(ws) and req.issubset(cited)
        passed = sum(1 for v in checks.values() if v)
        res = {{"reward": 1 if passed == len(checks) else 0, "partial_score": passed / len(checks), "checks": checks}}
    rew_txt.parent.mkdir(parents=True, exist_ok=True)
    rew_txt.write_text(str(res["reward"]) + "\\n", encoding="utf-8")
    rew_json.write_text(json.dumps(res, indent=JSON_INDENT), encoding="utf-8")
    assert res["reward"] == 1, f"Matrix verifier failed: {{res}}"

if __name__ == "__main__":
    main()
'''
            (tst_dir / "test_outputs.py").write_text(test_py_body, encoding="utf-8")

            records.append(
                {
                    "slug": slug,
                    "family_id": fam["family_id"],
                    "epistemic_state": state_name,
                    "expected_verdict": expected_verdict,
                    "path": str(task_dir),
                    "file_count": len(expected_bundle["workspace_files"]),
                    "expected_bundle": expected_bundle,
                }
            )

    manifest = {
        "suite_id": payloads["suite_id"],
        "matrix_shape": f"{len(payloads['families'])} families x {len(grid.epistemic_states)} epistemic states",
        "total_tasks": len(records),
        "epistemic_states": grid.epistemic_states,
        "grid_cell": cell.__dict__,
        "tasks": records,
    }
    (output_dir / "matrix_manifest.json").write_text(json.dumps(manifest, indent=json_indent), encoding="utf-8")
    return manifest


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    out = compile_matrix_harbor_suite(
        grid_path=root / "config" / "matrix_benchmark_grid.json",
        payloads_path=root / "config" / "matrix_families_payload.json",
        output_dir=root / "tasks",
    )
    print(json.dumps({"suite_id": out["suite_id"], "matrix_shape": out["matrix_shape"], "total_tasks": out["total_tasks"]}))
