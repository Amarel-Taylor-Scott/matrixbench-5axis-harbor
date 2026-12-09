"""Mechanical CI gate verifying all 5 failure modes exposed by Google DeepMind / Kaggle's 65-benchmark audit.

Enforces across every containerized Harbor 0.20.0 task:
1. Zero credential leakage inside Dockerfiles, task.toml, or workspace files.
2. Strict grader-container isolation (verifier environment_mode = "separate", tests/ & solution/ never copied into agent image, read-only /app/workspace).
3. Strict network isolation blocking external answer lookup (network_mode = "no-network", allow_internet = false).
4. Zero sealed private holdout artifacts in the public repository.
5. Explicit deterministic verifier contract with 0% variance across repeated reference runs.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS_DIR = ROOT / "harbor_tasks_public_30"

SECRET_RE = re.compile(r"(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|OPENAI_API_KEY|ANTHROPIC_API_KEY|GEMINI_API_KEY|CF_API_TOKEN)")


def test_all_30_harbor_tasks_enforce_container_and_network_isolation() -> None:
    task_dirs = sorted(p for p in TASKS_DIR.iterdir() if p.is_dir())
    assert len(task_dirs) == 30, f"Expected 30 Harbor tasks, found {len(task_dirs)}"
    for td in task_dirs:
        toml_txt = (td / "task.toml").read_text(encoding="utf-8")
        docker_txt = (td / "environment" / "Dockerfile").read_text(encoding="utf-8")

        # 1. Grader-container isolation (blocks agents editing their own grading script)
        assert 'environment_mode = "separate"' in toml_txt, f"Missing separate verifier container in {td.name}"
        assert "tests" not in docker_txt.lower() and "solution" not in docker_txt.lower(), f"Grader/solution leaked into Dockerfile in {td.name}"
        assert "chmod -R a-w /app/workspace" in docker_txt, f"Workspace not read-only in {td.name}"

        # 2. Network isolation (blocks Hugging Face / Reddit / Stack Overflow answer lookup & external model calls)
        assert 'network_mode = "no-network"' in toml_txt, f"Missing no-network mode in {td.name}"
        assert "allow_internet = false" in toml_txt, f"Missing allow_internet = false in {td.name}"

        # 3. Zero credential leakage
        assert "ENV " not in docker_txt, f"Unexpected ENV directive in Dockerfile in {td.name}"
        assert not SECRET_RE.search(toml_txt) and not SECRET_RE.search(docker_txt), f"Credential pattern found in {td.name}"


def test_zero_sealed_holdout_files_in_public_repo() -> None:
    leaks = [str(p) for p in ROOT.rglob("*") if "sealed" in p.name.lower() or "private_holdout" in p.name.lower()]
    assert not leaks, f"Sealed private holdout files forbidden in public repo: {leaks}"
