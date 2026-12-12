"""Check the model-facing view and the actual deployed verifier."""
import re
import runpy
import shutil
import subprocess
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "adapters"))
from replay_controls import replay, reference, grade_candidate_submission


def test_native_control_rewards():
    assert replay() == {"tasks": 30, "reference": 30, "empty": 0}


def test_visibility_and_fail_closed_scoring():
    tasks = sorted((ROOT / "harbor_tasks_public_30").glob("packet-*"))
    assert len(tasks) == 30
    for path in tasks:
        assert re.fullmatch("packet-[0-9a-f]{32}",path.name)
        assert "Packet Matrix Cell" not in (path / "instruction.md").read_text()
        assert not re.search(r"FAM\d+_E\d", (path / "task.toml").read_text(), re.I)
        if shutil.which("pdftotext"):
            pdf = next((path / "environment/workspace").glob("*.pdf"))
            cover = subprocess.check_output(["pdftotext", str(pdf), "-"],text=True)
            assert "Packet Matrix Cell" not in cover and not re.search(r"FAM\d+_E\d", cover, re.I)
        verifier = runpy.run_path(str(path / "tests/test_outputs.py"))
        answer = reference(path)
        expected = verifier["EXPECTED"]
        files = set(expected["workspace_files"])
        def score(candidate):
            return verifier["verify_matrix_payload"](candidate,expected,files)["reward"]
        assert score(answer) == 1
        assert verifier["parse_submission"]('{"verdict":"ok","verdict":"ok"}') == {}
        for change in ({"rationale":" "},{"cited_files":[{}]}, {"cited_files":answer["cited_files"]*2},
                       {"violation_codes":None},{"missing_evidence_flagged":1},{"extra":"field"},
                       {"primary_metric_val":"NaN"}):
            assert score({**answer,**change}) == 0
        if set(answer["cited_files"]) != files:
            assert score({**answer,"cited_files":list(files)}) == 0
        assert score({k:v for k,v in answer.items() if k!="rationale"}) == 0
    with pytest.raises(ValueError):
        grade_candidate_submission(tasks[0], {}, "../bad")


def test_replay_saved_outputs_with_packaged_grader():
    from replay_answers import replay_saved
    totals = [row for row in replay_saved() if row["family"] == "all"]
    assert totals and all(row["strict_pass"] == row["lost_pass_after_removing_source"] for row in totals)
    assert any(row["unwrapped_verdict"] != row["strict_verdict"] for row in totals)


def test_reference_line_probe():
    from span_controls import inspect, unique_support
    control = inspect()
    summary = control["totals"]
    assert summary["strict"] == summary["no_line"] == summary["generic_reason"] > 0
    assert summary["no_name"] == 0
    reference = {"file":"record.txt", "line":"Value X"}
    files = {"record.txt":"Value X\nValue Y", "other.txt":"Value X"}
    assert unique_support(files, reference, reference)
    for evidence in (None, {}, dict(reference, line="Value Y"), dict(reference, file="other.txt")):
        assert not unique_support(files, reference, evidence)
