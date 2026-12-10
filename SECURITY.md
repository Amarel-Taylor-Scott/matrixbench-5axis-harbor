# Security & Responsible Disclosure Policy

## Supported Versions

Active `main` branch releases and tagged publications for `matrixbench-5axis-harbor` are monitored and patched continuously.

## Reporting a Vulnerability, PII Finding, or Holdout Leak

Please do **not** open a public GitHub issue for security vulnerabilities, accidental credential exposure, personally identifiable information (PII) findings, or benchmark contamination reports.

Send a private report to **`taylor@teleionlabs.com`** (CC `amarel.taylor.s@gmail.com`) with:

1. Affected repository (`Amarel-Taylor-Scott/matrixbench-5axis-harbor`), file path, and commit SHA.
2. Minimal reproduction steps or exact hash/pattern match.
3. Expected severity and suggested remediation if available.

## Response Targets

- **Initial acknowledgment:** Within 48 hours.
- **Triage and remediation plan:** Within 5 business days.
- **Critical credential, container-escape, or PII removal:** Prioritized for immediate hotfix.

## Repository-Specific Scope

This policy covers Harbor 0.20.0 task containers, verifier isolation logic, synthetic data generators, and sealed holdout separation boundaries.
