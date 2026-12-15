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

## Update · 15 December 2026 · isolated split-package evidence

This supersedes the browser limitation above. Use only the private ZIP with SHA-256
`e59030f508966f9e0d80495cd5e55a52e06de83bb9b5f14b8df34a64a02740c7`.
The PR root still contains an earlier pilot. Publishing this branch directly
would not serve the tested site. No distribution approval is implied.

* All 63 checksum entries passed. The two source tarballs and three phonemizer
  outputs matched their separate manifests. The model reconstructed to the pin above.
  See [the retraining commit](https://huggingface.co/rhasspy/piper-voices/commit/cf910fb)
  credited to Michael Hansen. The reader-92 base was trained from scratch.
  The British fine-tune used the same recordings for 150 epochs. The older
  Bryce Beattie voice is a predecessor, not the stated parent. Issue 446 had
  no replies at review. Authorship alone does not establish licensing authority.
* Headless Chromium used intercepted requests at a synthetic secure origin.
  No TLS server, public uploads or live services. Actual predict() loaded the
  three parts and seven other assets. “Good morning. Welcome to Britain.”
  produced a 92,204-byte WAV, 2.090 seconds, decoded peak above 0.02,
  and an ended event. Separate desktop UI run with simulated 8 GB and four
  cores saw playback advance, Voice Off pause it, and Voice On replay it.
  Missing and byte-altered part00 each rejected before iframe creation.
  Sandbox source uses allow-scripts and connect-src none. No new listening test.
* Emulated Android 390 × 844 showed the welcome screen without horizontal
  overflow and dispatched the greeting to a mock local English speech API.
  No mobile CORI or physical speaker claim.
* Isolated browser fixtures for identity, challenge, account and chat produced
  matching results for the candidate and main b3982d409e58dec3df944cd8ebefc225ff634d03.
  Manual default, rejection of 8 memories or automatic mode, acceptance of
  9 manual, Sign Out, visitor reply, /verify via chat and /develop build,
  /develop recall and /reason via account/develop. This covers UI routing only.
  Restore that main frontend and remove any separately staged voice assets
  for rollback. No production changes or remote rollback occurred.
* The dashboard identified no dedicated protected static candidate. Worker
  Access requires Zero Trust setup. No changes made. A cookie-only gate
  conflicts with the candidate's credentials-omit asset requests.
  Before any sensitive upload, stage harmless placeholders at all 50 paths
  behind an approved barrier. Run tools/verify_cori_hosted_preview.py with
  --site pointing to the verified site, --origin pointing to the isolated
  HTTPS origin and --check-denial from outside the boundary. Require 401/403
  for ordinary and range GETs on every path and root, including on alternate
  hostnames. Repeat after deployment. Run without that flag from inside a
  permitted network to check bytes. The verifier supplies no authentication.
  Offline fixture tests passed. Hosted checks, real interruption and integrated
  licensing clearance remain open.

### Access preparation · 15 December 2026

The dashboard confirmed Workers Free and offered Zero Trust Free with 50 seats.
Activation presented a card and an overage authorisation. No activation, billing
permission, deployment, route or account configuration change was made.
See [onboarding](https://developers.cloudflare.com/cloudflare-one/setup/) and
[Access cookies](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/).

Run `python -B test/check_cori_stage.py CANDIDATE` against the extracted private
split candidate. The offline test exercises 102 ordinary and range denials
against a local 403 fixture. The simulated transport verifies all ten files
up to a mock sandbox. Altered, missing and 403 model parts fail before startup.
No actual Access session, TLS or new audio test is claimed.

`python tools/cori_access_stage.py CANDIDATE NEW_DIRECTORY` emits 50 harmless
marker files only. Use them first on a separately approved isolated Worker.
Require a whole-host policy limited to the approved tester, no bypass policies,
no preview aliases, and no cache reuse. Confirm both anonymous denial and
authenticated marker delivery for each path before considering protected content.
A login redirect remains inconclusive in the existing strict 401/403 audit.

With --loader-origin and an exact https://jopey-cori-stage.TENANT.workers.dev
origin, the output argument instead names a new private loader file. Use only
in a separate staging copy under cori-v1/cori-isolated.mjs. The browser handles
same-origin cookies. The module rejects other origins and redirects, disables
fetch caching and preserves all pins. Public fetch behaviour remains unchanged.
Keep live JOPEY services blocked during browser testing. Never deploy the test
scratch directory or the branch root. Rights clearance is still pending.
