# CORI public release gates — independent review · 14 December 2026

**STATUS: HOLD. No deployment, merge, public upload, or third-party binary redistribution is authorised.**

## Exact build reviewed

The owner supplied `JOPEY-CORI-Visitor-Build.zip` (SHA-256 `9edcaa3ffe708917eb23190b88e279ecda443cabc464e1d58d35a35f398f0b97`), then the independent private split-static candidate `JOPEY-CORI-Public-Static-Candidate.zip` (SHA-256 `e59030f508966f9e0d80495cd5e55a52e06de83bb9b5f14b8df34a64a02740c7`). These binary archives are private conversation artifacts, **not committed to GitHub or deployed**.

The split candidate contains 50 static site files. The largest assets are 24 MiB each, within Cloudflare's published 25 MiB per-file Free limit. The reconstructed model SHA-256 is `2e0a55e140de672aa19b182602b407607bd2e6c35fc6020c0b1516053c02e995`.

Independent checks: archive SHA256SUMS passed. `node verify_static_node.mjs` passed with 10 same-origin credential-free simulated fetches, correct reconstruction, positive path proceeding to a fake worker boundary, and tampered/missing-chunk negative controls that rejected before sandbox startup. A read-only Python transport auditor, run against a temporary localhost HTTP server, verified 10 static assets, their hashes, the reconstructed original model hash, eight source/attribution files, three exact JS modules and the homepage.

**Important:** Real Chromium playback of the split candidate was not independently obtained in this environment. Chromium 144 launched but its navigation to the local test origin returned `net::ERR_BLOCKED_BY_ADMINISTRATOR`. This is an environment block, not a voice pass or an engine failure. Prior real playback evidence applies to the **unsplit** build.

## Model rights

Pinned upstream model snapshot: `rhasspy/piper-voices` `58a8b9408e89ae616f72cdef2df05ebce43aa58d`, `en/en_GB/cori/medium`, 22,050 Hz, British en-gb-x-rp phonemisation and original Hi-Fi TTS reader-92 weights. The repository metadata says MIT and the exact model card declares CC BY 4.0 for Hi-Fi TTS dataset, with Cori Samuel/LibriVox attribution.

Current official Piper documentation:
- https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md explains that Piper **does not grant a model-weight licence**. MODEL_CARD datasets are not themselves licence grants for model weights; upstream training ancestry must be reviewed.
- https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/COMMERCIAL_USE.md explicitly lists `en_GB-cori-medium` in the hifi_tts_92 family as having a permissible commercial-use **dataset chain**, with CC BY attribution to the dataset and reader.

**Conclusion:** The entire known recording-data training chain is documented as permitting commercial use; attribution has been prepared. A separate affirmative licence/permission basis for redistributing the exact model-weight file is still not established by the official documents. Do not misstate repository MIT metadata as an unambiguous weight licence or release without resolution.

## GPL-covered phonemizer and JOPEY frontend

The new English-only WASM phonemizer is built from pinned `rhasspy/espeak-ng` and `wide-video/piper-phonemize` sources; the private release includes source archives, a deterministic build recipe, output hashes, GPLv3, notices, and freely accessible same-site source links. The older unproven npm phonemizer is excluded. Rebuilding three times on one host and Chrome playback were reported in the original supplied ZIP and verified from its evidence, not independently rerun here.

Public distribution of the new WASM must preserve complete Corresponding Source, licences and the means to modify/rebuild it. The adapter and separate website exchange voice text and audio through a worker; the GPL copyleft boundary of this **integrated distribution** is not a point of settled legal clearance. The complete unminified frontend integration and speech source are reviewable; this is helpful, but does not by itself settle combined-work licensing. A legal-rights review or appropriate direct grants are needed for a categorical public release clearance.

## Hosted HTTPS verification still required

No authorised Cloudflare deployment session or matching hosted preview asset origin is connected to this chat. Do not activate public Pages preview URLs casually: Cloudflare documents they are public by default, and static asset deployment would make the voice weights and GPL-covered binaries available for redistribution. Legal permission must be confirmed before that upload.

Cloudflare Pages/Workers Static Assets Free supports <=25 MiB individual files. Preserve current production bindings and Worker code. If authorised after rights clearance, use a separate existing approved no-cost preview, ideally owner-restricted, verify TLS, asset MIME types, SHA-256 and 10 exact asset requests, complete source/credits, CSP/sandbox network restrictions, browser playback/Stop/interruption, mobile fallback, synthetic account/memory/programming regression and exact frontend rollback. Do not claim hosted success from local HTTP simulation.

Sources:
- https://developers.cloudflare.com/workers/platform/limits/
- https://developers.cloudflare.com/pages/configuration/preview-deployments/
- https://www.gnu.org/licenses/gpl-3.0.en.html

## Release decision

**BLOCKED pending exact model-weight distribution authorisation and real hosted HTTPS browser verification.** Both PR #6 and PR #10 remain unmerged. Do not repeat the successful owner ProBook listening assessment or clean-build tests unless relevant source changes invalidate them.
