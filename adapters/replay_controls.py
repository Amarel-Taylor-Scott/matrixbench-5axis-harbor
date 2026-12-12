"""Replay the public reference and empty controls. This never starts a model or container."""
import json
from pathlib import Path
from eval_harness_adapters import discover_matrix_tasks, grade_candidate_submission

ROOT = Path(__file__).resolve().parents[1]


def reference(task):
    code = (task / "solution/solve.sh").read_text()
    return json.loads(code[code.index("{"):code.rindex("}") + 1])


def replay():
    tasks = discover_matrix_tasks(ROOT / "harbor_tasks_public_30")
    if not tasks:
        raise RuntimeError("Missing task set")
    totals = {"tasks": len(tasks), "reference": 0, "empty": 0}
    for row in tasks:
        path = Path(row["task_dir"])
        for label, candidate in (("reference", reference(path)), ("empty", {})):
            totals[label] += grade_candidate_submission(path, candidate, "matrix_verdict.json")["reward"]
    if totals["reference"] != totals["tasks"] or totals["empty"]:
        raise RuntimeError(totals)
    return totals


if __name__ == "__main__":
    print(json.dumps(replay()))
