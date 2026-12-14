# CORI visitor public static build — 14 December 2026

**No deployment or merge authorised.** The complete binary candidate is held privately as the conversation attachment `JOPEY-CORI-Public-Static-Candidate.zip`, SHA-256 `e59030f508966f9e0d80495cd5e55a52e06de83bb9b5f14b8df34a64a02740c7`. The ZIP is **not** stored in this GitHub repository.

## Evidence independently checked

- Received `JOPEY-CORI-Visitor-Build.zip` containing a rebuild of the GPL-covered phonemizer, corresponding pinned source archives, build scripts, notices, source links, and original model.
- All entries listed in the original SHA256SUMS verified. All eight original logical assets matched their manifest. Both source tarballs matched `sources.sha256`, and the three rebuilt phonemizer files matched `outputs.sha256`.
- Model retains exact SHA-256 `2e0a55e140de672aa19b182602b407607bd2e6c35fc6020c0b1516053c02e995` and size 63,221,984 bytes.
- A private static-asset adaptation split it into three chunks of 25,165,824, 25,165,824, and 12,890,336 bytes, below Cloudflare's per-file 25 MiB limit. Each part gets a separate hash, and the browser loader re-verifies the reconstructed original model SHA-256.
- All final JS syntax checks passed. A local Python HTTP server transferred all 10 physical assets with expected sizes and hashes.
- An independent Node/WebCrypto simulated same-origin browser route accepted all valid parts through the sandbox-initialisation boundary and rejected altered/missing parts before sandbox execution. Cleanup passed.

## Important verification limits

- The original attached ZIP **reported** three matching same-host builds, 12/12 British phoneme comparisons, real Chromium 133 loopback playback, Stop, replay, corruption rejection, 34 checked licence/source links, and public upstream asset comparisons. These results were not all independently reproduced.
- Independent Chromium 144 navigation in this environment was **blocked by administrator** at loopback; therefore no completed real Chromium test of the **split** candidate and no public HTTPS test is claimed.
- The vendor source and notices are present, but legal redistribution terms of the exact CORI weights and integration with JOPEY remain to be resolved independently.
- The current runtime still falls back on mobile/ChromeOS, rather than proving CORI on all visitor devices.
- Neither this branch nor PR #6 is deployable without final rights review, real hosted split-asset browser tests, compatibility/rollback review, and explicit owner approval.

**Do not claim production readiness or merge based on synthetic browser tests.** No Worker, database, memories, Manual memory mode or credentials changed.
