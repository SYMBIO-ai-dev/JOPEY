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
