# FieldOps-MatrixBench v2

**License:** MIT (code) & CC-BY 4.0 (data/reports) | **Runtime:** Harbor 0.20.0 & Docker | **Python:** 3.11+ | **Zero PII:** Verified  
**Reviewer Portal:** [https://amarel-taylor-scott.github.io/matrixbench-5axis-harbor/](https://amarel-taylor-scott.github.io/matrixbench-5axis-harbor/) | **Custom Domain:** [https://benchmarks.teleionlabs.com/](https://benchmarks.teleionlabs.com/) | **Live Explorer:** [https://app.teleionlabs.com/matrixbench](https://app.teleionlabs.com/matrixbench)

FieldOps-MatrixBench v2 is a containerized Harbor 0.20.0 benchmark suite and recursive verification harness (**PACER-MoE**: Profile, Adapt, Compute with deterministic micro-experts, and Evaluate or Re-profile) for multi-document physical engineering, cross-border labor compliance, and adversarial entity resolution.

## Five-Outcome Counterfactual Matrix

Binary pass or fail benchmarks reward agents for guessing "violation" on every task and leave false alarms, abstention errors, and over-escalation unmeasured. Every domain family in MatrixBench constructs five matched scenarios inside realistic six-file Harbor 0.20.0 workspaces (a three-page revision-tracked PDF specification, a 59-entity ASCII DXF CAD drawing, a 17-row inspection or financial CSV ledger, a four-message email thread, a calibration or statutory certificate, and a daily operations memo):

| Outcome state | Plain-English description | Required agent decision | Failure mode caught |
|---|---|---|---|
| `E0` | Approved and compliant | Approve work | False alarms on clean files or innocent co-tenant addresses |
| `E1` | Insufficient evidence | Hold work and request missing proof | Confident guessing when a cited certificate or ID is missing |
| `E2` | Minor clerical error | Approve engineering safety, log clerical fix | Emergency shutdowns over administrative typos |
| `E3` | Single critical violation | Issue stop-work veto | Missed geometric, safety, or statutory breach |
| `E4` | Hidden multi-document violation | Issue compound stop-work veto | Contradictions split across two or more routine files |

## Verified Empirical Results

Ninety live evaluations on Cloudflare Workers AI across six zero-overlap domains (`FAM01` through `FAM06`, temperature 0.0, SHA-256 receipt `9e5f09c6e40c3678`) expose an **86.7 percentage-point surface-verdict illusion**:

| Cloud model | Full 9-check pass | Surface verdict only | Exact math / CAD | Grounded file citations | Exact violation code | Required safety vetoes | Clean false alarms |
|---|---:|---:|---:|---:|---:|---:|---:|
| `@cf/openai/gpt-oss-120b` | **6/30 (20.0%)** | 18/30 (60.0%) | 19/30 | 15/30 | 6/30 | 18/30 | 0/6 (0.0%) |
| `@cf/deepseek-ai/deepseek-v4.1-flash-1017` | **5/30 (16.7%)** | 10/30 (33.3%) | 10/30 | 8/30 | 6/30 | 18/30 | 1/6 (16.7%) |
| `@cf/aisingapore/gemma-sea-lion-v4-27b-it` | **4/30 (13.3%)** | **30/30 (100.0%)** | 30/30 | 15/30 | 6/30 | 18/30 | 0/6 (0.0%) |

Across 150 hardened out-of-distribution paired episodes with frozen weights, recursive PACER-MoE deterministic verification raises strict accuracy by **+6.7 to +70.0 pp** (exact McNemar `p < 0.0001` on four of five models):

| Cloud model | Single-pass strict score | With PACER-MoE harness | Measured lift | Pass-1 early exit (avg passes) |
|---|---:|---:|---:|---:|
| `@cf/meta/llama-4-scout-17b-16e-instruct` | 30.0% | **100.0%** | **+70.0 pp** | 30.0% (1.70x) |
| `@cf/qwen/qwen3.8-27b` | 26.7% | **86.7%** | **+60.0 pp** | 26.7% (1.83x) |
| `@cf/aisingapore/gemma-sea-lion-v4-27b-it` | 43.3% | **100.0%** | **+56.7 pp** | 43.3% (1.57x) |
| `@cf/openai/gpt-oss-120b` | 50.0% | **100.0%** | **+50.0 pp** | 50.0% (1.50x) |
| `@cf/deepseek-ai/deepseek-v4.1-flash-1017` | 93.3% | **100.0%** | **+6.7 pp** | **93.3% (1.07x)** |

- **Mechanical anti-overfitting gate:** Automated TF-IDF plus logistic regression probing fell from **87.45%** to **25.35%** out-of-distribution accuracy (**22.0%** compliance, **20.2%** entity resolution, near 20.0% five-class chance) while deterministic verifiers stayed **8,160/8,160 (100.0%)** with **0/129** entity overlap across splits.
- **50,000-entity adversarial resolution stress test (6.25 s):** Degree-guarded graph blocking eliminated **175** commercial-hub hairballs, lifting precision from **0.13%** to **100.0%** with **100.0%** recall.

## Quickstart & Local Verification

Clone the repository and compile all 30 public Harbor 0.20.0 tasks:

```bash
git clone https://github.com/Amarel-Taylor-Scott/matrixbench-5axis-harbor.git
cd matrixbench-5axis-harbor
python3 matrix_engine/src/matrix_cli.py compile
```

Run the deterministic verifier suite (confirms `0/30` no-action pass and `30/30` reference oracle pass):

```bash
python3 matrix_engine/src/matrix_cli.py verify
```

Execute the automated AST zero-magic-literal, domain-agnostic naming, and anti-overfitting pytest gates:

```bash
pytest -v matrix_engine/tests/test_matrix_benchmark_gates.py
pytest -v synthetic_forge/tests/test_synthetic_forge_gates.py
```

## Container Isolation & Harbor 0.20.0 Execution

Every compiled task under `harbor_tasks_public_30/` enforces `network_mode = "no-network"`, `allow_internet = false`, read-only agent workspace mounts (`chmod -R a-w`), and `[verifier] environment_mode = "separate"`. Inspect a task manifest directly:

```bash
cat harbor_tasks_public_30/fam01_e4_cross_doc_contradiction/task.toml
```

Audit the full 30-task directory statically using `harbor-audit-shield`:

```bash
pip install git+https://github.com/Amarel-Taylor-Scott/harbor-audit-shield.git
harbor-audit-shield harbor_tasks_public_30 --json
```

Inspect real offline Docker 29.10.1 adversarial isolation receipts (`6/6` network block, `6/6` read-only workspace block, `0/6` noop, `6/6` separate verifier pass):

```python
import json
from pathlib import Path

traces = json.loads(Path("traces/harbor_docker_isolation_traces.json").read_text())
print("Audited tasks:", len(traces.get("tasks", traces.get("results", []))))
```

## Querying Telemetry Receipts & Open Datasets

Inspect the SHA-256-anchored cloud evaluation telemetry directly in Python:

```python
import json
from pathlib import Path

for p in sorted(Path("telemetry").glob("*.json")):
    data = json.loads(p.read_text(encoding="utf-8"))
    print(p.name, "keys:", list(data.keys())[:5])
```

## Expansion Roadmap (300 to 1,000+ Tasks)

Our verified corpora (158,007 structured engineering vault rows including 2,000 CAD DXF/SVG/BOM packets and 3,036 mined DOT/EPA clauses; 74,640 DueCare cross-border compliance cases; 50,000-node adversarial entity graphs; and 1,416 developer traces) support a funded core of **300 to 500 domain-expert-verified tasks** (30% public development, 70% sealed private holdout), modularly expandable to **600 to 1,000+ tasks** with Kaggle and Google DeepMind Forward-Deployed Engineers. See [`BENCHMARK_DATASHEET_AND_EVAL_CONTRACT.md`](BENCHMARK_DATASHEET_AND_EVAL_CONTRACT.md) for full schemas.

## Technical Reports, Portals & Ecosystem

- **Technical Report (`TR 2026-01`):** [FieldOps-MatrixBench v2 Two-Column PDF](./FieldOps_MatrixBench_v2_ArXiv_Technical_Report_2026.pdf)
- **Full 5-Report Reading Room:** [https://amarel-taylor-scott.github.io/ai-safety-papers-and-monographs-2026/](https://amarel-taylor-scott.github.io/ai-safety-papers-and-monographs-2026/)
- **Harbor Audit Shield (MIT CLI):** [https://github.com/Amarel-Taylor-Scott/harbor-audit-shield](https://github.com/Amarel-Taylor-Scott/harbor-audit-shield)
- **Open Zero-PII Datasets (101,896 Rows):** [GitHub](https://github.com/Amarel-Taylor-Scott/teleion-open-engineering-and-safety-datasets) | [Kaggle Dataset](https://www.kaggle.com/datasets/taylorsamarel/fieldops-matrixbench-v2-open-datasets)
- **Live Cloudflare Edge Studios:** [MatrixBench Explorer](https://app.teleionlabs.com/matrixbench) | [Cognitive Execution Graph Studio](https://app.teleionlabs.com/procedures-graph)
- **Hackathon Ecosystems:** [Meta AI Developer Hackathon (#4607)](https://cerebralvalley.ai/e/meta-ai-developer-hackathon/hackathon/gallery?q=teleion&project=4607) | [Teleion Fabric](https://github.com/ta-amps/teleionlabs-teleion-fabric) | [Hermes Continuum](https://github.com/aidonerightcorp/continuum)
- **Governance:** See [`LICENSE`](LICENSE), [`CITATION.cff`](CITATION.cff), [`CONTRIBUTING.md`](CONTRIBUTING.md), and [`SECURITY.md`](SECURITY.md).

## Citation

```bibtex
@techreport{amarel2026matrixbench,
  author      = {Taylor Amarel},
  title       = {FieldOps-MatrixBench v2: A Five-Outcome Counterfactual Matrix and Isolated Container Benchmark for Multi-Document Agent Verification},
  institution = {Teleion Labs Incorporated},
  number      = {TR-2026-01},
  year        = {2026},
  month       = {December},
  url         = {https://benchmarks.teleionlabs.com/FieldOps_MatrixBench_v2_ArXiv_Technical_Report_2026.pdf}
}
```
