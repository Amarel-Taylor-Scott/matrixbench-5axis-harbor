"""Automated CI gates for the 5-Axis Matrix Harbor 0.20.0 Benchmark Suite."""
from __future__ import annotations

import ast
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from universal_matrix_engine import (  # noqa: E402
    UniversalMatrixGrid,
    compile_matrix_harbor_suite,
    verify_matrix_payload,
)

HARBOR_PYTHON = os.environ.get("HARBOR_PYTHON", sys.executable)
ALLOWED_IDENTITIES = {0, 1, -1, 0.0, 1.0}


def test_compile_30_matrix_tasks_and_harbor_validation(tmp_path) -> None:
    manifest = compile_matrix_harbor_suite(
        grid_path=ROOT / "config" / "matrix_benchmark_grid.json",
        payloads_path=ROOT / "config" / "matrix_families_payload.json",
        output_dir=tmp_path / "tasks",
    )
    assert manifest["total_tasks"] == 30

    # Verify every task has real 3-page PDF and 59+ LINE DXF entities and zero PII
    grid = UniversalMatrixGrid.from_file(ROOT / "config" / "matrix_benchmark_grid.json")
    cell = grid.resolve_cell()
    for t in manifest["tasks"]:
        ws = Path(t["path"]) / "environment" / "workspace"
        pdf_info = subprocess.check_output(["pdfinfo", str(ws / "spec_package.pdf")], text=True)
        mp = re.search(r"Pages:\s+(\d+)", pdf_info)
        assert mp and int(mp.group(1)) >= cell.pdf_page_count_min
        dxf_txt = (ws / "site_geometry.dxf").read_text(encoding="utf-8")
        assert dxf_txt.count("\nLINE\n") == cell.dxf_distractor_entity_count + 1
        for txt_file in ws.glob("*.txt"):
            content = txt_file.read_text(encoding="utf-8")
            for pat in grid.pii_patterns:
                assert not re.search(pat, content), f"PII pattern {pat} in {txt_file}"

    # Native Harbor 0.20.0 validation across all 30 tasks
    check_code = (
        "import sys; from pathlib import Path; "
        "from harbor.models.task.task import Task; "
        "loaded = [Task(Path(p)) for p in sys.argv[1:]]; "
        "print('HARBOR_MATRIX_OK', len(loaded))"
    )
    r = subprocess.run([HARBOR_PYTHON, "-c", check_code, *[t["path"] for t in manifest["tasks"]]], capture_output=True, text=True)
    assert r.returncode == 0, f"Harbor 0.20.0 validation failed:\n{r.stderr}"
    assert "HARBOR_MATRIX_OK 30" in r.stdout


def test_noop_zero_constant_baselines_fail_and_reference_100() -> None:
    manifest = json.loads((ROOT / "tasks" / "matrix_manifest.json").read_text(encoding="utf-8"))
    noop_ok = 0
    ref_ok = 0
    for t in manifest["tasks"]:
        exp = t["expected_bundle"]
        ws_files = set(exp["workspace_files"])
        noop_ok += verify_matrix_payload({}, exp, ws_files)["reward"]

        # Run actual Harbor test_outputs.py against solution/solve.sh output
        tdir = ROOT / "tasks" / t["slug"]
        solve_text = (tdir / "solution" / "solve.sh").read_text(encoding="utf-8")
        ref_body = solve_text.split("<<'EOF' > /app/output/matrix_verdict.json\n", 1)[1].rsplit("\nEOF", 1)[0]
        with tempfile.TemporaryDirectory() as td:
            out_p = Path(td) / "matrix_verdict.json"
            rew_t = Path(td) / "reward.txt"
            rew_j = Path(td) / "rewards.json"
            out_p.write_text(ref_body, encoding="utf-8")
            env = dict(os.environ)
            env["HARBOR_OUTPUT_PATH"] = str(out_p)
            env["HARBOR_REWARD_TXT"] = str(rew_t)
            env["HARBOR_REWARDS_JSON"] = str(rew_j)
            r = subprocess.run([sys.executable, str(tdir / "tests" / "test_outputs.py")], env=env, capture_output=True, text=True)
            assert r.returncode == 0, f"Reference failed on {t['slug']}: {r.stderr}"
            assert rew_t.read_text(encoding="utf-8").strip() == "1"
            ref_ok += 1

    assert noop_ok == 0
    assert ref_ok == 30


def test_zero_hardcoded_values_ast_gate() -> None:
    violations: list[tuple[str, int, object]] = []
    for py_file in SRC.glob("*.py"):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                if node.value not in ALLOWED_IDENTITIES:
                    violations.append((py_file.name, getattr(node, "lineno", 0), node.value))
    assert not violations, f"ZeroHardcodedValuesAstGate failed: {violations}"


def test_domain_agnostic_naming_gate() -> None:
    grid_spec = json.loads((ROOT / "config" / "matrix_benchmark_grid.json").read_text(encoding="utf-8"))
    blocklist = [b.lower() for b in grid_spec["domain_coupled_symbol_blocklist"]]
    violations: list[str] = []
    for py_file in SRC.glob("*.py"):
        if any(b in py_file.name.lower() for b in blocklist):
            violations.append(f"filename:{py_file.name}")
        tree = ast.parse(py_file.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if any(b in node.name.lower() for b in blocklist):
                    violations.append(f"symbol:{py_file.name}:{node.name}")
    assert not violations, f"DomainAgnosticNamingGate failed: {violations}"
