# RBZ defect resolution register

Static review of supplied v0.4 parts 1–3. No executable verification claimed. Candidate incomplete; do not deploy. Each item remains open until reproducible tests establish correction.

| ID | Defect | Required regression check |
|---|---|---|
| R01 | Distinct unverified origins imply corroboration | Two fabricated origins never establish independent evidence |
| R02 | Corroboration ignores context | Different contexts cannot support the same scoped claim |
| R03 | Confidence range removed | Reject negative and greater-than-one confidence |
| R04 | Individual field byte limits removed | Reject oversized fields before unnecessary processing |
| R05 | Optional context compatibility lost | Omitted/None context accepted; invalid falsy types rejected |
| R06 | Boolean clock accepted | Reject bool at every clock read |
| R07 | Clock reversal and expiry overflow | Fail closed on backward or invalid time and nonfinite expiry |
| R08 | Shared-state locking incomplete | Concurrent insertion, retrieval, purge, clear and reporting preserve invariants; no deadlocks |
| R09 | Purge return count lost | Return exact number removed, including zero |
| R10 | Renamed payload counter compatibility | All methods use consistent counter; clear resets it |
| R11 | Caller confidence untrusted | No confidence value grants authority or promotion |
| R12 | Session identifier is not isolation | No claim of security isolation without external capability boundary |

Development lesson: acknowledgment and comments are not proof of correction. Preserve existing safeguards and API contracts; test each defect and regression before acceptance. Prior reported test counts are not acceptance evidence without reproducible artifacts. This register is a public-safe development record, not runtime memory. No production or identity changes authorized.
