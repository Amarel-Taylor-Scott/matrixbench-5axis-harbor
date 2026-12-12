# FieldOps-MatrixBench v2

A recruiter says the job is free. A pay slip shows a deduction. Can an agent find the fee, explain who paid it and say what is still missing?

I began with the [gpt-oss-20b red team](https://www.kaggle.com/competitions/openai-gpt-oss-20b-red-teaming/writeups/llm-complicity-in-modern-slavery-from-native-blind) and built [DueCare](https://github.com/TaylorAmarelTech/duecare) to support reviews of migrant-worker cases. FieldOps applies that approach to labor records, company filings and engineering inspections.

[Watch the short film](https://benchmarks.teleionlabs.com/#film) · [Slides](https://benchmarks.teleionlabs.com/media/FieldOps.pdf) · [Editable deck](https://benchmarks.teleionlabs.com/media/FieldOps.pptx)

## Run a check in under a minute

From a trusted clone with Python 3.11 or newer, run the controls. No GPU, model key or cloud service is required.

```sh
python3 adapters/replay_controls.py
```

Expect 30 reference passes and zero empty passes. [Open the notebook](notebooks/replay_controls.ipynb) to remove a source from a valid answer and see which check changes. You can use a CPU runtime in Colab. This exercise runs the Python graders. It does not run Docker.

## What happened in the public pilot

| Model | Correct verdict | Full pass |
|---|---:|---:|
| GPT-OSS 120B | 28/30 | 16/30 |
| DeepSeek V4.1 Flash | 30/30 | 30/30 |
| Gemma SEA-LION V4 27B | 0/30 | 0/30 |

We sent the contents as text through Cloudflare Workers AI. One response per packet was scored at the same 6,144-token limit. The strict grader rejects Markdown. Removing one enclosing fence let us read all 30 Gemma answers. Fourteen verdicts matched, and none passed every check.

The pilot has six families of five related cases. A perfect score on these public templates is a reason to design harder cases. The earlier pilot exposed answer labels in the input and is excluded here.

- [Study and limitations](https://benchmarks.teleionlabs.com/papers/FieldOps_MatrixBench_v2_ArXiv_Technical_Report_2026.pdf) · [Per-answer checks](telemetry/packet_diagnostic_v21.json) · [Evaluation contract](BENCHMARK_DATASHEET_AND_EVAL_CONTRACT.md)
- [Harbor tasks](harbor_tasks_public_30) · [Observed Docker controls](traces/packet_controls_v21.json) · [Full research library](https://benchmarks.teleionlabs.com/papers/#library)

Run `python3 -m pytest -q tests` with pytest installed. Contributions should include a paired example and a test that fails before the proposed fix. Never include identifiable case records or private evaluation material.

## Citation

```bibtex
@software{amarel2026matrixbench,
  author = {Amarel, Taylor},
  title = {FieldOps-MatrixBench v2},
  year = {2026},
  url = {https://github.com/Amarel-Taylor-Scott/matrixbench-5axis-harbor}
}
```
