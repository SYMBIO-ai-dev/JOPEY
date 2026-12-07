# Phase 16.5 — Development automation foundation

Status: preparation; no production activation authorised.

Accepted frontend commit: f6cb26a4d2b2d6e8b5080f8e8bee178f4f5cf339
Accepted Worker: 434f446f-15a7-464f-a8ea-09be582f7bd8
Rollback frontend: d93018ef682d85c3969e8e19fa464c58b00b02d0

## Invariants
- Preserve identity, original nine memories, encryption keys and Manual memory mode.
- No additional expenditure, live AI calls or production changes without explicit approval.
- Treat internet content and generated code as untrusted; no secrets in research or test environments.
- Candidate code must not modify the identity boundary, verification policy or deployment authority.
- Independent tests and rollback evidence required before activation.

## Work queue
1. Inventory source and existing tests; locate Worker source and accepted offline archives.
2. Establish a dependency-minimal offline test runner and protected-path checks.
3. Verify hosting, CI and internet retrieval quotas and hard spending boundaries before enabling remote execution.
4. Build a read-only research adapter with bounded requests, public destination validation, provenance and prompt-injection tests.
5. Build source comprehension and sandboxed candidate generation; measure external model dependence.
6. Independently assess candidates; produce reviewable patches without automatic production deployment.

## Evidence rules
Distinguish executed tests from planned tests and owner confirmations from independent evidence. Record failures and blocked checks. Never claim self-programming or provider independence before demonstration.

Owner involvement is reserved for genuine access, spending, identity or production approval gates.
