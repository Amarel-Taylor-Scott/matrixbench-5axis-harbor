"""Measure the difference between naming a file and supporting a claim with a line."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import runpy

ROOT = Path(__file__).resolve().parents[1]


def unique_support(documents, reference, evidence):
    """An exact, unambiguous line for a known, annotated fact. No fuzzy matching."""
    if type(evidence) is not dict or evidence != reference:
        return False
    name, text = evidence.get("file"), evidence.get("line")
    if type(name) is not str or type(text) is not str or not text.strip():
        return False
    doc = documents.get(name)
    return type(doc) is str and doc.splitlines().count(text) == 1


def inspect(root=ROOT):
    spec = json.loads((root / "matrix_engine/config/probe_grid.json").read_bytes())
    source = root / "telemetry/packet_diagnostic_v21.json"
    results = json.loads(source.read_bytes())
    saved = json.loads((root / "telemetry/packet_replay_v21.json").read_bytes())
    cases = root / "harbor_tasks_public_30"
    rows = []
    name = spec["source_file"]
    for task in sorted(cases.glob("packet-*")):
        verifier = runpy.run_path(str(task / "tests/test_outputs.py"))
        expected = verifier["EXPECTED"]
        assert name in expected["required_citations"]
        body = (task / "environment/workspace" / name).read_text()
        matches = [line for line in body.splitlines() if line.startswith(tuple(spec["prefixes"]))]
        assert len(matches) == 1
        line = matches[0]
        reference = {"file": name, "line": line}
        altered = body.replace(line, "", 1)
        checks = {k: unique_support({name: text}, reference, reference)
                  for k, text in {"original":body, "deleted":altered, "repeated":body+"\n"+line,
                                  "reordered":"\n".join(reversed(body.splitlines()))}.items()}
        assert checks == {"original":True, "deleted":False, "repeated":False, "reordered":True}
        scores = []
        for record in results["records"]:
            if record["slug"] != task.name:
                continue
            raw = saved["final"][record["request_sha256"]]
            assert sha256(raw.encode()).hexdigest() == record["output_sha256"]
            answer = verifier["parse_submission"](raw)
            def score(candidate, contents):
                return verifier["verify_matrix_payload"](candidate, expected, set(contents))["reward"]
            # v2.1 passes names only. These two mappings differ in one document, never in their keys.
            original = dict.fromkeys(expected["workspace_files"], "")
            original[name] = body
            assert score(answer, original) == record["reward"]
            entry = {"model":record["model"],"strict":record["reward"]}
            if entry["strict"]:
                without = [f for f in answer["cited_files"] if f != name]
                entry.update(no_name=score(dict(answer, cited_files=without), original),
                             no_line=score(answer, dict(original, **{name: altered})),
                             generic_reason=score(dict(answer, rationale=spec["placeholder"]), original))
            scores.append(entry)
        assert len(scores) == len(results["summary"])
        rows.append({"slug":task.name,"source":body,"line":line,"checks":checks,"scores":scores})
    total = Counter()
    for row in rows:
        for score in row["scores"]:
            total.update({k:v for k,v in score.items() if k != "model"})
    assert len(rows)*len(results["summary"]) == results["expected"]
    return dict(protocol=spec["protocol"],input_sha256=sha256(source.read_bytes()).hexdigest(),
                totals=dict(total),records=rows)


if __name__ == "__main__":
    print(json.dumps(inspect(), indent=1))
