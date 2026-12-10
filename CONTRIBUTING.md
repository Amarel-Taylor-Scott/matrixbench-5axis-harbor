# Contributing to `matrixbench-5axis-harbor`

Thank you for contributing to `matrixbench-5axis-harbor`. All contributions are reviewed for factual accuracy, reproducibility, zero personally identifiable information (PII), and clean continuous-integration checks.

## Scope

Contributions are welcome for new counterfactual domain families, verifier checks, adapter bindings, and reproducibility tooling.

## Local Setup & Verification

Before opening a pull request, run the local verification commands cleanly:

```bash
python3 matrix_engine/src/matrix_cli.py compile
python3 matrix_engine/src/matrix_cli.py verify
pytest -v matrix_engine/tests/test_matrix_benchmark_gates.py
pytest -v synthetic_forge/tests/test_synthetic_forge_gates.py
```

## Pull Request Standards

1. Keep diffs minimal and focused on one logical change per pull request.
2. Do not introduce hardcoded operational magic literals where declarative configuration grids govern thresholds or rules.
3. Keep all public prose in clear standard technical English (avoid promotional adjectives and em dashes).
4. Confirm zero personal data, zero API keys, and zero sealed private holdout paths appear anywhere in the diff.
5. Reference any related issue number or technical report (`TR 2026-01` through `TR 2026-05`) in the PR summary.

## Contact

For benchmark co-design, dataset errata, or research collaboration, contact **Taylor Amarel** at `taylor@teleionlabs.com`.
