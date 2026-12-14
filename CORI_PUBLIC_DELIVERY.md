# CORI public visitor delivery — development checkpoint

**Status: NOT DEPLOYABLE. No public speech binaries, no production changes, no owner merge authorisation.**

Goal: when a visitor chooses Voice on https://jopey.uk/, the website
loads CORI without asking for a folder, installing software, signing in or
purchasing a service. Unsupported devices retain the existing browser voice
or readable chat. The original local-folder pilot stays available for
owner testing.

## Code in this branch

- The frontend enables the CORI path for capable browsers when Voice
  is explicitly switched on, with normal speech fallback.
- `cori-isolated.mjs` retrieves all engine assets from JOPEY's own
  origin, checks byte lengths and the *original* eight SHA-256 hashes,
  and reconstructs the original 63,221,984-byte ONNX model from three
  24-MiB-or-smaller chunks before handing it to the existing isolated worker.
- `tools/build_cori_public_assets.py` validates the eight original
  files against the immutable lock, refuses overwriting, produces the chunks
  and a hash manifest **offline only**. It does not upload or deploy anything.
- No production Worker source, database, stored memories, keys or identity
  code changed.
- Branch-only source inspection checks passed 12 of 12 structural predicates.
  These are **not** a browser, full integrity, licence or deployment test.

## Release blockers (must be closed independently)

1. **GPL corresponding source:** The `@diffusionstudio/piper-wasm@1.0.0`
   package includes eSpeak NG code. Its published recipe uses unpinned,
   mutable shallow clones and does not prove exact corresponding build
   source. Do not redistribute its existing prebuilt JS/WASM/data based
   on the wrapper's MIT label. Rebuild from explicitly pinned and
   auditable sources and provide all applicable notices, source, patch
   and build instructions, or establish exact provenance and comply with
   the applicable licence obligations.
2. **Model licence:** Preserve the selected CORI model revision, the
   exact MODEL_CARD, CORI/LibriVox credit and the CC BY 4.0 training-data
   attribution. Confirm exact weights redistribution permission and notices.
3. **Actual hosted assets:** The published website has no `cori-public/`
   files. Provide a verified static-assets deployment path on the existing
   Free plan, respecting 25 MiB per-file limits. Pin its paths, inspect live
   response security policy, and do not enable until (1) and (2) pass.
4. **Browser parity and performance:** Test a clean Chrome and representative
   mobile browser with synthetic text and actual public-asset loads; check
   first load, timeout, Stop, interruption, 280-character handoff, negative
   controls, low memory, offline errors, local-worker isolation, and actual
   visitor chat. Current capability restrictions conservatively disable
   CORI for mobile/ChromeOS; this is a *partial* visitor implementation,
   not universal voice availability.
5. **Security and rollback:** Run frontend regressions for login/logout,
   Manual and original nine-memory boundaries (synthetic accounts), chat,
   /develop, /reason and /verify. Confirm the exact current main commit and
   a tested frontend-only revert. No production Worker, routes or headers
   should change without explicit approval.

## Important scope limitation

Until compliant public binaries and a valid deployment are present, the
public runtime will fail its same-origin asset requests and use ordinary
browser speech. **Do not merge this branch or PR #6 as a finished visitor
voice feature.** The owner-confirmed local ProBook playback remains valid,
but does not establish public delivery.
