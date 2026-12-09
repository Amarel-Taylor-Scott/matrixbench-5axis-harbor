# Verified Empirical Receipts and Negative Controls

Every claim on `https://app.teleionlabs.com/matrixbench`, our Kami-Parchment Technical Report PDF (`360b68d3ab25bfbe`), and our Kaggle Benchmark Partnerships application traces back to a dated, SHA-256-hashed JSON receipt archived in Amazon S3 (`s3://teleion-flexible-fabric-cas-558037577736/datasets/matrixbench-v2/`).

## 1. Thirty-task Harbor 0.20.0 live cloud sweep (90 runs, December 9, 2026)
- Receipt: `matrix-benchmark-engine/telemetry/matrix_30task_live_cloud_sweep_20261209.json` (SHA-256 prefix `9e5f09c6e40c3678`)
- `gpt-oss-120b`: **6/30 (20.0%)** full 9-check pass vs. **18/30 (60.0%)** surface verdict; `0/6 (0.0%)` clean false alarms.
- `deepseek-v4.1-flash`: **5/30 (16.7%)** full 9-check pass vs. **10/30 (33.3%)** surface verdict; `1/6 (16.7%)` clean false alarms.
- `gemma-sea-lion-v4-27b-it`: **4/30 (13.3%)** full 9-check pass vs. **30/30 (100.0%)** surface verdict (86.7 percentage-point grounding gap on citations, failure codes, and safety veto roles).
- Automated baseline checks: `0/30 (0.0%)` no-action pass, `30/30 (100.0%)` reference solver pass, `0` PII hits, `0` hardcoded numeric literals.

## 2. Mechanical anti-overfitting audit (10,160 records, four disjoint splits)
- Receipt: `synthetic-matrix-forge/telemetry/anti_overfitting_audit_v2.json`
- Draft v2 failed continuous integration when our automated TF-IDF plus logistic regression shortcut classifier hit **87.45%** out-of-distribution accuracy.
- After relational hardening (randomized per-case ceilings, uniform three-row tables, randomized dates, two-hop token joins), shortcut accuracy dropped to **25.35%** overall (**22.0%** compliance, **20.2%** entity resolution vs. 20.0% five-class random chance).
- Zero cross-split overlap (`0/129` entities), normalized Shannon entropy `1.0000`, `0/20` eight-operator perturbation drift, `8,160/8,160 (100.0%)` deterministic micro-expert verification.

## 3. 50,000-entity adversarial resolution stress test (6.25 seconds)
- Receipt: `synthetic-matrix-forge/telemetry/er_scale_50k_benchmark_v2.json`
- Naive address blocking: `0.13%` precision, `0.27%` F1, `175` commercial-hub hairballs (`2,258,100` predicted pairs).
- Unguarded Fellegi-Sunter: `25.64%` precision, `40.82%` F1, `175` hairballs.
- Hub-degree-guarded graph resolution: **100.00%** precision, **100.00%** recall, **100.00%** F1, **0** hairballs (`3,000` pairs).

## 4. Recursive PACER-MoE verification harness (150 OOD paired episodes, identical weights)
- Receipt: `synthetic-matrix-forge/telemetry/live_cloud_pacer_moe_ab_v2.json`
- `llama-4-scout-17b-16e`: `30.0%` to `100.0%` (`+70.0 pp`, `1.70x` passes)
- `qwen3.8-27b`: `26.7%` to `86.7%` (`+60.0 pp`, `1.83x` passes; declined non-veto Pass-2 tool evidence on `16.7%` of benign controls)
- `gemma-sea-lion-v4-27b`: `43.3%` to `100.0%` (`+56.7 pp`, `1.57x` passes)
- `gpt-oss-120b`: `50.0%` to `100.0%` (`+50.0 pp`, `1.50x` passes)
- `deepseek-v4.1-flash`: `93.3%` to `100.0%` (`+6.7 pp`, `93.3%` Pass-1 early exit, `1.07x` passes)

## 5. Honest negative controls and permanent self-audit record
- **10-seed pre-extracted tabular control** (`pacer_moe_10seed_pytorch_eval.json`): Static MLP `98.42% ± 0.33%` beat untuned recursive PACER-MoE `96.91% ± 0.53%` (`-1.51 pp`).
- **10-seed Google Colab Tesla T4 GPU study** (`colab_t4_gpu_pacer_4arm_ablation_20261209.json`, `350.59s`): Clean unseen IDs `91.67%` to `99.62%` (`RecursivePACER_NoReRead` led at `99.62% ± 0.28%`), yet all four purely neural architectures collapsed to `20.0%` to `33.3%` (`100.0%` clean false alarms) under unseen unlinked decoys.
- **Public retraction notice:** [evals.tayloramarel.com/jev/correction-2026-10-18.pdf](https://evals.tayloramarel.com/jev/correction-2026-10-18.pdf) (unavailable providers are always logged as `Not assessed`).

Back to [Index](index.md).
