# CORI rights and private HTTPS verification decision — 15 December 2026

**Owner goal:** everyone on jopey.uk can enable CORI without downloading, selecting folders, or paying. The production Worker, memories, keys and Manual mode are out of scope.

## Model weight permission — requested, not granted

Source: pinned `rhasspy/piper-voices` revision `58a8b9408e89ae616f72cdef2df05ebce43aa58d`, exact CORI model SHA-256 `2e0a55e140de672aa19b182602b407607bd2e6c35fc6020c0b1516053c02e995`.

The upstream repository's `license: mit` metadata and CORI's CC BY 4.0 dataset card do not settle whether the model weights are licensed for redistribution. Piper's official voice documentation explicitly says the dataset licence is not itself a weight licence and the engine maintainers make no independent grant. CORI is listed in Piper's commercially permissible training-data chain, which is a useful but distinct finding.

A precise permission clarification was requested in [OHF-Voice/piper1-gpl issue #446](https://github.com/OHF-Voice/piper1-gpl/issues/446). Treat an upstream reply as evidence to evaluate, NOT automatic blanket permission. If maintainers cannot speak for the exact rights holder, obtain the original trainer/publisher's express grant or a written rights assessment before public release.

## Restricted HTTPS test design (do not deploy yet)

Cloudflare Pages preview deployments are **public by default**, including hard-to-guess URLs. Uploading the ONNX or GPL WASM to such a preview is distribution. Do not upload before rights clearance.

Existing JOPEY staging `jopey-dev-isolated` was previously owner-configured with workers.dev OFF, preview URLs OFF and no custom routes; the owner's policy forbids weakening that isolation or adding unapproved Zero Trust access. DO NOT reuse its D1 or deploy CORI assets through it.

Once rights are cleared and the owner approves a testing endpoint, use a **separate existing authorized Cloudflare Free-plan static staging deployment**. Enforce an authentication barrier on *every* response, including model parts and WASM, before any public URL can serve them. The authentication must be demonstrably effective for static assets and must not embed HMAC secrets in public JavaScript. A signed request for the HTML alone is insufficient: all assets must be protected. If the existing account cannot support that control without new credentials, expense, services or changing protected Workers, STOP and request authorization for the minimum required change.

### Hosted verification sequence

1. Pin the published site's exact Git commit and release ZIP SHA-256. Check all production Worker/D1 bindings unchanged.
2. Restrict and verify unauthenticated GETs of `/`, `/cori-v1/models/en_GB-cori-medium.onnx.part00`, and `/cori-v1/vendor/phonemize/piper_phonemize.wasm` are blocked before testing with authorized access. Verify no public asset leaks.
3. On the approved HTTPS host verify ten physical assets, their individual hashes, reconstructed ONNX hash, MIME types, three JS modules, source archives, model card, credits, GPL and third-party notices. Use `tools/verify_cori_hosted_preview.py` only after checking its expected manifest structure against the final ZIP (it may require adjustment).
4. In an authenticated, isolated Chromium session using synthetic text only, record CORI audio, Stop, replay, interruption, Voice Off, tampered/missing chunk refusal, no external engine connections, and fallback after timeout.
5. Test responsive desktop and mobile layouts. Distinguish actual CORI synthesis from native browser fallback. Verify synthetic visitor chat, sign-in/sign-out, Manual memory and nine-memory rejection/acceptance, /develop, /reason and /verify; verify exact frontend-only rollback.
6. Keep preview isolated and disabled until the release decision and explicit production activation approval. Never collect live owner's memories, keys or conversations.

## Current status

Only local-loopback HTTP / browser evidence for the original unsplit build, local transport and Node/WebCrypto checks for the split package, and reviewed source/legal documents are available. NO real external HTTPS hosted CORI pass and NO binding owner rights grant have been established. Neither PR #6 nor PR #10 is approved for merge. No production deployment has been made.
