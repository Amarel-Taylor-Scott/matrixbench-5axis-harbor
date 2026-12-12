# FieldOps-MatrixBench v2

The offer says the employer covers recruitment. The pay slip charges the worker. Can an agent find the fee, explain who paid it and say what is still missing?

I began with the [gpt-oss-20b red team](https://www.kaggle.com/competitions/openai-gpt-oss-20b-red-teaming/writeups/llm-complicity-in-modern-slavery-from-native-blind) and built [DueCare](https://github.com/TaylorAmarelTech/duecare) to support reviews of migrant-worker cases. FieldOps applies that approach to labor records, company filings and engineering inspections.

[Watch the short film](https://benchmarks.teleionlabs.com/#film) · [Slides](https://benchmarks.teleionlabs.com/media/FieldOps.pdf) · [Editable deck](https://benchmarks.teleionlabs.com/media/FieldOps.pptx)

## Run a check in under a minute

From a trusted clone with Python 3.11 or newer, run the controls. No GPU, model key or cloud service is required.

```sh
python3 adapters/replay_controls.py
```

Expect 30 reference passes and zero empty passes. [Open the notebook](notebooks/replay_controls.ipynb) to remove a source from a valid answer and see which check changes. You can use a CPU runtime in Colab. This exercise runs the Python graders. It does not run Docker.

## What happened in the public pilot

| Model | Verdict, strict input | Verdict, wrapper removed | Full pass, strict input | Full pass, wrapper removed |
|---|---:|---:|---:|---:|
| GPT-OSS 120B | 28/30 | 28/30 | 16/30 | 16/30 |
| DeepSeek V4.1 Flash | 30/30 | 30/30 | 30/30 | 30/30 |
| Gemma SEA-LION V4 27B | 0/30 | 14/30 | 0/30 | 0/30 |

We sent the packet text to Cloudflare Workers AI. Each model had the same 6,144-token limit. The strict grader expects one JSON object. Gemma wrapped every answer in Markdown, so all 30 failed at the parser. The second pass removes one complete Markdown wrapper from any model’s answer. Everything else stays the same.

### Check the saved answers

```sh
python3 adapters/replay_answers.py
```

This offline replay checks each request and answer against its SHA-256 digest, runs the packaged grader and reports results by family. Remove one cited file from each of the 46 passing answers and all 46 fail. The grader checks which files an answer names. A reviewer still needs to check whether the cited passage supports it.

- [Public prompts and final answers](telemetry/packet_replay_v21.json) · [Results by family](telemetry/replay_breakdown.json)
- [Provider IDs, settings and checks](telemetry/packet_diagnostic_v21.json) include the first complete answer for each model and case. We retried three failed calls. Provider versions can change. Replaying saved answers is separate from rerunning inference or testing isolation in Docker.

### Does the citation support the claim?

[Open the offline notebook](notebooks/citation_check.ipynb) or run `python3 adapters/span_controls.py`. Keep the answers and keys fixed. Delete the line that gives the certificate date or reports a missing attachment. All 46 passing answers still pass because the grader sees only filenames. Replacing the rationale with a generic sentence also leaves all 46 passes intact.

The notebook tests a stricter rule on 30 reference lines. It rejects missing, repeated and unrelated lines. It still accepts an old date when a newer record supersedes it. The next version needs a rule for resolving revisions. [Inspect the controls](telemetry/line_controls.json).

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
