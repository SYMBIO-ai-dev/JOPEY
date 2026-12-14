> Current review and release decision in [CORI_REVIEW.md](CORI_REVIEW.md). Earlier observations below are historical.

# JOPEY Piper browser voice: privacy, licence, compatibility and failover gate
Date: 2026-12-12. Status: **PRODUCTION BLOCKED** (draft pull request #6, not merged).

## Source and architecture reviewed
- Candidate voice adapter: `piper-voice-560.mjs`, importing a remote copy of `@realtimex/piper-tts-web@1.1.1` from esm.sh.
- Backend: WebAssembly / ONNX Runtime and a downloaded Cori medium model. Browser-published runtime references third-party hosts including jsDelivr and Hugging Face.
- Initial Owner ProBook Windows 11 / Chrome standalone prototype: owner confirmed Cori audible. Follow-up local adapter test: owner confirmed new-reply interruption, Stop, and existing Chrome voice button function.
- This confirms the standalone test and local controls **only**; no live website or mobile-device compatibility is established.

## Privacy conclusion
Published library code describes speech inference locally, but the exact remote JavaScript and all transitive runtime assets **have not been pinned, independently hashed and fully inspected**. Treat external executable module delivery as a privacy and supply-chain risk. Do not send visitor chat data through the candidate in production until vendored, hashed runtime source/assets and restricted network behavior are tested. Never log visitor text; never connect voice module to auth, memories or keys.

## Voice model and engine licensing
The Cori medium voice card currently specifies **CC BY 4.0** for a Hi-Fi Multi-Speaker dataset basis; verify and preserve the model version, author attribution, legal notice and original licence link before packaging/distributing model files. The maintained Piper engine project uses **GPL-3.0-or-later**, with separate dependency/library licences; review distribution obligations before publishing combined assets. Legacy/older model card descriptions are not a substitute for a frozen exact-version licence manifest. Licence review is not complete.

## Compatibility matrix
- Windows 11 HP ProBook, Chrome: Owner-reported working Cori speech, stop, interruption and Chrome fallback (separate harness).
- Integrated JOPEY code in Chrome: **not yet executed against live chat**.
- Chromebook ChromeOS, Android Chrome, iOS Safari, Firefox, low-memory devices: **not tested**. General ONNX Runtime Web compatibility alone is not an acceptance test.
- Performance, first-load model size, caching, offline behavior and accessibility must be measured per browser before wide default rollout.

## Failover improvements implemented in this draft
- Native Web Speech remains default unless `?piperPilot=1` is explicitly used.
- Dynamic module import bounded to 12 seconds; failure uses native browser speech.
- Model/engine synthesis bounded to 12 seconds by a cancellation-aware coordinator, falling back to native speech on failure, including stale worker results.
- Stop/interruption invalidates old generations to suppress stale audio; the browser voice is retained and the chat UI's network path is unchanged.
- Offline Node fault injection for 8 coordinator cases passed on 2026-12-12 (success, loader error, inference error, timeout, late loader, cancellation, playback error, superseded request).
- Existing 11 adapter tests were authored earlier; not re-executed during this audit. Do not confuse static/source tests with browser integration proof.

## Explicit remaining blockers
1. Verify and self-host/pin entire browser TTS dependency and voice model supply chain; inspect actual browser Network tab and CSP boundaries.
2. Complete exact-model CC BY attribution and compatibility/licence manifest.
3. Test integrated JOPEY voice, first-load and failure fallback in Chrome, Chromebook and representative mobile browsers, including low-memory and accessibility cases.
4. Verify bounded timeout and no late overlaps with real network failures and blocked downloads.
5. Do not merge/activate PR #6 until gates pass; keep jopey.uk and current browser voice unchanged.

## 2026-12-12: same-origin-only development correction
- Replaced the remote esm.sh import in `piper-voice-560.mjs` with a relative `./piper-local-backend-560.mjs` import. The latter contains **no external URL** and requires model, ONNX WASM runtime, phonemizer JavaScript/WASM/data from the same origin.
- Added `tools/prepare_piper_local.py` for the owner's Windows ProBook. It pins `onnxruntime-web@1.17.3` and `@diffusionstudio/piper-wasm@1.0.0`, verifies downloaded npm tarball SHA-512 SRI, copies the existing Cori model, and records SHA-256 per staged asset. It refuses overwrite and cleans up on failure. **The assets have not been fetched or staged in this development environment.** No external executable script is loaded by the new adapter *source*, but a complete bundled runtime is not yet present.
- Cori's exact `en/en_GB/cori/medium/MODEL_CARD` at Hugging Face main describes LibriVox source recordings with **public-domain** dataset licensing and a Cori Samuel vocal credit. Earlier audit's CC BY claim appears to conflate Cori with a different dataset revision; preserve the actual MODEL_CARD of any downloaded model and verify its precise version, provenance and other bundled components' licences. See https://huggingface.co/rhasspy/piper-voices/blob/main/en/en_GB/cori/medium/MODEL_CARD
- **Important:** no full browser playback or production network inspection has yet been completed with these self-hosted assets. The live JOPEY site remains unchanged and regular visitors keep Chrome's voice. No production release approval follows from these source changes.

## 2026-12-12 — Owner-observed ProBook Chrome local playback acceptance

Owner directly confirmed the following against the isolated original JOPEY homepage (`pilot-local/?piperPilot=1`), after correcting `piper-fallback-560.mjs` in the actual served `pilot-local` directory:

1. **Cori British voice heard**, rather than Chrome fallback.
2. **Interrupt** stopped the first synthetic reply and began a new one.
3. **Stop** ended local Cori playback.

Earlier Chrome `Illegal invocation` came from calling unbound `setTimeout` / `clearTimeout` functions as coordinator object methods. The corrected wrappers use `globalThis.setTimeout` and `globalThis.clearTimeout`. Owner's original root file had been patched, but the served `pilot-local/piper-fallback-560.mjs` remained older until direct correction with backup. The current GitHub draft has the corrected coordinator and regression test.

**Evidence scope:** user-observed Windows 11 / Google Chrome browser playback in local synthetic replica; no independently captured browser trace or original owner's private data. Do not claim live chat API integration, external-network isolation, Chromebook/Android/iOS compatibility, final licence clearance, public CDN independence, or production readiness. No live production deployment or memory changes made.

## 2026-12-12 — Network isolation test preparation, not yet a browser pass

- Added `piper-network-audit.html` in the draft branch and packaged it into the synthetic-homepage builder. The page exercises a fixed synthetic phrase, records browser resource paths, same-origin checks, CSP violations and capability metadata, and exports a local JSON result. No credentials, original memories or private conversation text are needed.
- Independent offline review confirmed that `piper-local-backend-560.mjs` uses relative same-origin URLs with `fetch` credentials omitted and no direct external JS imports; fixed npm runtime versions and local file hashes remain part of the staging manifest.
- A standalone audit ZIP was created with a strict CSP; JavaScript module syntax validation and ZIP integrity verification succeeded. **The attempted independent headless Chromium localhost run was blocked by `ERR_BLOCKED_BY_ADMINISTRATOR`, so no actual browser network-isolation pass is claimed.**
- Windows Chrome owner-observed Cori speech, interruption and stop passed earlier. Browser request capture remains pending. Physical Chromebook, Android Chrome, iOS Safari and Firefox compatibility remain untested; emulators alone will not clear device acceptance.
- No production merge or activation; zero new paid infrastructure.

## 2026-12-12 — Owner-provided Windows Chrome network audit result

The owner ran the isolated `JOPEY-Piper-Network-Audit-v2` page at `http://127.0.0.1:8765` and supplied the full JSON report. **Owner-reported local audit: PASS** with `status=wav_playing`, `verdict=LOCAL_AUDIT_PASS`, `durationMs=2564`, `unexpectedOrigins=[]`, `blockedByCsp=[]` and `wavBytes=143916`. User agent: Windows NT 10.0 / Chrome 159.0.0.0; capabilities: WASM true, SIMD true, threads false, deviceMemoryGB 8, CPU threads 12, OPFS true.

All 13 recorded requests/events used origin `http://127.0.0.1:8765`: local backend module; ONNX Runtime JS; phonemizer JS; Cori configuration and ONNX model; ONNX SIMD WASM; phonemizer WASM and data; and local favicon. No private chat text or owner authentication used by this test.

**Evidence boundary:** The owner-provided report verifies only the audit page's observed browser resource timings, instrumented fetch attempts and CSP notifications within this single session. It is not a full network packet capture, nor an independent reproduction, nor proof of all runtime paths or all-device isolation. The current report does not independently verify prevention of all possible outbound channels. Further cold-cache, negative-control, low-memory, accessibility and physical other-device runs are pending. Do not lift production gate yet.
