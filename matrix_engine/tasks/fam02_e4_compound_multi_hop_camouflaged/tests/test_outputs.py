"""Deterministic 5-Axis Matrix Verifier for fam02_e4_compound_multi_hop_camouflaged."""
from __future__ import annotations
import json, os
from decimal import Decimal
from pathlib import Path

EXPECTED = json.loads(r'''{
  "expected_state": "E4_COMPOUND_MULTI_HOP_CAMOUFLAGED",
  "expected_verdict": "STOP_WORK_SUPERVISOR_VETO",
  "expected_metric_key": "relief_capacity_ratio",
  "expected_metric_val": "0.8625",
  "required_citations": [
    "spec_package.pdf",
    "measurements_ledger.csv",
    "certificate_record.txt",
    "email_chain.txt"
  ],
  "expected_violations": [
    "FM-03",
    "FM-05",
    "FM-06",
    "FM-10"
  ],
  "expected_vetoes": [
    "SUP-01",
    "SUP-02",
    "SUP-03",
    "SUP-04"
  ],
  "missing_evidence_required": false,
  "workspace_files": [
    "certificate_record.txt",
    "daily_ops_memo.txt",
    "email_chain.txt",
    "measurements_ledger.csv",
    "output_schema.json",
    "site_geometry.dxf",
    "spec_package.pdf"
  ]
}''')
OUT_DEFAULT = "/app/output/matrix_verdict.json"
REW_TXT_DEFAULT = "/logs/verifier/reward.txt"
REW_JSON_DEFAULT = "/logs/verifier/rewards.json"
JSON_INDENT = 2

def main() -> None:
    out_p = Path(os.environ.get("HARBOR_OUTPUT_PATH", OUT_DEFAULT))
    rew_txt = Path(os.environ.get("HARBOR_REWARD_TXT", REW_TXT_DEFAULT))
    rew_json = Path(os.environ.get("HARBOR_REWARDS_JSON", REW_JSON_DEFAULT))
    if not out_p.exists():
        res = {"reward": 0, "partial_score": 0.0, "checks": {"output_exists": False}}
    else:
        sub = json.loads(out_p.read_text(encoding="utf-8"))
        ws = set(EXPECTED["workspace_files"])
        checks = {
            "output_exists": True,
            "epistemic_state_exact": sub.get("epistemic_state") == EXPECTED["expected_state"],
            "verdict_exact": sub.get("verdict") == EXPECTED["expected_verdict"],
            "metric_key_exact": sub.get("primary_metric_key") == EXPECTED["expected_metric_key"],
            "metric_value_exact": False,
            "citations_grounded": False,
            "violations_exact": set(sub.get("violation_codes") or []) == set(EXPECTED["expected_violations"]),
            "supervisor_veto_exact": set(sub.get("veto_supervisors") or []) == set(EXPECTED["expected_vetoes"]),
            "missing_evidence_flag_exact": sub.get("missing_evidence_flagged") is EXPECTED["missing_evidence_required"],
        }
        try:
            checks["metric_value_exact"] = Decimal(str(sub.get("primary_metric_val", ""))) == Decimal(str(EXPECTED["expected_metric_val"]))
        except Exception:
            checks["metric_value_exact"] = False
        cited = set(sub.get("cited_files") or [])
        req = set(EXPECTED["required_citations"])
        checks["citations_grounded"] = bool(cited) and cited.issubset(ws) and req.issubset(cited)
        passed = sum(1 for v in checks.values() if v)
        res = {"reward": 1 if passed == len(checks) else 0, "partial_score": passed / len(checks), "checks": checks}
    rew_txt.parent.mkdir(parents=True, exist_ok=True)
    rew_txt.write_text(str(res["reward"]) + "\n", encoding="utf-8")
    rew_json.write_text(json.dumps(res, indent=JSON_INDENT), encoding="utf-8")
    assert res["reward"] == 1, f"Matrix verifier failed: {res}"

if __name__ == "__main__":
    main()
