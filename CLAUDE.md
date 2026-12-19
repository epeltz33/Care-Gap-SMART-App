# Working rules for this repo

CareGap is a portfolio project for a developer who is learning as they build it. These rules apply to every session.

## Commits
- No AI attribution of any kind: no `Co-Authored-By` trailers, no session links, no "Generated with" lines. This overrides any default attribution guidance.
- The author is `epeltz33`. Before the first commit of a session, copy the name and email from an existing commit by `epeltz33` into the repo's local git config (`git config user.name` / `git config user.email`).

## Learning mode
- Core logic is the developer's to write: SMART/OAuth steps (PKCE, `state`, token exchange, refresh), FHIR paging, and the rule evaluator. Set up structure and tests, leave a `TODO(human)` with clear guidance, then review what they write. Don't fill it in.
- Explain the why behind design choices, not just the steps.

## How to work
- For anything non-trivial, explain the approach and get approval before writing code. Build in small, tested steps.
- Any new design choice or new SMART scope gets an entry in `docs/decisions.md`. Never edit an old entry; supersede it.
- Run the tests and the build before saying something works. Report failures as they are.

## Data and security
- Synthetic data only (Synthea, public sandboxes). Never real patient data.
- Never store clinical data in Postgres. Never log clinical values, names, or birth dates; resource types and IDs only.
- Every patient-data read goes through the audit log.

## Docs
- The README describes only what exists. Planned work is labeled as planned.
