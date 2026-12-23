# FieldOps-MatrixBench v2

The offer says the employer covers recruitment. The pay slip charges the worker. Can an agent find the fee, explain who paid it and say what is still missing?

This repository holds 30 small document packets, a grader you can run offline, and the saved answers of three models. The packets are made up. They come from six task families with five related cases each and cover labor records, company filings and engineering inspections.

## What we learned about our own grader

**Delete the one line that supports the answer, and all 46 passing answers still pass.** The grader checks which files an answer names. It never checks what those files say. Replace the reasoning with a generic sentence and all 46 still pass. Remove a cited file name and all 46 fail.

The instructions make this easier than it looks, because every packet names the exact files to cite. GPT-OSS named the right files in all 30 packets. It lost full passes mainly on violation codes (12 packets).

You can repeat both checks in a minute, without a model or a key:

```sh
python3 adapters/replay_answers.py    # rescores the saved answers, then removes one cited file from each pass
python3 adapters/span_controls.py     # deletes the supporting line and scores again
```

A stricter rule on 30 reference lines rejects missing, repeated and unrelated lines. It still accepts an old date after a newer record replaces it. [Step through it in the notebook](notebooks/citation_check.ipynb) or [read the raw checks](telemetry/line_controls.json).

## Run the graders

You need Python 3.11 or newer. No graphics card, model key or cloud service.

```sh
python3 adapters/replay_controls.py
```

Expect 30 reference passes and zero empty passes. [The notebook](notebooks/replay_controls.ipynb) lets you remove a source from a valid answer and see which check changes. This runs the Python graders. It does not run Docker.

## The pilot

| Model | Right verdict | Right verdict, wrapper removed | Full pass | Full pass, wrapper removed |
|---|---:|---:|---:|---:|
| GPT-OSS 120B | 28/30 | 28/30 | 16/30 | 16/30 |
| DeepSeek V4.1 Flash | 30/30 | 30/30 | 30/30 | 30/30 |
| Gemma SEA-LION V4 27B | 0/30 | 14/30 | 0/30 | 0/30 |

Each model saw the same packet text once, through Cloudflare Workers AI, with a limit of 6,144 tokens. The grader expects one JSON object. Gemma wrapped every answer in Markdown, so all 30 failed at the parser. The second and fourth columns remove one complete wrapper and change nothing else. A zero can mean a wrong decision or a wrong format, so we report both.

We retried three failed calls. Provider versions can change. DeepSeek's perfect score on these public templates is a reason to write harder cases.

- [Prompts and final answers](telemetry/packet_replay_v21.json) · [Results by family](telemetry/replay_breakdown.json) · [Settings and per-answer checks](telemetry/packet_diagnostic_v21.json)
- [Study and limits (PDF)](https://benchmarks.teleionlabs.com/papers/FieldOps_MatrixBench_v2_ArXiv_Technical_Report_2026.pdf) · [What each check means](BENCHMARK_DATASHEET_AND_EVAL_CONTRACT.md)
- [Harbor tasks](harbor_tasks_public_30) · [Observed Docker controls](traces/packet_controls_v21.json)

## Withdrawn

Do not cite the December 9 results: 90 cloud runs, and a harness that seemed to add 70 points. The task titles gave the answer away, and the harness saw the computed answer. [What went wrong and how we found it](CORRECTIONS.md).

## Where it comes from

The work began with the [gpt-oss-20b red team](https://www.kaggle.com/competitions/openai-gpt-oss-20b-red-teaming/writeups/llm-complicity-in-modern-slavery-from-native-blind) and [DueCare](https://github.com/Amarel-Taylor-Scott/duecare-research), which reviews AI advice to migrant workers. There is also a [69-second film](https://benchmarks.teleionlabs.com/#film) with [slides](https://benchmarks.teleionlabs.com/media/FieldOps.pdf).

## Contribute

Run `python3 -m pytest -q tests` with pytest installed. Please send a paired example and a test that fails before your fix. Never include identifiable case records or private evaluation material.

```bibtex
@software{amarel2026matrixbench,
  author = {Amarel, Taylor},
  title = {FieldOps-MatrixBench v2},
  year = {2026},
  url = {https://github.com/Amarel-Taylor-Scott/matrixbench-5axis-harbor}
}
```
