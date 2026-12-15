# CORI synthetic gateway

This is an offline candidate for Workers Free. No routes are enabled.
The gateway denies every request without a configured STAGE_ORIGIN and a
private SYNTHETIC_SESSION service binding. Do not bind the production account
service or the isolated development Worker. The hostname must be exactly
https://jopey-cori-stage.TENANT.workers.dev with the correct tenant substituted.
No hostname, verifier or login is provisioned by this commit.

## Reproduce locally

From the repository root, with the private split candidate extracted, use
Python 3.11+, Playwright and Node 24. The account module is src/account-baseline.mjs
from JOPEY-Stage18.zip. The test verifies its digest before loading it.

```sh
python -B tools/cori_access_stage.py "$CANDIDATE" staging/cori/probes
python -B staging/cori/verify.py "$ACCOUNT_MODULE"
```

The first command requires a new directory. It reads only the pinned checksum
list. The second checks the configuration and exact marker bytes. Never run
with Python optimisation. The only allowed content is 50 inert markers.
The gateway CSP intentionally disables active content in this probe build.
The Node test uses a mock session database and asset binding. The private
service request uses the account overlay's fixed Origin contract. No network
call to jopey.uk is made. The optional --browser flag runs a Chromium check.

## Evidence and limits

For root plus all files, the Node handler passed GET, HEAD and single-byte
Range requests with synthetic sessions and denied all three anonymously.
Wrong tokens failed for all 102 GET and Range cases. Duplicate cookies,
expiration, revocation, redirect, missing binding, invalid origin and verifier
failure were rejected. No denied test reached ASSETS.

Playwright's request client passed 102 anonymous and 102 authenticated
loopback HTTP checks. The test adapter maps a dummy HttpOnly marker to an
in-memory fixture. Its fixture-login path exists only in test.mjs. This does
not prove browser Secure cookie enforcement, TLS, edge routing, actual Range
support in the Cloudflare binding or playback. Chromium was unavailable.
The voice and regression results in CORI_WEIGHT_RIGHTS_AND_PRIVATE_HTTPS.md
remain separate.

## Before hosting

1. Require an independently verified, existing synthetic-only account session
   verifier. A valid session in that service must identify the sole approved
   tester. Do not use a shared multi-user account service. An existing
   authorised test browser must supply its own unexpired synthetic session
   as a host-only __Host-cori-stage cookie with Secure, HttpOnly, Path=/,
   SameSite=Strict and expiry no later than the session. Never use owner
   credentials or expose a token to JS, a URL, logs or repository files.
   No session issuance, exchange or production proxy exists here.
2. Check remaining shared Workers Free capacity. Service calls add work.
   Keep previews off and avoid custom routes and fail-open routing. Confirm
   the deployed binding and boolean run_worker_first before exposure.
   Only a separately approved Worker may serve these probes. Never deploy
   the repository root. Leave all existing applications untouched.
3. Verify the complete anonymous denial matrix on the live hostname,
   including navigation, HEAD, Range, cache repeats after login and alternate
   URLs. Confirm positive marker bytes from an authenticated browser, then
   deny after revocation. On failure disable the dedicated hostname and
   restore the route-free configuration. No rollback of JOPEY is needed.
4. Keep real assets excluded. A separate review must clear redistribution,
   replace the inert-only CSP with a narrowly tested speech policy, isolate
   production integrations, and test the private same-origin loader over TLS.

References: [Worker routing](https://developers.cloudflare.com/workers/static-assets/routing/worker-script/),
[limits](https://developers.cloudflare.com/workers/platform/limits/).
