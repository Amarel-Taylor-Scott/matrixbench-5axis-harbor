"""Thin Inspect AI & lm-evaluation-harness interoperability adapters for MatrixBench v2.

Allows Google DeepMind, UK AISI Inspect AI, and EleutherAI lm-evaluation-harness users
to load MatrixBench v2 public development Harbor 0.20.0 tasks without modifying the core
deterministic verifier contract. All scoring delegates to each task's tests/test_outputs.py.
"""
from __future__ import annotations

import json
import os
from tempfile import TemporaryDirectory
import subprocess
import sys
from pathlib import Path
from typing import Any


def discover_matrix_tasks(tasks_root: Path) -> list[dict[str, Any]]:
    """Return sorted task manifests discovered under a Harbor 0.20.0 tasks directory."""
    records: list[dict[str, Any]] = []
    if not tasks_root.exists():
        return records
    for task_dir in sorted(p for p in tasks_root.iterdir() if p.is_dir()):
        instruction = task_dir / "instruction.md"
        verifier = task_dir / "tests" / "test_outputs.py"
        if not (instruction.exists() and verifier.exists()):
            continue
        records.append(
            {
                "task_id": task_dir.name,
                "task_dir": str(task_dir),
                "instruction_text": instruction.read_text(encoding="utf-8"),
                "verifier_path": str(verifier),
            }
        )
    return records


def grade_candidate_submission(task_dir: Path, submission_payload: dict[str, Any], output_filename: str) -> dict[str, Any]:
    """Run a trusted, checked-out development verifier. Treat a missing reward as an error."""
    if output_filename != "matrix_verdict.json":
        raise ValueError("Expected matrix_verdict.json")
    task_dir = task_dir.resolve(strict=True)
    with TemporaryDirectory() as tmp:
        base = Path(tmp)
        output = base / output_filename
        output.write_text(json.dumps(submission_payload, allow_nan=False), encoding="utf-8")
        details = base / "details.json"
        reward = base / "reward.txt"
        proc = subprocess.run(
            [sys.executable, "-I", str(task_dir / "tests/test_outputs.py")],
            env={**os.environ, "HARBOR_OUTPUT_PATH": str(output),
                 "HARBOR_REWARD_TXT": str(reward), "HARBOR_REWARDS_JSON": str(details)},
            cwd=tmp, capture_output=True, text=True, check=True,
        )
        result = json.loads(details.read_text(encoding="utf-8"))
        if result["reward"] not in (0, 1) or str(result["reward"]) != reward.read_text().strip():
            raise ValueError("Inconsistent verifier result")
        return {"task_id": task_dir.name, "passed": bool(result["reward"]),
                "returncode": proc.returncode, "summary": result["checks"], **result}


def export_inspect_ai_dataset(tasks_root: Path) -> list[dict[str, Any]]:
    """Return Inspect AI Sample-compatible dicts (input, metadata, id) for public dev tasks."""
    return [
        {
            "id": item["task_id"],
            "input": item["instruction_text"],
            "metadata": {"task_dir": item["task_dir"], "verifier_path": item["verifier_path"]},
        }
        for item in discover_matrix_tasks(tasks_root)
    ]


def export_lm_eval_docs(tasks_root: Path) -> list[dict[str, Any]]:
    """Return EleutherAI lm-evaluation-harness doc dicts for public dev tasks."""
    return [
        {
            "doc_id": idx,
            "task_id": item["task_id"],
            "query": item["instruction_text"],
            "verifier_path": item["verifier_path"],
        }
        for idx, item in enumerate(discover_matrix_tasks(tasks_root))
    ]
