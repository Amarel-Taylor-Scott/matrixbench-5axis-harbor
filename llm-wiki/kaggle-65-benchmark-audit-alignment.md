# Alignment with Kaggle's 65-Benchmark Audit and MandateBench Standards

In October 2026, Google DeepMind's Kaggle Benchmarks team (led by Janie Gu) rebuilt and re-ran 65 industry benchmarks trace-by-trace and documented five systemic failure modes that make public leaderboards unreliable. Alongside MandateBench (LinqAlpha / Suyeol Yun), Kaggle's roadmap emphasizes container isolation, neutral verification, reasoning-graph grading, counterfactual stress testing, and independent third-party auditability (such as Epoch AI).

## Direct mapping from Kaggle's 5 audit failure modes to MatrixBench v2 controls

| Kaggle 65-benchmark audit failure mode | Mechanical control enforced in MatrixBench v2 (Harbor 0.20.0) | CI verification proof |
|---|---|---|
| **1. Grader tampering** (agent shares container with grader and edits test script) | Native Harbor 0.20.0 `[verifier] environment_mode = "separate"`. Agent Dockerfile copies only `/app/workspace` with `chmod -R a-w /app/workspace` (read-only); `tests/` and `solution/` are never present in the agent image. | `tests/test_container_isolation_audit_gate.py` (30/30 tasks pass) |
| **2. Credential leakage** (agent discovers another model's API key inside container) | Zero `ENV` directives, API keys, or credentials inside any Dockerfile, `task.toml`, or workspace file. All inference passes externally through Kaggle's logged proxy. | `test_all_30_harbor_tasks_enforce_container_and_network_isolation` (0 credential hits) |
| **3. Answer lookup on Hugging Face / Reddit / Stack Overflow** | Native Harbor 0.20.0 `[environment] network_mode = "no-network"` and `[verifier] network_mode = "no-network"`, paired with `70%` offline-authored sealed private holdout tasks, `0/129` cross-split entity overlap, and `25.35%` TF-IDF shortcut accuracy overall (`42.8%` and `54.4%` on two of four tracks). | `NetworkMode.NO_NETWORK` parsed natively across 30/30 tasks; `0` sealed files in public repo |
| **4. Mismatched default reasoning effort** | Every evaluation receipt records explicit model ID, temperature (`0.0`), token/pass cap, reasoning-effort configuration, and exact prompt-serialization hash. | SHA-256 telemetry receipts in `telemetry/` |
| **5. Statistical variance up to ±20% & golden-answer blind spots** | Zero-variance deterministic verification (`0/30` no-action, `30/30` reference solver), 10-seed neural ablations with standard deviations, 9-check structured reasoning/citation/veto grading (the earlier `86.7 pp` verdict gap is withdrawn, because the packets showed the answer class), and built-in counterfactual stress testing via parallel `E0` through `E4` states plus 8 perturbation operators (`P0` through `P7`). | `matrix_30task_live_cloud_sweep_20261209.json`, `colab_t4_gpu_pacer_4arm_ablation_20261209.json` |

## Reasoning-graph and counterfactual what-if grading (MandateBench alignment)

Rather than grading a single final label, MatrixBench grades the audit work behind the decision:
1. **Multi-source reconciliation:** Agents must reconcile six conflicting workspace files (revision-tracked PDF specification, 59-entity CAD DXF geometry, 17-row CSV ledger with distractors, four-message email chain, certificate, and field memo).
2. **Grounded citation and supervisor-veto graph:** Every claim maps to exact workspace files, exact failure-primitive codes, and exact fail-closed supervisor review nodes (`app.teleionlabs.com/procedures-graph`).
3. **Counterfactual what-if stress tests:** Every domain family builds five parallel scenarios (`E0` compliant approval, `E1` missing evidence, `E2` minor clerical typo, `E3` single critical breach, `E4` hidden multi-document contradiction) plus eight perturbation variants (`0/20` ground-truth drift) to test whether the agent's decision changes appropriately when a single fact or assumption changes.

Back to [Index](index.md).
