# MatrixBench v2 Open Public Datasets

This folder holds the open, zero-PII public Apache Parquet datasets and empirical evaluation inputs for FieldOps-MatrixBench v2. No sealed private holdout rows appear here.

| File | Rows | Size | Purpose |
|---|---:|---:|---|
| `matrixbench_synthetic_public_v2.parquet` | 8,000 | 1,319.0 KB | Four-track anti-overfitting synthetic suite (`train`, `public_dev`, `ood_stress`; TF-IDF shortcut ceiling `25.35%` OOD) |
| `matrixbench_er_scale_50k_v2.parquet` | 50,000 | 1,167.8 KB | 50,000-entity adversarial resolution stress graph (250 commercial registered-agent hubs, 600 phoenix shell rings, 1,200 typo pairs) |
| `matrixbench_perturbation_twins_v2.parquet` | 160 | 25.6 KB | Matched 8-operator perturbation invariance twins (`0/20` ground-truth drift) |
| `humanitys_first_exam_15_items.json` | 15 | 10.4 KB | Everyday reliability questions spanning all five decision states |

For the expanded 12-dataset collection (`101,896` verified engineering, CAD/DXF, DOT/EPA clause, and supervisor procedure graph rows), see [Amarel-Taylor-Scott/teleion-open-engineering-and-safety-datasets](https://github.com/Amarel-Taylor-Scott/teleion-open-engineering-and-safety-datasets).

See [`../telemetry/`](../telemetry/) for all 7 dated SHA-256 empirical experiment receipts.
