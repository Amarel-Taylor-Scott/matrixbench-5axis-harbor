"""Rescore saved final answers with the packaged graders. Run only from a trusted clone."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy

ROOT = Path(__file__).resolve().parents[1]


def check(condition, label):
    if not condition:
        raise ValueError("Replay mismatch at " + label)


def digest(data):
    return sha256(data).hexdigest()


def replay_saved(root=ROOT):
    results = json.loads((root / "telemetry/packet_diagnostic_v21.json").read_bytes())
    saved = json.loads((root / "telemetry/packet_replay_v21.json").read_bytes())
    check(digest((root / "matrix_engine/src/universal_matrix_engine.py").read_bytes())
          == results["scorer_sha256"], "scorer")
    cases = root / "harbor_tasks_public_30"
    graders = {task.name: runpy.run_path(str(task / "tests/test_outputs.py"))
               for task in cases.glob("packet-*") if task.is_dir()}
    check(graders.keys() == saved["prompts"].keys(), "packet inventory")
    unseen = {(model, slug) for model in results["summary"] for slug in graders}
    check(len(unseen) == results["expected"] == len(saved["final"]), "count")
    scores = defaultdict(Counter)
    for record in results["records"]:
        slug, model = record["slug"], record["model"]
        check((model, slug) in unseen, "repeated or unexpected pair")
        unseen.remove((model, slug))
        content = saved["prompts"][slug]
        payload = {"temperature": results["temperature"],
                   "max_tokens": results["overrides"].get(model, results["max_tokens"]),
                   "messages": [{"role": "system", "content": results["system"]},
                                {"role": "user", "content": content}]}
        key = digest(model.encode() + json.dumps(payload, sort_keys=True).encode())
        check(key == record["request_sha256"], "request " + slug)
        raw = saved["final"][key]
        check(digest(raw.encode()) == record["output_sha256"], "answer " + slug)
        verifier = graders[slug]
        expected = verifier["EXPECTED"]
        files = set(expected["workspace_files"])

        def grade(answer):
            return verifier["verify_matrix_payload"](answer, expected, files)

        parse = verifier["parse_submission"]
        strict = grade(parse(raw))
        match = re.fullmatch(r"\x60{3}(?:json)?\s*\n(.+?)\n\s*\x60{3}", raw.strip(), re.I | re.S)
        diagnostic = grade(parse(match.group(1) if match else raw))
        check(strict["checks"] == record["checks"] and strict["reward"] == record["reward"], slug)
        check(diagnostic["checks"] == record["diagnostic"]["checks"] and
              diagnostic["reward"] == record["diagnostic"]["after_fence_removal"], slug)
        removed = 0
        if strict["reward"]:
            candidate = parse(raw)
            check(bool(candidate["cited_files"]), "empty citation list")
            candidate["cited_files"].pop()
            check(not grade(candidate)["reward"], "missing citation")
            removed = 1
        for scope in ("all", record["family_id"]):
            scores[(model, scope)].update(n=1, strict_verdict=int(strict["checks"]["verdict_exact"]),
                unwrapped_verdict=int(diagnostic["checks"]["verdict_exact"]), strict_pass=strict["reward"],
                unwrapped_pass=diagnostic["reward"], lost_pass_after_removing_source=removed)
    check(not unseen, "missing answers")
    return [dict(model=model, family=family, **counts) for (model, family), counts in sorted(scores.items())]


if __name__ == "__main__":
    print(json.dumps(replay_saved(), indent=1))
