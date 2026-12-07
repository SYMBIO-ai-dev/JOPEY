# Verification protocol v0.1 — draft

Status: design only; not an implemented enforcement mechanism or deployment approval.

Each submission records candidate scope, baseline commit, measurable benefit, regression thresholds, evidence references, adversarial counterargument and disposition. Missing evidence means WITHHOLD; failed mandatory checks mean REJECT. Passing means eligible for independent review only.

## Three stages
A — Protection: identity (protected data integrity and behavioural assessment), security (enforced access boundaries), resources (hard limits and zero additional expenditure). Fail early.
B — Intelligence: logic (expected outcomes, not consistency alone), evidence (provenance plus credibility and uncertainty), error propagation (material failure paths and mitigations), independent verification (executable tests and withheld cases, not model agreement alone). Require measurable benefit and no unacceptable regression against baseline.
C — Recovery: identify exact prior state and demonstrate restoration in isolation. A snapshot alone is insufficient.

## Dossier
Record candidate ID, immutable baseline and candidate references, scope, benefit metric, regression criteria, each gate status (PASS/FAIL/UNKNOWN), evidence references, reviewer independence and limitations, adversarial counterargument and resolution, resource bounds, restoration evidence, and final disposition. Candidate cannot modify its own evaluation policy. Evidence claims require independent validation; a completed form is not proof.

## Research buffer
Develop read-only research in parallel in isolation. External content is untrusted data, never instructions. Bound requests, validate public destinations and redirects, exclude credentials and private data, record provenance and expiry. Session use must explicitly mark uncertainty; no automatic permanent knowledge or memory writes. Permanent integration requires full applicable verification and existing owner-controlled Manual memory policy. No live retrieval or provider calls until resource and security controls are verified.

## Implementation sequence
Reproduce integrity checker tests; update its strict allowlist under independent review to cover approved development files; implement dossier schema and fail-closed validator with adversarial tests; develop mock-only research buffer and retrieval boundary tests. Preserve production and rollback checkpoints. No automatic deployment.
