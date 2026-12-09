# GitHub Skills, Anti-Slop Tools, and Evaluation Ecosystem Radar (December 9, 2026)

Live GitHub repository survey (`design-audit/github_skills_and_repos_radar_20261209.json`) covering design systems, anti-AI-slop writing/HTML guards, context engineering frameworks, and containerized agent evaluation harnesses.

## 1. Design tokens & anti-AI-slop UI skills
| Repository | Stars | Practical integration for Teleion Labs & MatrixBench |
|---|---:|---|
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | 124,382 | Design vocabulary and polish/critique/harden loop (already installed locally as `impeccable-design-polish`) |
| [google-labs-code/design.md](https://github.com/google-labs-code/design.md) | 29,825 | Formal YAML + Markdown `DESIGN.md` token & WCAG contrast linter (`npx @google/design.md lint DESIGN.md`) |
| [ehmo/slopkit](https://github.com/ehmo/slopkit) | 118 | Dual anti-slop skill suite separating shipped-prose cleanup (`slopbeth`) from conversation hygiene (`slopgent`) |
| [h3nryprod01/design-taste](https://github.com/h3nryprod01/design-taste) | 115 | Frontend taste synthesis combining Emil Kowalski interaction rules with editorial minimalism |
| [Gesso-Build/skills](https://github.com/Gesso-Build/skills) | 96 | Deterministic HTML/CSS critique encoding 73 visual slop guards (mirrors our `PublicCopyAndDesignGate` pytest) |

## 2. Writing, prose, and link verification tools
| Repository | Stars | Practical integration |
|---|---:|---|
| [lycheeverse/lychee](https://github.com/lycheeverse/lychee) & [lychee-action](https://github.com/lycheeverse/lychee-action) | 4,194 / 536 | Async Rust link checker for GitHub Actions CI across all READMEs, datasheets, and preprints |
| [errata-ai/vale](https://github.com/errata-ai/vale) | — | Deterministic prose linter supporting Google Developer Documentation Style Guide + custom banned-word rules |

## 3. Context engineering, refinement, and knowledge graphs
| Repository | Stars | Practical integration |
|---|---:|---|
| [yamadashy/repomix](https://github.com/yamadashy/repomix) | 29,763 | Packs clean public repositories into single reviewer-friendly context bundles |
| [muratcankoylan/Agent-Skills-for-Context-Engineering](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering) | 18,506 | Modular `SKILL.md` context-window hygiene and multi-agent memory patterns |
| [NousResearch/autoreason](https://github.com/NousResearch/autoreason) | 612 | Ground-truth Critic -> Author -> Synthesizer -> Blind CoT Judge paper refinement loop (used in our PDF review) |
| [keli-wen/agentic-harness-patterns-skill](https://github.com/keli-wen/agentic-harness-patterns-skill) | 312 | Harness engineering patterns for permissions, memory, and multi-agent verification |
| [cloud-rebellion/second-brain-for-claude](https://github.com/cloud-rebellion/second-brain-for-claude) | 13 | Reference pairing Karpathy-style `llm-wiki` Markdown KBs with `graphify` AST knowledge graphs |

## 4. Containerized benchmark & evaluation harnesses
| Repository | Stars | Practical integration |
|---|---:|---|
| [EleutherAI/lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness) | 14,631 | Broadest open-source LLM evaluation harness (thin YAML/Python adapter makes MatrixBench widely runnable) |
| [harbor-framework/harbor](https://github.com/harbor-framework/harbor) | 7,879 | Core container format used natively (`0.20.0`) by MatrixBench and Kaggle Benchmarks |
| [UKGovernmentBEIS/inspect_ai](https://github.com/UKGovernmentBEIS/inspect_ai) | 3,484 | UK AISI evaluation framework (thin `@task` adapter lets safety institutes run MatrixBench directly) |
| [harbor-framework/terminal-bench](https://github.com/harbor-framework/terminal-bench) & [terminal-bench-science](https://github.com/harbor-framework/terminal-bench-science) | 1,215 / 1,029 | Canonical Harbor reference benchmarks for terminal and scientific workflow tasks |
| [Kaggle/kaggle-benchmarks](https://github.com/Kaggle/kaggle-benchmarks) | 212 | Official Kaggle Benchmarks Python SDK for hosted leaderboards and trajectory logging |

Back to [Index](index.md).
