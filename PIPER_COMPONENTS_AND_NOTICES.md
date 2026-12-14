> Current review and release decision in [CORI_REVIEW.md](CORI_REVIEW.md). Earlier observations below are historical.

# JOPEY Piper browser pilot — third-party components and release notices

**Development inventory, not a production licence certification.** Nothing in this document authorises activation of the live public website.

## Browser components

| Component | Version/identifier | Source | Licence / condition |
|---|---|---|---|
| JOPEY voice adapter and coordinator | Source in this branch | Original JOPEY project | Owner project licence |
| ONNX Runtime Web | **1.17.3** fixed npm package | https://www.npmjs.com/package/onnxruntime-web/v/1.17.3 | MIT; include required notice for redistribution. |
| Piper phonemizer WASM | **@diffusionstudio/piper-wasm 1.0.0** fixed npm package | https://github.com/diffusion-studio/piper-wasm | Npm package says MIT, but the embedded **espeak-ng and dependent code** have potentially additional GPL obligations; perform full component licence/SBOM audit before public redistribution. |
| British English voice | **en_GB-cori-medium** | https://huggingface.co/rhasspy/piper-voices/tree/v1.0.0/en/en_GB/cori/medium | Exact MODEL_CARD identifies LibriVox recordings and public-domain dataset. Credit Cori Samuel, voice reader, where appropriate. The repository-level MIT metadata and voice training information are separate; preserve the exact pinned model card and check obligations before publication. |
| Existing Chrome speech | OS/browser supplied | User's browser | Fallback; no model redistribution by JOPEY. |

## Integrity and privacy requirements

1. Never execute a CDN import, dynamically fetch code from an external URL or request a voice model from another origin. The candidate's `piper-local-backend-560.mjs` uses same-origin paths only.
2. Produce an `ASSET_HASHES.json` manifest on the ProBook using `tools/prepare_piper_local.py`; capture SHA-512 SRI of npm tarballs and SHA-256 of every staged file. Do not equate package-integrity verification with a completed licence audit or proof of runtime safety.
3. Collect full vendor notices for npm runtime, native libraries included in WASM, espeak-ng-data, the phonemizer and Cori model. Resolve all copyleft obligations before releasing voice assets to the public.
4. Run the synthetic test with a strict, local-only `connect-src 'self'` CSP and inspect Chrome DevTools Network for external connections. Fail the release if any runtime tries to contact a third-party endpoint.
5. The host's original `index.html` and Owner Sign In/Out must remain untouched in production until pilot acceptance. The development harness accepts synthetic text only.
6. If local assets or browser capabilities fail, the existing native browser speech must take over; ordinary text chat must continue. Do not retry indefinitely.
7. Current origin assets are absent from GitHub (too large/unsigned until staged). **Do not merge draft PR #6**.

## Licensing caution

The voice model card's **public-domain LibriVox recording source** does not mean the whole combined JavaScript/WASM/Piper voice distribution can be described as public domain. In particular, review embedded third-party dependencies and any model-specific permission/attribution terms individually.

## User constraints

Existing Cloudflare Free-plan resources only; zero new paid services; no production Worker, secrets, database, nine memories, Manual mode or design changes; rollback and release gate required.
