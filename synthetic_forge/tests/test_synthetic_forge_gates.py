"""Mechanical AST, Domain-Agnostic Naming, Anti-Overfitting & Expert Gates."""

from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from universal_anti_overfit_auditor import UniversalAntiOverfitAuditor  # noqa: E402
from universal_matrix_forge import UniversalGridConfig, UniversalMatrixForge  # noqa: E402
from universal_pacer_moe_router import DeterministicExpertBank  # noqa: E402

ALLOWED_NUMERIC_IDENTITIES = {0, 1, -1, 0.0, 1.0}


def _load_cfg() -> UniversalGridConfig:
    return UniversalGridConfig(
        ROOT / "config" / "synthetic_forge_grid.json",
        ROOT / "config" / "universal_domain_tracks_payload.json",
    )


def test_zero_hardcoded_values_ast_gate() -> None:
    violations: list[str] = []
    for py_path in sorted((ROOT / "src").glob("*.py")):
        tree = ast.parse(py_path.read_text(encoding="utf-8"), filename=str(py_path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                if node.value not in ALLOWED_NUMERIC_IDENTITIES:
                    violations.append(f"{py_path.name}:{node.lineno}={node.value}")
    assert not violations, f"Hardcoded numeric literals found: {violations}"


def test_domain_agnostic_naming_gate() -> None:
    cfg = _load_cfg()
    blocklist = [tok.lower() for tok in cfg.grid["domain_coupled_symbol_blocklist"]]
    violations: list[str] = []
    for py_path in sorted((ROOT / "src").glob("*.py")):
        fname = py_path.name.lower()
        for bad in blocklist:
            if bad in fname:
                violations.append(f"file:{py_path.name}:{bad}")
        tree = ast.parse(py_path.read_text(encoding="utf-8"), filename=str(py_path))
        for node in ast.walk(tree):
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                nm = node.name.lower()
                for bad in blocklist:
                    if bad in nm:
                        violations.append(f"{py_path.name}:{node.name}:{bad}")
    assert not violations, f"Domain-coupled names found: {violations}"


def test_forge_anti_overfitting_and_expert_gates(tmp_path) -> None:
    cfg = _load_cfg()
    for key in ("bulk_storage_dir", "sealed_holdout_dir", "telemetry_dir"):
        cfg.grid["runtime"][key] = str(tmp_path/key)
    manifest = UniversalMatrixForge(cfg).generate_all()
    assert manifest["total_records_forged"] >= 10000

    audit = UniversalAntiOverfitAuditor(cfg).run_audit()
    assert audit["disjoint_entity_leakage_count"] == 0, f"Leakage: {audit}"
    assert audit["pii_hits"] == 0, f"PII hits: {audit['pii_hits']}"
    assert audit["perturbation_invariance"]["invariance_failures"] == 0
    assert audit["gates"]["entropy_balance_verified"] is True
    assert audit["gates"]["shortcut_immunity_verified"] is True, (
        f"Shortcut attacker exceeded OOD cap: {audit['shortcut_attacker_tfidf']}"
    )
    assert audit["all_gates_passed"] is True, f"Audit failed: {audit}"

    # Verify deterministic micro-experts achieve 100% exact match across public + twin corpora
    bank = DeterministicExpertBank(cfg)
    bulk_dir = Path(cfg.runtime("bulk_storage_dir"))
    rows = pq.read_table(bulk_dir / "matrixbench_synthetic_public_v2.parquet").to_pylist()
    rows += pq.read_table(bulk_dir / "matrixbench_perturbation_twins_v2.parquet").to_pylist()
    mismatches = 0
    for row in rows:
        facts = json.loads(row["structured_facts_json"])
        out = bank.evaluate_record(facts)
        if (
            out["epistemic_state"] != row["epistemic_state"]
            or out["verdict"] != row["expected_verdict"]
            or out["violations"] != json.loads(row["expected_violations_json"])
            or out["vetoes"] != json.loads(row["expected_vetoes_json"])
        ):
            mismatches += 1
    assert mismatches == 0, f"Deterministic expert bank had {mismatches} mismatches out of {len(rows)}"


def test_views_omit_labels_and_status_and_require_observed_angles():
    from artifact_view import public_record, geometry_view, compare_orientation
    cfg = _load_cfg()
    row = dict(prompt_text="Compare the records", record_id="E3", expected_metric="9", rotation_error_deg=90)
    assert public_record(row)=={"prompt_text":"Compare the records"}
    a = '<svg viewBox="0 0 5 5"><text>pass</text><circle cx="2" cy="2" r="1" fill="#047857"/></svg>'
    b = a.replace("pass","fail").replace("#047857","#b91c1c")
    assert geometry_view(a,cfg)==geometry_view(b,cfg)
    assert compare_orientation(90,450,cfg)=="match"
    assert compare_orientation(90,0,cfg)=="mismatch"
    assert compare_orientation(None,0,cfg)=="unresolved"
