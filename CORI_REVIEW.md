# CORI on the simplified homepage · 14 December 2026

**Private pilot only. Keep draft #6 unmerged.** This record supersedes earlier pilot notes where they differ. The homepage uses the public site's existing browser voice outside an explicit 127.0.0.1 pilot. No binaries are published. A public query parameter cannot activate CORI.

## Evidence

The deployed homepage and main at b3982d409e58dec3df944cd8ebefc225ff634d03 shared Git blob 40116788e681a0585ed19bf4eb08e4d82c26f258. Changes are limited to speech routing and cancellation, including submission, Voice Off, stopping conversation and page exit. The simplified markup, styles and owner logic are preserved. No live account or Worker tests were performed.

Earlier Windows ProBook listening and audit evidence remains in PIPER_VISITOR_SAFETY_GATE.md. The original eight asset hashes are needed to establish equivalence. Do not regenerate the original manifest.

The isolated Chromium 133 Linux run used the real model, phonemizer and ORT, the homepage addChatMessage route, synthetic replies and an instrumented native API. Playback advanced, interruption paused old audio, Stop paused the replacement, two successive replies completed and cancellation before module load prevented synthesis. Thirteen observed requests stayed on loopback. No CSP violations occurred before the deliberately blocked external fetch. Simulated mobile, CrOS, 4 GiB and missing-model paths reached native speech. Remote-only voices fell back to text. Physical speakers, production network policy and complete browser egress remain unverified. The private test omits Turnstile and the external journal. Browser recognition is outside this test. Do not enter private data.

Run python tools/build_piper_synthetic_home.py in a fresh checkout with matching piper-local assets, then python test/cori_browser.py with Playwright Chromium installed. The existing Windows runner is for listening. Keep synthetic data only. Asset substitution plus a rewritten local manifest was rejected by the repository lock.

## Redistribution decision

* tools/cori-lock.json fixes npm tarball SRI and SHA-256 and all eight extracted or copied assets. Both tarballs were checked. ONNX Runtime Web 1.17.3 requires MIT notices and third-party inventory before redistribution.
* [Cori medium v1.0.0](https://huggingface.co/rhasspy/piper-voices/tree/v1.0.0/en/en_GB/cori/medium) is the tested pair. The [card](https://huggingface.co/rhasspy/piper-voices/blob/v1.0.0/en/en_GB/cori/medium/MODEL_CARD) credits LibriVox source recordings and points to Bryce Beattie. Dataset status alone does not establish weights permissions. Preserve card and confirm model grant. The newer main card references a different dataset, CC BY 4.0 and Piper 1.5+. Never substitute it silently.
* @diffusionstudio/piper-wasm 1.0.0 declares MIT. Its shipped README builds rhasspy/espeak-ng and wide-video/piper-phonemize from unpinned shallow clones using Emscripten 3.1.47. The five-file archive lacks corresponding source and complete notices. [eSpeak NG](https://github.com/espeak-ng/espeak-ng) includes GPLv3 code. Obtain matching source and build scripts or rebuild from pinned source with a reviewed distribution plan, including language data and applicable [GPL section 6](https://www.gnu.org/licenses/gpl-3.0.en.html#section6) obligations. Do not publish the combined bundle on the wrapper licence alone.
* A release needs reviewed same-origin hosting, immutable integrity enforcement in the browser and isolation from authenticated page data. The local verifier and CSP test alone do not implement these production safeguards. Confirm cold load, privacy, device behaviour and explicit owner approval before activation.

## Recovery

For this candidate, reverse-applying the index diff restored the live bytes, SHA-256 e48fcda4656edf1cd05e6720786b50960b8c0f999b6023a939b992b2039a9870. No live rollback was required. If subsequently merged as a merge commit, revert that merge on a recovery branch with git revert -m 1 MERGE_SHA, review the diff and verify the homepage hash before publishing. Use git revert SHA for a squash. Reconcile intervening changes first. No Worker rollback is involved.
