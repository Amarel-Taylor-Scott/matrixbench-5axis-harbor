"""Universal Anti-Overfitting, Leakage, Shortcut-Immunity & AVAUC Auditor.

Mechanically audits synthetic multi-axis corpora for:
1. Zero entity/lexicon intersection across train / public_dev / ood_stress / sealed splits.
2. Balanced epistemic state distribution (Shannon entropy >= configured floor).
3. Surface TF-IDF shortcut-attacker immunity on OOD stress split.
4. Adversarial Validation AUC (AVAUC) quantifying public_dev vs. ood_stress and
   canonical (P0) vs. adversarial perturbation (P3..P7) domain shift.
5. Exact perturbation invariance across P0..P7 twins and zero-PII compliance.
"""

from __future__ import annotations

import datetime as dt
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import pyarrow.parquet as pq
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold

from universal_matrix_forge import UniversalGridConfig


class UniversalAntiOverfitAuditor:
    """Runs five independent statistical and structural anti-overfitting checks."""

    def __init__(self, cfg: UniversalGridConfig) -> None:
        self.cfg = cfg

    def _compute_normalized_entropy(self, labels: list[str]) -> float:
        counts = Counter(labels)
        total = len(labels)
        if total == 0 or len(counts) <= 1:
            return 0.0
        ent = -sum((c / total) * math.log2(c / total) for c in counts.values() if c > 0)
        return ent / math.log2(len(counts))

    def _run_avauc(self, texts_a: list[str], texts_b: list[str]) -> dict[str, Any]:
        texts = list(texts_a) + list(texts_b)
        y = np.array([0] * len(texts_a) + [1] * len(texts_b))
        max_feat = int(self.cfg.param("tfidf_max_features"))
        ngram_max = int(self.cfg.math_val("ngram_max"))
        min_df = int(self.cfg.math_val("tfidf_min_df"))
        max_iter = int(self.cfg.math_val("logreg_max_iter"))
        n_folds = int(self.cfg.param("cv_folds_avauc"))
        seed = int(self.cfg.param("seed_master"))

        vec = TfidfVectorizer(max_features=max_feat, ngram_range=(1, ngram_max), min_df=min_df)
        x_mat = vec.fit_transform(texts)
        skf = StratifiedKFold(n_splits=n_folds, shuffle=True, random_state=seed)
        oof = np.zeros(len(y), dtype=float)
        for tr_idx, va_idx in skf.split(x_mat, y):
            clf = LogisticRegression(max_iter=max_iter, random_state=seed)
            clf.fit(x_mat[tr_idx], y[tr_idx])
            oof[va_idx] = clf.predict_proba(x_mat[va_idx])[:, 1]
        auc = float(roc_auc_score(y, oof))

        full_clf = LogisticRegression(max_iter=max_iter, random_state=seed)
        full_clf.fit(x_mat, y)
        feats = vec.get_feature_names_out()
        coefs = full_clf.coef_[0]
        top_k = int(self.cfg.math_val("top_feature_count"))
        top_idx = np.argsort(np.abs(coefs))[::-1][:top_k]
        top_terms = [str(feats[i]) for i in top_idx]
        return {"roc_auc": round(auc, int(self.cfg.param("decimal_precision_digits"))), "top_shift_terms": top_terms}

    def run_audit(self) -> dict[str, Any]:
        bulk_dir = Path(self.cfg.runtime("bulk_storage_dir"))
        sealed_dir = Path(self.cfg.runtime("sealed_holdout_dir"))
        pub_rows = pq.read_table(bulk_dir / "matrixbench_synthetic_public_v2.parquet").to_pylist()
        twin_rows = pq.read_table(bulk_dir / "matrixbench_perturbation_twins_v2.parquet").to_pylist()
        sealed_rows = pq.read_table(sealed_dir / "matrixbench_sealed_private_holdout_v2.parquet").to_pylist()
        all_rows = pub_rows + sealed_rows

        # 1. Disjoint entity/lexicon leakage audit across all split pairs
        split_entities: dict[str, set[str]] = defaultdict(set)
        for row in all_rows:
            for key in json.loads(row["entity_keys_json"]):
                split_entities[row["split"]].add(key)

        split_names = sorted(split_entities.keys())
        leakage_pairs: dict[str, list[str]] = {}
        total_leaks = 0
        for i, sp_a in enumerate(split_names):
            for sp_b in split_names[i + 1 :]:
                overlap = sorted(split_entities[sp_a] & split_entities[sp_b])
                leakage_pairs[f"{sp_a}__vs__{sp_b}"] = overlap
                total_leaks += len(overlap)

        # 2. Class balance & normalized Shannon entropy per track and split
        entropies: dict[str, float] = {}
        by_split: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for row in all_rows:
            by_split[row["split"]].append(row)
        min_ent = 1.0
        for sp_name, rows in by_split.items():
            ent = self._compute_normalized_entropy([r["epistemic_state"] for r in rows])
            entropies[sp_name] = round(ent, int(self.cfg.param("decimal_precision_digits")))
            min_ent = min(min_ent, ent)

        # 3. Surface TF-IDF shortcut attacker (trained on train text -> tested on public_dev & ood_stress)
        train_rows = [r for r in pub_rows if r["split"] == "train"]
        dev_rows = [r for r in pub_rows if r["split"] == "public_dev"]
        ood_rows = [r for r in pub_rows if r["split"] == "ood_stress"]

        vec = TfidfVectorizer(
            max_features=int(self.cfg.param("tfidf_max_features")),
            ngram_range=(1, int(self.cfg.math_val("ngram_max"))),
            min_df=int(self.cfg.math_val("tfidf_min_df")),
        )
        x_tr = vec.fit_transform([r["prompt_text"] for r in train_rows])
        y_tr = [r["epistemic_state"] for r in train_rows]
        clf = LogisticRegression(
            max_iter=int(self.cfg.math_val("logreg_max_iter")),
            random_state=int(self.cfg.param("seed_master")),
        )
        clf.fit(x_tr, y_tr)
        dev_shortcut_acc = float(accuracy_score([r["epistemic_state"] for r in dev_rows], clf.predict(vec.transform([r["prompt_text"] for r in dev_rows]))))
        ood_shortcut_acc = float(accuracy_score([r["epistemic_state"] for r in ood_rows], clf.predict(vec.transform([r["prompt_text"] for r in ood_rows]))))

        # Per-track OOD shortcut accuracy
        per_track_shortcut: dict[str, float] = {}
        for trk in sorted({r["track_id"] for r in train_rows}):
            tr_t = [r for r in train_rows if r["track_id"] == trk]
            ood_t = [r for r in ood_rows if r["track_id"] == trk]
            vt = TfidfVectorizer(max_features=int(self.cfg.param("tfidf_max_features")), ngram_range=(1, int(self.cfg.math_val("ngram_max"))))
            xt = vt.fit_transform([r["prompt_text"] for r in tr_t])
            ct = LogisticRegression(max_iter=int(self.cfg.math_val("logreg_max_iter")), random_state=int(self.cfg.param("seed_master")))
            ct.fit(xt, [r["epistemic_state"] for r in tr_t])
            acc_t = float(accuracy_score([r["epistemic_state"] for r in ood_t], ct.predict(vt.transform([r["prompt_text"] for r in ood_t]))))
            per_track_shortcut[trk] = round(acc_t, int(self.cfg.param("decimal_precision_digits")))

        # 4. Adversarial Validation AUC (AVAUC): public_dev vs ood_stress AND canonical vs adversarial perturbations
        avauc_dev_vs_ood = self._run_avauc([r["prompt_text"] for r in dev_rows], [r["prompt_text"] for r in ood_rows])
        p0_texts = [r["prompt_text"] for r in pub_rows if r["perturbation_id"] == "P0_CANONICAL"]
        adv_texts = [r["prompt_text"] for r in pub_rows if r["perturbation_tier"] == "adversarial_ood"]
        avauc_p0_vs_adv = self._run_avauc(p0_texts, adv_texts[: len(p0_texts)])

        # 5. Perturbation invariance across matched P0..P7 twins + Zero-PII check
        by_base: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for row in twin_rows:
            by_base[row["base_case_id"]].append(row)
        invariance_failures = 0
        for base_id, group in by_base.items():
            verdicts = {g["expected_verdict"] for g in group}
            metrics = {g["expected_metric"] for g in group}
            viols = {g["expected_violations_json"] for g in group}
            vetoes = {g["expected_vetoes_json"] for g in group}
            if len(verdicts) != 1 or len(metrics) != 1 or len(viols) != 1 or len(vetoes) != 1:
                invariance_failures += 1

        pii_patterns = [re.compile(pat) for pat in self.cfg.grid["pii_forbidden_patterns"]]
        pii_hits = 0
        for row in all_rows + twin_rows:
            text = row["prompt_text"]
            for pat in pii_patterns:
                if pat.search(text):
                    pii_hits += 1

        prec = int(self.cfg.param("decimal_precision_digits"))
        gates = {
            "disjoint_split_leakage_zero": total_leaks == 0,
            "entropy_balance_verified": min_ent >= float(self.cfg.param("min_entropy_ratio")),
            "shortcut_immunity_verified": ood_shortcut_acc <= float(self.cfg.param("max_shortcut_ood_accuracy")),
            "perturbation_invariance_verified": invariance_failures == 0 and len(by_base) > 0,
            "zero_pii_verified": pii_hits == 0,
        }
        report = {
            "audit_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "total_records_audited": len(all_rows) + len(twin_rows),
            "disjoint_entity_leakage_count": total_leaks,
            "split_entity_counts": {k: len(v) for k, v in sorted(split_entities.items())},
            "normalized_entropy_by_split": entropies,
            "shortcut_attacker_tfidf": {
                "public_dev_accuracy": round(dev_shortcut_acc, prec),
                "ood_stress_accuracy": round(ood_shortcut_acc, prec),
                "ood_max_allowed": float(self.cfg.param("max_shortcut_ood_accuracy")),
                "per_track_ood_accuracy": per_track_shortcut,
            },
            "adversarial_validation_auc": {
                "public_dev_vs_ood_stress": avauc_dev_vs_ood,
                "canonical_p0_vs_adversarial_p3_p7": avauc_p0_vs_adv,
            },
            "perturbation_invariance": {
                "matched_twin_groups": len(by_base),
                "invariance_failures": invariance_failures,
            },
            "pii_hits": pii_hits,
            "gates": gates,
            "all_gates_passed": all(gates.values()),
        }
        indent_n = int(self.cfg.math_val("json_indent"))
        out_path = Path(self.cfg.runtime("telemetry_dir")) / "anti_overfitting_audit_v2.json"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=indent_n), encoding="utf-8")
        return report


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    config = UniversalGridConfig(
        root / "config" / "synthetic_forge_grid.json",
        root / "config" / "universal_domain_tracks_payload.json",
    )
    print(json.dumps(UniversalAntiOverfitAuditor(config).run_audit(), indent=int(config.math_val("json_indent"))))
