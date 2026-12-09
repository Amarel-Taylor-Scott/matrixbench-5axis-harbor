# Humanizer Context for Teleion Labs & MatrixBench

Auto-loaded by the `humanizer` skill before auditing or rewriting any public webpage, README, datasheet, Kaggle application, or technical report.

## Voice profile
- **Register:** Standard Technical English (`--voice technical`), clear and unambiguous for researchers, engineers, domain experts, and grant reviewers.
- **Sentence discipline:** Direct active voice, concrete numbers over vague adjectives, one main claim per sentence, paragraphs capped at 2 to 4 sentences.
- **Headings:** Sentence case for all `H1` through `H3` page headings; Title Case for navigation labels only.

## Hard bans (fail closed in CI)
- **Zero em dashes (`—` or `&mdash;`):** Use commas, colons, periods, or parentheses instead.
- **Banned AI vocabulary:** `delve`, `tapestry`, `testament`, `underscore` (verb), `leverage` (verb), `multifaceted`, `realm`, `interplay`, `seamless`, `robust`, `foster`, `cutting-edge`, `world-class`, `state-of-the-art`, `game-changer`, `next-gen`, `unleash`, `elevate`, `in today's landscape`, `it's worth noting`.
- **Banned AI structures:** Contrast reveals (`It's not X, it's Y`, `Not just X, but Y`), self-answered colon hooks (`The catch?`, `The result?`), emoji bullet points, and vague qualifiers (`significantly`, `near-zero`, `sub-second`) when an exact number exists.

## Preferred unambiguous terminology
- Write **five outcome states (E0 through E4)** and define each in plain English rather than assuming readers know internal codes (`E0..E4`, `FM-01..12`, `SUP-01..06`).
- Spell out acronyms on first use: Computer-Aided Design (CAD), Drawing Exchange Format (DXF), Bill of Materials (BOM), Comma-Separated Values (CSV), Term Frequency-Inverse Document Frequency (TF-IDF), Personally Identifiable Information (PII), Annual Percentage Rate (APR), Department of Transportation (DOT), Environmental Protection Agency (EPA), Securities and Exchange Commission (SEC), Mixture of Experts (MoE), Profile-Adapt-Compute-Evaluate-Re-profile (PACER).
- Always pair percentages with exact numerators and denominators (`6/30 (20.0%)`, `30/30 (100.0%)`, `0/129`).
- Keep unavailable providers labeled strictly as `Not assessed` (never `0%`).
