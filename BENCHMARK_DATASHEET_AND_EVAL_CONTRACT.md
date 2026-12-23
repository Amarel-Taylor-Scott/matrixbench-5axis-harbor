# FieldOps evaluation contract

The public development suite contains 30 synthetic Harbor tasks. Each family varies evidence across five conditions. A clear record, a missing record, a clerical issue, one critical finding and multiple critical findings require different actions.

## What goes to the agent

Use the instruction and the workspace files only. The full checkout includes solutions, manifests, tests and telemetry for reproduction. Those files reveal answers. Never mount the checkout as an agent workspace.

## What earns a reward

Each task accepts one JSON object. All nine checks must pass. The scorer compares the schema, evidence state, verdict, metric name, decimal value, required filename set, violation codes, supervisor vetoes and missing-evidence flag. Duplicate keys and additional fields are invalid. The rationale must be present. It is not scored for factual support. The instruction names the files to cite, so a matching filename set shows only that the model followed it. It establishes no claim about the quoted passage.

An absent reward is an infrastructure failure. A valid zero is a scored response. Keep those states separate when integrating a new runner.

## Interpreting a run

The [revised pilot](telemetry/packet_diagnostic_v21.json) reports one final response per model and task. Failed requests were retried, with counts retained. The extra diagnostic removes only one complete outer Markdown fence. Provider responses can change. File searches, visual reasoning and real-world compliance were outside this run.

Check [runtime observations](traces/packet_controls_v21.json) separately. The earlier 30-task trace and earlier cloud results refer to a different packet edition. A configured outcome in an old simulation cannot establish live containment.

## Split and safety

Every task in this repository is public. The proposed private set has yet to be authored. Group families, templates and related entities before splitting. Keep cases synthetic, review label leakage, and withhold private records from cloud calls. Direct questions about scope to the [research library](https://benchmarks.teleionlabs.com/papers/#library).
