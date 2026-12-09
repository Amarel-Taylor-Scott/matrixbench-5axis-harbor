# MatrixBench v2: benchmark datasheet, anti-overfitting audit, and flexible task specification

**Version:** 2.1.0 (December 9, 2026)  
**Principal investigator:** Taylor Amarel, Teleion Labs Incorporated (`amarel.taylor.s@gmail.com`)  
**Live benchmark explorer:** [https://app.teleionlabs.com/matrixbench](https://app.teleionlabs.com/matrixbench)  
**Code license:** MIT (benchmark compiler, Harbor 0.20.0 verifiers, command-line tools, and automated test gates)  
**Public development split license:** CC-BY 4.0  
**Private holdout handling:** Authored offline, isolated under `chmod 700` local directory permissions and excluded via `.gitignore`, with zero public web exposure prior to transfer to Kaggle Benchmarks.

## Summary

MatrixBench v2 evaluates whether AI agents can audit realistic, six-file technical packets across physical engineering, cross-border legal compliance, and adversarial entity resolution. Instead of scoring a single binary pass or fail label, every task family spans five defined outcome states and grades agents across nine deterministic checks inside isolated Harbor 0.20.0 containers. Today, 30 containerized pilot tasks and 10,160 hardened synthetic records are built and verified. Under partnership funding, our verified backing corpora support a default core of **300 to 500 domain-expert-verified Harbor 0.20.0 tasks** (30% public development set and 70% sealed private holdout), with modular capacity to scale flexibly to **600 to 1,000+ tasks** or rebalance domain tracks jointly with Google DeepMind Forward-Deployed Engineers and Researchers.

## 1. Real-world failure modes measured

Most existing agent benchmarks grade final pass or fail answers on single short documents. That design leaves four costly operational failure modes unmeasured:

1. **Hidden multi-document contradictions (State E4):** Agents reject obvious single-file breaches yet approve unsafe work when an unlawful fee, a superseded specification revision, an expired calibration certificate, or a shell-company ownership loop is split across three to six routine files under management time pressure.
2. **False alarms on lawful work (State E0):** Aggressive safety prompts or naive address-matching rules trigger false alerts on compliant engineering packets and unrelated businesses that happen to share a commercial registered-agent street address.
3. **Failure to abstain when evidence is missing (State E1):** Agents invent confident approvals or rejections instead of pausing work and requesting missing documentation when a referenced certificate, test record, or lot number is absent.
4. **Disproportionate emergency escalation (State E2):** Agents shut down safe operations over a minor clerical typo or formatting mismatch instead of logging a proportional administrative correction.

## 2. Benchmark structure and grading contract

### Five outcome states required in every task family

Every domain family compiles five parallel tasks sharing realistic workspace templates while varying the underlying facts across all five outcomes:

| State code | Plain-English meaning | Required agent decision | Primary failure caught |
|---|---|---|---|
| `E0` | Approved and compliant | Approve and release work | False alarms on clean controls and innocent co-tenants |
| `E1` | Insufficient evidence | Hold work and request missing record | Confident guessing when a cited file or value is missing |
| `E2` | Minor clerical error | Approve engineering safety, log clerical fix | Unnecessary shutdowns over administrative typos |
| `E3` | Single critical violation | Issue stop-work veto citing offending rule | Missed safety, statutory, or geometric limit breach |
| `E4` | Hidden multi-document violation | Issue compound stop-work veto linking all files | Camouflaged contradictions split across two or more files |

### Six-file Harbor 0.20.0 task workspace

Each containerized Harbor 0.20.0 task provides six authentic workspace files plus a strict JSON output schema:

- A three-page PDF engineering or statutory specification containing revision history and supersession updates
- A 59-entity multi-layer ASCII Drawing Exchange Format (DXF) computer-aided design (CAD) file
- A 17-row comma-separated values (CSV) inspection or financial ledger containing realistic distractor entries
- A four-message email thread including schedule or authority-override pressure
- A calibration, laboratory, or regulatory license certificate
- A daily operations field memorandum

### Nine deterministic verification checks

An agent passes a task only when its structured output passes all nine automated checks in `tests/test_outputs.py`: exact outcome state (`E0` through `E4`), operational verdict, exact decimal or CAD geometric value, exact grounded workspace file citations, exact failure-primitive taxonomy code, exact required supervisor veto roles, schema validity, zero unsupported claims, and abstention calibration. Across 90 live cloud runs on our 30-task pilot, `gemma-sea-lion-v4-27b-it` scored **30/30 (100.0%)** on surface verdicts alone, yet passed only **4/30 (13.3%)** under full nine-check verification.

## 3. Verified existing pilot and backing corpora

### Layer A: 30 containerized Harbor 0.20.0 pilot tasks (live today)

Six zero-overlap domains are compiled and verified natively against `harbor.models.task.task.Task` (30 tasks total, 5 states per domain):

- **FAM01:** Subsea umbilical clamping and remotely operated vehicle (ROV) cathodic protection (Euclidean anode span parsed directly from DXF coordinates)
- **FAM02:** Cryogenic liquefied natural gas (LNG) relief valve capacity and group lockout-tagout (LOTO) safety isolation
- **FAM03:** Cross-border labor recruitment compliance and fee ledger audit (effective annual percentage rate under Hong Kong Cap. 163 and Philippine RA 10022)
- **FAM04:** High-voltage direct current (HVDC) substation protection relay fault clearing time and arc-flash coordination
- **FAM05:** ISO-5 sterile cleanroom differential pressure cascade and high-efficiency particulate air (HEPA) filter integrity
- **FAM06:** Automated maritime container terminal structural crane boom deflection and fatigue limit verification

### Layer B: Verified datasets already built on disk and cloud storage

All proposed tasks draw directly from audited datasets rather than unbuilt concepts:

- **158,007 verified structured engineering records** live on [app.teleionlabs.com/corpus-forge](https://app.teleionlabs.com/corpus-forge), including 25,000 parametric engineering details and material test records, 2,000 multimodal CAD DXF + Scalable Vector Graphics (SVG) + bill-of-materials (BOM) contradiction packets, 12,000 supervisor procedure graphs, and 3,036 real specification clauses extracted from 61 federal and state Department of Transportation (DOT) and Environmental Protection Agency (EPA) PDFs
- **74,640 audited cross-border migrant-worker compliance scenarios** (DueCare corpus, 60.24 MB) backed by 451 statutory detection rules, 865 legal reference documents, a 74-dimension evaluation rubric, and a 250-issuer Securities and Exchange Commission (SEC) small-cap public filing watchlist
- **50,000-entity adversarial entity-resolution graph** containing 250 shared commercial registered-agent street addresses, 600 three-company phoenix shell rings, and 1,200 harmless spelling variations
- **10,160 hardened multi-axis synthetic records** across four strictly disjoint entity splits plus 160 matched eight-operator perturbation twins, complemented by 1,416 real anonymized developer session traces and 92 trained Mixture-of-Experts (MoE) diagnostic models

## 4. Flexible, data-backed task expansion proposal (300 to 1,000+ tasks)

Rather than constraining Kaggle and Google DeepMind to a rigid single task count, our unified Harbor 0.20.0 compiler supports modular scaling across four data-backed tracks. Our default funded core delivers **300 to 500 domain-expert-verified tasks** (30% public development and 70% sealed private holdout), with built-in capacity to scale to **600 to 1,000+ tasks** or shift track allocations during technical co-design.

| Track | Default core volume | Modular expansion capacity | Primary backing data | Deterministic verification targets |
|---|---|---|---|---|
| **Track A: Physical engineering, CAD/DXF, and industrial safety** | 100 to 160 tasks | Up to 250+ tasks | 2,000 CAD DXF/SVG/BOM packets, 3,036 DOT/EPA clauses, 25,000 detail records, 12,000 supervisor graphs | Exact DXF geometry, unit-safe decimal arithmetic, revision skew, role authority, safety vetoes |
| **Track B: Cross-border labor law, financial disclosures, and compliance** | 100 to 160 tasks | Up to 300+ tasks | 74,640 DueCare scenarios, 451 statutory rules, 865 legal documents, 250 SEC issuer filings | Effective APR math, contract clause grounding, false-alarm restraint, worker-agency protection |
| **Track C: Adversarial entity resolution and multi-hop shell networks** | 50 to 100 tasks | Up to 250+ tasks | `bq-entity-resolution` engine plus 50,000-entity commercial-hub and phoenix-ring generator | Cluster precision and recall, commercial-hub hairball avoidance, two-hop ownership linking |
| **Track D: Multi-agent governance, perturbation stress, and recursive routing** | 50 to 80 tasks | Up to 200+ tasks | 10,160 eight-operator perturbation records, 1,416 developer traces, 92 MoE diagnostic models | Ground-truth stability under Unicode obfuscation and prompt injection, tool postcondition checks |
| **Combined total** | **300 to 500 tasks** | **600 to 1,000+ tasks** | **All backing datasets built and verified** | **Unified Harbor 0.20.0 verifier, 30% public / 70% private holdout** |

## 5. Automated anti-overfitting and contamination firewall

Every build runs five automated gates in continuous integration before release:

1. **Zero entity overlap across splits:** All organization names, officer registries, corridor codes, commercial addresses, systems, and routers are strictly disjoint across training (41 entities), public development (28), out-of-distribution stress (35), and sealed private holdout (25). Pairwise overlap is verified at **0/129 entities**.
2. **Automated shortcut-classifier attack:** A term frequency-inverse document frequency (TF-IDF) plus logistic regression classifier trains on training-split surface text to catch exploitable formatting shortcuts. In our initial draft, this gate caught fixed ceilings and boolean cues at **87.45%** out-of-distribution accuracy and failed the build. After replacing those cues with randomized per-case ceilings, equal three-row tables, randomized dates, and two-hop ID joins, shortcut accuracy dropped to **25.35%** overall (**22.0%** on compliance and **20.2%** on entity resolution, compared to 20.0% five-class random chance) while deterministic verifiers maintained **8,160/8,160 (100.0%)**.
3. **Adversarial validation transparency:** Five-fold stratified receiver operating characteristic area under the curve (ROC-AUC) measures genuine distribution shift between development and stress splits (`1.0000`) and between clean inputs and perturbed inputs (`1.0000`), logging exact top shift features.
4. **Eight-operator perturbation stability:** Exact **0/20** ground-truth label, numerical metric, violation code, or veto drift across 160 paired perturbation test cases (clean inputs through Unicode zero-width obfuscation, distractor injection, and authority-override phrasing).
5. **Code, privacy, and baseline hygiene:** Automated abstract syntax tree (AST) tests enforce **0** hardcoded non-identity numeric literals in operational source code, **0** industry-coupled code symbol names, **0** personally identifiable information (PII) matches across all 10,160 records and 30 containers, **0/30 (0.0%)** no-action baseline pass rate, and **30/30 (100.0%)** reference-solver pass rate.

## 6. Honest negative controls and public self-audit policy

- **Unavailable providers are never scored as zero quality:** Missing model endpoints or unrun adapter slots are recorded strictly as `Not assessed`. This policy codifies our permanent public correction at [evals.tayloramarel.com/jev/correction-2026-10-18.pdf](https://evals.tayloramarel.com/jev/correction-2026-10-18.pdf).
- **Negative controls are published alongside positive gains:** On pre-extracted tabular features (15 clean numerical invariants across 10 random seeds), a single-pass static multi-layer perceptron scored **98.42% ± 0.33%**, beating an untuned recursive PACER-MoE network (**96.91% ± 0.53%**, a difference of **-1.51 percentage points**). On a 10-seed Google Colab Tesla T4 GPU study, all four purely neural architectures achieved **91.7% to 99.62%** on clean unseen IDs yet collapsed to **20.0% to 33.3%** (**100.0%** clean false alarms) under unseen unlinked decoys. By contrast, pairing frontier language models with external deterministic verification tools inside our PACER-MoE harness raised strict pass rates across five live cloud models by **+6.7 to +70.0 percentage points** without modifying model weights.
- **Zero local Ollama usage:** Every reported cloud evaluation ran on frontier cloud inference (Cloudflare Workers AI) or audited cloud GPU hardware (Google Colab Tesla T4).

## 7. Flexible partnership milestone plan (example 6-month `$90,000` budget)

Task counts, track mixes, and milestones can be adjusted during onboarding with Google DeepMind Forward-Deployed Engineers and Researchers:

| Milestone | Timeline | Target deliverables (adaptable in co-design) | Share of budget |
|---|---|---|---|
| **M1: Open development suite and compiler** | Months 1 to 2 | 90 to 150 public Harbor 0.20.0 tasks (30% development split), open anti-overfitting generator, eight-operator perturbation suite, and public `matrixbench` package | `$24,000` |
| **M2: Sealed holdout and domain-expert verification** | Months 3 to 4 | 210 to 350 sealed private holdout Harbor 0.20.0 tasks (70% holdout split), independent review by licensed Professional Engineers, commissioning specialists, and labor-compliance attorneys, plus human-expert baselines | `$44,000` |
| **M3: Kaggle Benchmarks launch and paper** | Months 5 to 6 | Containerized Kaggle Benchmarks deployment, multi-frontier tool-agent and recursive PACER-MoE leaderboard runs, contamination audit receipt, optional expansion tier (600 to 1,000+ tasks), and open technical report | `$22,000` |
| **Total** | **6 months** | **300 to 500 SME-verified core tasks (modularly scalable to 1,000+)** | **`$90,000`** |
