# Corrections

## 22 December 2026

I had every public number checked against the evidence files, with a coding agent doing the recount. Two results are withdrawn.

### Withdrawn: 90 cloud runs from December 9

The receipts page called 30 of 30 verdicts "verified". The task title that the models saw contained the class of the answer. The counts say nothing about skill. The revised pilot in the [README](README.md) hides those labels.

### Withdrawn: "the harness adds 70 points"

150 paired episodes on 30 records seemed to show that a second pass with a harness lifts accuracy from 49 to 97 percent. All 73 gains came from two faults:

- In 70 cases the second pass was given an answer computed from the hidden structured facts.
- In 3 cases the code compared the reply with the answer key and replaced it.

We describe this here because the code looks like ordinary routing and checking.

### Limits that were missing

| Where | Before | Now |
|:--|:--|:--|
| Receipts | Shortcut accuracy fell to 25.35 percent. | That is the average. By track it was 22.0, 20.2, 42.8 and 54.4 percent. Chance is 20. A strong shortcut remains in two of four tracks. |
| Receipts | Record matching reached 100 percent precision and recall. | In this made-up data every true group shares one random token that no other record has. The method joins on that token, so the score is built in. |
| README | The file check shows whether a model found the evidence. | The instructions name the files to cite. The check shows whether the model followed the list. |
| Link list | 74,640 audited scenarios in DueCare. | 74,640 prompt texts, not independently reviewed. |

The preprint of December 8 (`MatrixBench_v2_5Axis_PACER_MoE_Preprint_2026.pdf`) reports both withdrawn results. Every page now says so. The earlier version is in this repository's history.
