// Only a private service binding can be used in this route-free test.
// The public gateway never sets the internal simulation marker. Test labels
// are intentionally predictable and must never authenticate an external user.
export default {
  async fetch(request) {
    const reject = () => new Response(null,{status:403,headers:{'Cache-Control':'no-store'}});
    if (request.method !== 'GET' || request.url !== 'https://session.invalid/account/session' ||
        request.headers.get('Origin') !== 'https://jopey.uk' ||
        request.headers.get('X-Cori-Private-Simulation') !== 'fixture-only') return reject();
    const label = request.headers.get('Authorization');
    const now = Math.floor(Date.now()/1000);
    const valid = label === 'Bearer '+'a'.repeat(64);
    const expired = label === 'Bearer '+'c'.repeat(64);
    const revoked = label === 'Bearer '+'d'.repeat(64);
    if (!valid && !expired && !revoked) return reject();
    return Response.json({signedIn:valid,expiresAt:expired ? now-1 : now+60},
      {headers:{'Cache-Control':'no-store'}});
  }
};
