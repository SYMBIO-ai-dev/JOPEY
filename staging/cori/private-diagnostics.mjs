// Private-only hosted diagnostic for the synthetic CORI gateway. No public export.
// This file is NOT installed automatically. A separately reviewed gateway update
// must explicitly wire it into the named SyntheticProbe entrypoint.
// Returns only coarse test-stage codes; never token, body, URL, headers, or account IDs.
const ORIGIN = 'https://jopey-cori-stage.private-probe.workers.dev';
const INDEX = '/index.html';
const TOKEN = 'a'.repeat(64); // Predictable synthetic fixture, NOT an owner credential.
const deny = code => new Response('CORI_PRIVATE_DIAG_'+code, {
  status: 200, headers: {'Content-Type':'text/plain','Cache-Control':'no-store'}
});
export async function inspectPrivateIndex(env) {
  if (!env || !env.SYNTHETIC_SESSION || !env.ASSETS) return deny('MISSING_BINDING');
  const check = new Request('https://session.invalid/account/session',{
    headers: {'Authorization':'Bearer '+TOKEN,
      'Origin':'https://jopey.uk','X-Cori-Private-Simulation':'fixture-only'}
  });
  let auth;
  try {auth = await env.SYNTHETIC_SESSION.fetch(check);} 
  catch {return deny('SESSION_CALL_EXCEPTION');}
  if (auth.status !== 200) return deny('SESSION_HTTP_'+auth.status);
  let state;
  try {state = await auth.json();}
  catch {return deny('SESSION_INVALID_JSON');}
  if (state.signedIn !== true || !Number.isSafeInteger(state.expiresAt) ||
      state.expiresAt <= Math.floor(Date.now()/1000)) return deny('SESSION_REJECTED');
  const req = new Request(ORIGIN+INDEX, {headers:{Cookie:'__Host-cori-stage='+TOKEN}});
  let asset;
  try {asset=await env.ASSETS.fetch(new Request('https://assets.local'+INDEX));}
  catch {return deny('ASSET_CALL_EXCEPTION');}
  if (asset.status !== 200) return deny('ASSET_HTTP_'+asset.status);
  let content;
  try {content=await asset.text();}
  catch {return deny('ASSET_READ_EXCEPTION');}
  const digest = await crypto.subtle.digest('SHA-256',new TextEncoder().encode('index.html'));
  const hex = [...new Uint8Array(digest)].map(n=>n.toString(16).padStart(2,'0')).join('');
  if (content !== 'CORI-INERT-'+hex+'\n') return deny('ASSET_CONTENT_MISMATCH');
  // The caller will independently exercise the real SyntheticProbe path.
  return deny('COMPONENTS_PASS');
}
