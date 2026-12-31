# Methodology and trust boundaries

## Assessment objective

A technical finding is not closed merely because a ticket says fixed. This assessment distinguishes risk acceptance, remediation claimed, retest failed and confirmed closure. It uses only invented finding and evidence identifiers.

## Input contract

Each finding includes a unique ID, title, severity, owner, evidence reference, state, remediation timestamp, retest status, retest time, tester, and risk acceptance reference.

See the exact worked example in `data/synthetic.json`. Object fields are explicit; unknown fields, invalid enumerations, duplicate IDs and malformed values are rejected. The CLI accepts at most 2 MB of local JSON. The output is deterministic and has no external data dependencies.

## Evaluation and revalidation

The input contains findings with severity, owner, evidence IDs, remediation state and a retest record. A claimed fix requires a passing, independent and chronologically later retest to close. Accepted risk requires an approval reference and is kept separate from closure. All findings retain severity; results are sorted by identifier. The engine is not an authoritative CVSS calculator or a substitute for human risk acceptance.

1. Review the fictional input and run the CLI.
2. Compare the output to the committed example.
3. Change one synthetic control or evidence state and rerun the documented tests.
4. Review remaining gaps with an authorized human owner; record independent verification evidence where applicable.

## Trust boundaries and limitations

- Inputs are local, synthetic data; no network connections, shell commands, deployment or live tests.
- The analysis checks modeled assertions and cannot establish whether a real approval, control, evidence file or remediation is valid.
- IDs are intentionally fictional labels, not sensitive personal data.
- The generated sample is illustrative, not a claim about a real employer or engagement.
- The CLI prints results to stdout; do not enter real credentials or client evidence.
