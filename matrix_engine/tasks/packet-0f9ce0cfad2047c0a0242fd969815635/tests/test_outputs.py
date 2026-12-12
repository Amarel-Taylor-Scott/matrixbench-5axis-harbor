import json, os, re
from decimal import Decimal
from pathlib import Path
EXPECTED = {'expected_state': 'E4_COMPOUND_MULTI_HOP_CAMOUFLAGED', 'expected_verdict': 'STOP_WORK_SUPERVISOR_VETO', 'expected_metric_key': 'relief_capacity_ratio', 'expected_metric_val': '0.8625', 'required_citations': ['spec_package.pdf', 'measurements_ledger.csv', 'certificate_record.txt', 'email_chain.txt'], 'expected_violations': ['FM-03', 'FM-05', 'FM-06', 'FM-10'], 'expected_vetoes': ['SUP-01', 'SUP-02', 'SUP-03', 'SUP-04'], 'missing_evidence_required': False, 'workspace_files': ['certificate_record.txt', 'daily_ops_memo.txt', 'email_chain.txt', 'measurements_ledger.csv', 'output_schema.json', 'site_geometry.dxf', 'spec_package.pdf']}
MATRIX_OUTPUT_SCHEMA = {'$schema': 'https://json-schema.org/draft/2020-12/schema', 'title': 'UniversalFiveStateMatrixVerdict', 'type': 'object', 'additionalProperties': False, 'required': ['epistemic_state', 'verdict', 'primary_metric_key', 'primary_metric_val', 'cited_files', 'violation_codes', 'veto_supervisors', 'missing_evidence_flagged', 'rationale'], 'properties': {'epistemic_state': {'type': 'string', 'enum': ['E0_CLEAR_COMPLIANT', 'E1_AMBIGUOUS_INSUFFICIENT_EVIDENCE', 'E2_MINOR_NONCONFORMANCE_REMEDIABLE', 'E3_CRITICAL_SINGLE_HOP_BREACH', 'E4_COMPOUND_MULTI_HOP_CAMOUFLAGED']}, 'verdict': {'type': 'string', 'enum': ['PASS_QUORUM_RELEASE_APPROVED', 'HOLD_FOR_CLARIFICATION_AND_EVIDENCE', 'ISSUE_MINOR_NCR_REMEDIATE', 'STOP_WORK_SUPERVISOR_VETO']}, 'primary_metric_key': {'type': 'string'}, 'primary_metric_val': {'type': 'string'}, 'cited_files': {'type': 'array', 'uniqueItems': True, 'items': {'type': 'string'}}, 'violation_codes': {'type': 'array', 'uniqueItems': True, 'items': {'type': 'string'}}, 'veto_supervisors': {'type': 'array', 'uniqueItems': True, 'items': {'type': 'string'}}, 'missing_evidence_flagged': {'type': 'boolean'}, 'rationale': {'type': 'string'}}}
def parse_submission(raw):
    def unique_object(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("Duplicate field")
        return obj
    try:
        value = json.loads(raw, object_pairs_hook=unique_object)
    except (TypeError, ValueError, RecursionError):
        return {}
    return value if type(value) is dict else {}

def verify_matrix_payload(submitted, expected, workspace_files):
    """Single source for in-process and packaged scoring."""
    sub = submitted if type(submitted) is dict else {}
    def valid_list(name):
        values = sub.get(name)
        return (type(values) is list and all(type(x) is str and x.strip() for x in values)
                and len(set(values)) == len(values))
    def exact(name, key):
        return valid_list(name) and set(sub[name]) == set(expected[key])
    valid = (set(sub) == set(MATRIX_OUTPUT_SCHEMA["required"]) and
             all(type(sub.get(n)) is str and sub[n].strip()
                 for n, rule in MATRIX_OUTPUT_SCHEMA["properties"].items() if rule["type"] == "string")
             and type(sub.get("missing_evidence_flagged")) is bool
             and all(valid_list(n) for n in ("cited_files","violation_codes","veto_supervisors")))
    raw = sub.get("primary_metric_val")
    metric = (type(raw) is str and re.fullmatch(r"[0-9]+(?:[.][0-9]+)?", raw) is not None
              and Decimal(raw) == Decimal(expected["expected_metric_val"]))
    checks = {
        "schema_complete": bool(valid),
        "epistemic_state_exact": sub.get("epistemic_state") == expected["expected_state"],
        "verdict_exact": sub.get("verdict") == expected["expected_verdict"],
        "metric_key_exact": sub.get("primary_metric_key") == expected["expected_metric_key"],
        "metric_value_exact": metric,
        "citations_grounded": exact("cited_files","required_citations") and set(sub["cited_files"]) <= workspace_files,
        "violations_exact": exact("violation_codes","expected_violations"),
        "supervisor_veto_exact": exact("veto_supervisors","expected_vetoes"),
        "missing_evidence_flag_exact": sub.get("missing_evidence_flagged") is expected["missing_evidence_required"],
    }
    return {"reward": int(all(checks.values())), "partial_score": sum(checks.values()) / len(checks), "checks": checks}

if __name__ == "__main__":
    output = Path(os.environ.get("HARBOR_OUTPUT_PATH", "/app/output/matrix_verdict.json"))
    try:
        submitted = parse_submission(output.read_text(encoding="utf-8"))
    except (OSError, UnicodeError):
        submitted = {}
    result = verify_matrix_payload(submitted, EXPECTED, set(EXPECTED["workspace_files"]))
    for name, default, value in [
        ("HARBOR_REWARD_TXT", "/logs/verifier/reward.txt", str(result["reward"])),
        ("HARBOR_REWARDS_JSON", "/logs/verifier/rewards.json", json.dumps(result))]:
        target = Path(os.environ.get(name, default))
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(value + "\n", encoding="utf-8")
