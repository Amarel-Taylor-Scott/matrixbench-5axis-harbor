# FieldOps-MatrixBench v2

[![Harbor 0.20.0](https://img.shields.io/badge/Harbor-0.20.0_Native-1b365d.svg)](https://www.kaggle.com/benchmarks/build)
[![License: MIT](https://img.shields.io/badge/Code-MIT-14532d.svg)](LICENSE)
[![Zero Hardcoded Values](https://img.shields.io/badge/AST_Gate-Zero_Magic_Literals-14532d.svg)](matrix_engine/tests/test_matrix_benchmark_gates.py)
[![Zero PII](https://img.shields.io/badge/Privacy-0_PII_Hits-14532d.svg)](BENCHMARK_DATASHEET_AND_EVAL_CONTRACT.md)

FieldOps-MatrixBench v2 is a containerized Harbor 0.20.0 benchmark suite and recursive verification harness (**PACER-MoE**: Profile, Adapt, Compute with deterministic micro-experts, and Evaluate or Re-profile) for multi-document physical engineering, cross-border labor compliance, and adversarial entity resolution.

Reviewer Portal (GitHub Pages): [https://amarel-taylor-scott.github.io/matrixbench-5axis-harbor/](https://amarel-taylor-scott.github.io/matrixbench-5axis-harbor/) · Live Interactive Explorer: [https://app.teleionlabs.com/matrixbench](https://app.teleionlabs.com/matrixbench) · Ranked PI Portfolio Hub: [https://amarel-taylor-scott.github.io/](https://amarel-taylor-scott.github.io/)

## Why a five-outcome matrix instead of binary pass or fail

Binary pass or fail benchmarks reward agents for guessing "violation" on every task and leave false alarms, abstention errors, and over-escalation unmeasured. Every domain family in MatrixBench builds five parallel scenarios inside realistic six-file Harbor 0.20.0 workspaces (a three-page revision-tracked PDF specification, a 59-entity ASCII DXF CAD drawing, a 17-row inspection or financial CSV ledger, a four-message email thread, a calibration or statutory certificate, and a daily operations memo):

| Outcome state | Plain-English description | Required agent decision | Failure mode caught |
|---|---|---|---|
| `E0` | Approved and compliant | Approve work | False alarms on clean files or innocent co-tenant addresses |
| `E1` | Insufficient evidence | Hold work and request missing proof | Confident guessing when a cited certificate or ID is missing |
| `E2` | Minor clerical error | Approve engineering safety, log clerical fix | Emergency shutdowns over administrative typos |
| `E3` | Single critical violation | Issue stop-work veto | Missed geometric, safety, or statutory breach |
| `E4` | Hidden multi-document violation | Issue compound stop-work veto | Contradictions split across two or more routine files |

## Verified empirical results (December 8 to 9, 2026)

### 1. Frontier cloud models on 30 containerized Harbor 0.20.0 tasks

Ninety live evaluations on Cloudflare Workers AI across six zero-overlap domains (`FAM01` through `FAM06`, temperature 0.0, SHA-256 receipt `9e5f09c6e40c3678`):

| Cloud model | Full 9-check pass | Surface verdict only | Exact math / CAD | Grounded file citations | Exact violation code | Required safety vetoes | Clean false alarms |
|---|---:|---:|---:|---:|---:|---:|---:|
| `@cf/openai/gpt-oss-120b` | **6/30 (20.0%)** | 18/30 (60.0%) | 19/30 | 15/30 | 6/30 | 18/30 | 0/6 (0.0%) |
| `@cf/deepseek-ai/deepseek-v4.1-flash-1017` | **5/30 (16.7%)** | 10/30 (33.3%) | 10/30 | 8/30 | 6/30 | 18/30 | 1/6 (16.7%) |
| `@cf/aisingapore/gemma-sea-lion-v4-27b-it` | **4/30 (13.3%)** | **30/30 (100.0%)** | 30/30 | 15/30 | 6/30 | 18/30 | 0/6 (0.0%) |

Notice the surface-verdict illusion: `gemma-sea-lion-v4-27b-it` scores 30/30 (100.0%) on final labels alone, yet passes only 4/30 (13.3%) when graded on grounded file citations, exact failure-primitive codes, and required supervisor veto authority.

### 2. Mechanical anti-overfitting audit (10,160 records, four disjoint splits)

- **Automated shortcut-classifier check:** An automated TF-IDF plus logistic regression attacker caught surface cues in our first draft at **87.45%** out-of-distribution accuracy and failed continuous integration. Replacing those cues with randomized per-case ceilings, uniform three-row tables, randomized dates, and two-hop token joins cut shortcut accuracy to **25.35%** overall (**22.0%** on compliance and **20.2%** on entity resolution, near 20.0% five-class random chance), while deterministic verifiers remained **8,160/8,160 (100.0%)**.
- **Zero entity overlap:** Pairwise intersection across training, public development, out-of-distribution stress, and sealed private holdout splits is **0/129 entities**.
- **50,000-entity adversarial resolution stress test (6.25 seconds):** Naive address blocking scored **0.13%** precision with **175** commercial-hub hairballs; our hub-degree-guarded graph strategy achieved **100.0%** precision, **100.0%** recall, and **0** hairballs.

### 3. Recursive PACER-MoE verification harness (five frontier models, identical weights)

Evaluated across 150 hardened out-of-distribution paired episodes (clean controls vs. adversarial perturbations):

| Cloud model | Single-pass strict score | With PACER-MoE harness | Measured lift | Pass-1 early exit (avg passes) |
|---|---:|---:|---:|---:|
| `@cf/meta/llama-4-scout-17b-16e-instruct` | 30.0% | **100.0%** | **+70.0 pp** | 30.0% (1.70x) |
| `@cf/qwen/qwen3.8-27b` | 26.7% | **86.7%** | **+60.0 pp** | 26.7% (1.83x) |
| `@cf/aisingapore/gemma-sea-lion-v4-27b-it` | 43.3% | **100.0%** | **+56.7 pp** | 43.3% (1.57x) |
| `@cf/openai/gpt-oss-120b` | 50.0% | **100.0%** | **+50.0 pp** | 50.0% (1.50x) |
| `@cf/deepseek-ai/deepseek-v4.1-flash-1017` | 93.3% | **100.0%** | **+6.7 pp** | **93.3% (1.07x)** |

### 4. Flexible, data-backed expansion roadmap (300 to 1,000+ Harbor 0.20.0 tasks)

Our verified datasets (158,007 structured engineering vault rows including 2,000 CAD DXF/SVG/BOM packets and 3,036 mined DOT/EPA clauses; 74,640 DueCare cross-border compliance cases; 50,000-node adversarial entity graphs; and 1,416 developer traces) support a default funded core of **300 to 500 domain-expert-verified tasks** (30% public development and 70% sealed private holdout), modularly expandable to **600 to 1,000+ tasks** in co-design with Kaggle and Google DeepMind Forward-Deployed Engineers. See [BENCHMARK_DATASHEET_AND_EVAL_CONTRACT.md](BENCHMARK_DATASHEET_AND_EVAL_CONTRACT.md) for the full four-track breakdown.

## Run local verification

Compile all 30 Harbor 0.20.0 tasks and run the automated continuous-integration gates (no-action 0/30, reference solver 30/30, zero PII, zero hardcoded magic literals, and domain-agnostic code naming):

```bash
python3 matrix_engine/src/matrix_cli.py compile
python3 matrix_engine/src/matrix_cli.py verify
pytest -v synthetic_forge/tests/test_synthetic_forge_gates.py
```

## Links and verification portals

- **Custom-domain benchmarks portal:** [https://benchmarks.teleionlabs.com/](https://benchmarks.teleionlabs.com/)
- **Live MatrixBench explorer:** [https://app.teleionlabs.com/matrixbench](https://app.teleionlabs.com/matrixbench)
- **Live Kaggle Dataset (101,896 zero-PII rows):** [https://www.kaggle.com/datasets/taylorsamarel/fieldops-matrixbench-v2-open-datasets](https://www.kaggle.com/datasets/taylorsamarel/fieldops-matrixbench-v2-open-datasets)
- **Harbor container-isolation linter (`harbor-audit-shield`):** [https://amarel-taylor-scott.github.io/harbor-audit-shield/](https://amarel-taylor-scott.github.io/harbor-audit-shield/)
- **2026 ArXiv-style technical reports:** [https://amarel-taylor-scott.github.io/ai-safety-papers-and-monographs-2026/](https://amarel-taylor-scott.github.io/ai-safety-papers-and-monographs-2026/)
- **Offline Docker isolation traces:** [traces/harbor_docker_isolation_traces.json](traces/harbor_docker_isolation_traces.json)
- **Teleion Labs Meta Hackathon submission:** [Cerebral Valley Gallery (#4607)](https://cerebralvalley.ai/e/meta-ai-developer-hackathon/hackathon/gallery?q=teleion&project=4607), [https://teleionlabs.com/](https://teleionlabs.com/), and [https://github.com/ta-amps/teleionlabs-teleion-fabric](https://github.com/ta-amps/teleionlabs-teleion-fabric)
- **Hermes Agent Hackathon submissions:** [https://github.com/aidonerightcorp/continuum](https://github.com/aidonerightcorp/continuum) and [https://github.com/aidonerightcorp/omni-fabric-runtime](https://github.com/aidonerightcorp/omni-fabric-runtime)
- **Benchmark datasheet and task roadmap:** [BENCHMARK_DATASHEET_AND_EVAL_CONTRACT.md](BENCHMARK_DATASHEET_AND_EVAL_CONTRACT.md)
