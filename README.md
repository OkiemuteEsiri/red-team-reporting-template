# Red Team Reporting and Remediation Evidence Engine

Produces an evidence-based finding register and verifies whether each reported remediation is eligible for closure.

## Problem and scope

A technical finding is not closed merely because a ticket says fixed. This assessment distinguishes risk acceptance, remediation claimed, retest failed and confirmed closure. It uses only invented finding and evidence identifiers.

## What the project demonstrates

The input contains findings with severity, owner, evidence IDs, remediation state and a retest record. A claimed fix requires a passing, independent and chronologically later retest to close. Accepted risk requires an approval reference and is kept separate from closure. All findings retain severity; results are sorted by identifier. The engine is not an authoritative CVSS calculator or a substitute for human risk acceptance.

## Architecture

```text
Invented local JSON fixture -> strict schema validation -> assessment logic -> deterministic JSON report
                                  |                           |
                                  +------ unit tests ---------+
```

- `src/analysis.py`: domain-specific assessment.
- `src/core.py`: shared fail-closed validation of strings, identities, structures and timestamps.
- `src/cli.py`: bounded local JSON ingestion and deterministic reporting.
- `data/synthetic.json`: reproducible invented scenario.
- `reports/example-output.json`: actual output generated from the fixture.
- `tests/test_analysis.py`: positive, negative, and boundary tests.
- `docs/methodology.md`: input contract, limitations and revalidation.
- `.github/workflows/ci.yml`: least-privilege checks with pinned action commits.

## Run locally

Requires Python 3.12+, no third-party packages or network access.

```bash
python -m unittest discover -s tests -v
python -m src.cli data/synthetic.json
```

The CLI exits 2 on invalid input. A successful assessment does not imply that every control passes; inspect the JSON result. This is an offline engineering demonstration, not production penetration testing.

## Method and limitations

See [methodology](docs/methodology.md) and the [generated sample report](reports/example-output.json). All evidence is fictional; no employer/customer data or live targets are included. Validation of the input is not validation of the real world. Authorization decisions, real evidence and risk acceptance remain human responsibilities.
