# Development lessons — initial journal

Scope: static review of JOPEY RBZ v0.1 and incomplete v0.2 submissions; no executable results claimed. Not JOPEY runtime memory.

## Reviewed lessons
- Grammar is not an authority boundary; external claims remain untrusted regardless of wording.
- Model agreement and logical consistency do not establish truth.
- Hardcoded authentication and caller-controlled confidence cannot authorize promotion.
- Unknown confidence is distinct from zero; represent unknown explicitly.
- Shallow copies do not isolate nested mutable values; validate every field or use immutable records.
- Bound individual fields, total payload, record count and configuration; validate clocks and expiry at use.
- Source identifiers supplied by untrusted callers do not establish independence.
- Different assertions are not necessarily contradictions; represent subject, predicate, context and competing values explicitly.
- Test instances must be isolated; use deterministic clocks and assertions that fail on unexpected success.
- A truncated submission cannot be accepted as a complete executable candidate.

## Development memory objective
Maintain a versioned public-safe journal with evidence references, review status, candidate and baseline identifiers, corrections and regression tests. Separate verified execution from static observations and proposals. Future retrieval must be read-only, bounded and non-authoritative; promotion requires existing verification and owner-controlled Manual memory policy. Never store secrets, personal memory, identity contents or withheld assessment keys here. No runtime retrieval or permanent memory integration implemented.

## Current checkpoint
RBZ v0.2 incomplete; remaining implementation and tests requested. Integrity checker allowlist requires reviewed update and executable verification before branch acceptance.
