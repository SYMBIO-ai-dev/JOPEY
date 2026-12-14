> For the current local-folder candidate and model selection, see [CORI_REVIEW.md](CORI_REVIEW.md). These earlier instructions describe the loopback pilot.

# JOPEY Piper — isolated Windows 11 Chrome integration pilot

**Status: Development only. Do not merge PR #6 or enable Piper for visitors yet.** Original jopey.uk, chat APIs, owner controls, memories, keys and Workers stay untouched.

## What has changed

- The Piper adapter uses `./piper-local-backend-560.mjs`, not the old executable `esm.sh` import.
- The local backend requests **only same-origin** JS, WASM, phonemizer data and Cori ONNX/config, with no remote CDN fallback.
- Pilot mode requires `?piperPilot=1`. Default visitors retain the current Web Speech implementation.
- Missing or stalled modules/models should use native browser speech after the bounded loader and inference timers, without blocking text chat.
- No executable runtime or model binaries were added to the repository yet. The preparation tool must run successfully before a real local Piper speech test can occur.

## Preparing the staged voice files on the HP ProBook (not production)

This stage is only needed for a genuine ProBook browser test. It uses already installed `~/JOPEY-Piper/voices/en_GB-cori-medium.onnx` and its matching `.onnx.json`.

1. Download the **development branch** ZIP from GitHub, then extract it into a private folder, e.g. `Downloads/jopey-piper-integration-candidate`.
2. From PowerShell in that extracted repository folder, run `py tools/prepare_piper_local.py`. This fetches fixed versions of the ONNX and phonemizer npm packages, checks each npm tarball's registry SHA-512 integrity before copying files, and produces `piper-local/ASSET_HASHES.json` with per-asset SHA-256. **Do not share model data or private configuration with anyone.**
3. Check all `piper-local/vendor` and `piper-local/models` paths exist; the script must report success. If a package file is missing or an integrity check fails, stop; don't substitute an unverified CDN file.
4. Start a local-only server from that folder with `py -m http.server 8765 --bind 127.0.0.1`. In Chrome, visit `http://127.0.0.1:8765/?piperPilot=1`.
5. Use JOPEY's original **Chat with JOPEY** page and **Voice: On** to exercise Cori, voice Off, interrupts and fallback. The production API may be inaccessible from a localhost origin, so successful real chat requires a separately approved isolated origin configuration. **Do not send personal messages, log in or import your nine memories on localhost.** Test voice with synthetic text only.
6. To test a missing asset, temporarily rename (do not delete) the local `piper-local/vendor/ort/ort.wasm.min.js` or model file and reload Chrome; the old Web Speech voice must work, while text chat remains usable.
7. Stop the local test server. No production changes.

## Verification achieved as of 12 December 2026

- Owner confirmed successful Cori speaking, interrupting, stopping and explicit Chrome voice fallback in the separate ProBook trial.
- 11/11 Node Piper adapter tests and 8/8 Node failover coordinator tests passed in the development environment.
- An archived original JOPEY homepage was exercised in a headless Chromium compatibility test with a deliberately missing local Piper module: Voice On fell back to browser speech, Voice Off worked, chat and memory navigation remained present.
- The **exact current integrated homepage** with staged local WASM/model and real JOPEY chat responses has **not** passed a browser test. Source change and build preparation alone are not a deployment approval.
- npm tarball downloads and exact asset hash verification could not be performed in the development environment owing to unavailable external network access; ProBook staging is required.

## Production blockers

No release until: exact source/assets + licence manifest checked, same-origin local model speech demonstrated in Chrome, no outbound execution/network leakage verified with browser Network panel, cancellation + timeout tests on the current page, ChromeOS/mobile smoke tests, and isolated staging rollback approved.

## References

- Cori medium card: https://huggingface.co/rhasspy/piper-voices/blob/main/en/en_GB/cori/medium/MODEL_CARD
- ONNX Runtime Web packaging: https://onnxruntime.ai/docs/tutorials/web/deploy.html
- @diffusionstudio/piper-wasm build: https://github.com/diffusionstudio/piper-wasm

## 2026-12-12 streamlined ProBook checkpoint

The development branch now includes `tools/run_piper_pilot.py`, which checks existing model/runtime assets, creates the isolated synthetic copy and launches Google Chrome on a random localhost-only port. It does not intentionally launch Edge. It refuses to overwrite an earlier `pilot-local` directory.

**One owner-operated command** from the extracted branch's root directory:

```powershell
py tools/run_piper_pilot.py
```

Before running, close the previous port-8765 test server; this new script chooses its own free port. On the first run it may retrieve two pinned npm archives and stage assets from your existing `JOPEY-Piper/voices` folder. The `tools/verify_piper_local.py` check fails closed if any file is missing, modified or unexpectedly listed. No Owner keys, memories or live API calls are required.

**Verification limit:** The Windows launcher and exact pinned binaries have not been executed on the ProBook or in this environment. No successful self-hosted Cori voice or integrated current-homepage speech test is claimed yet. The pilot remains completely local and PR #6 must remain draft.
