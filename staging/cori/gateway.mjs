import paths from './paths.mjs';

const allowed = new Set(paths);
const cookieName = '__Host-cori-stage';
const security = {
  'Cache-Control': 'private, no-store, max-age=0',
  'Cloudflare-CDN-Cache-Control': 'no-store',
  'Cross-Origin-Resource-Policy': 'same-origin',
  'Content-Security-Policy': "default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
  'Referrer-Policy': 'no-referrer',
  'X-Content-Type-Options': 'nosniff',
  'X-Robots-Tag': 'noindex, nofollow'
};
const deny = () => new Response(null, {status: 403, headers: security});

async function authenticated(request, env) {
  const cookies = (request.headers.get('Cookie') || '').split(';')
    .map(x => x.trim()).filter(x => x.startsWith(cookieName + '='));
  if (cookies.length !== 1 || !env.SYNTHETIC_SESSION) return false;
  const token = cookies[0].slice(cookieName.length + 1);
  if (!/^[a-f0-9]{64}$/.test(token)) return false;
  // Private service binding only. The account overlay requires this Origin.
  // Never forward the incoming URL, cookies or headers to that service.
  const check = await env.SYNTHETIC_SESSION.fetch(new Request('https://session.invalid/account/session', {
    headers: {Authorization: 'Bearer ' + token, Origin: 'https://jopey.uk'},
    redirect: 'error', signal: AbortSignal.timeout(3000)
  }));
  if (check.status !== 200 || check.redirected ||
      !/^application\/json(?:;|$)/i.test(check.headers.get('content-type') || '')) return false;
  const state = await check.json();
  return state.signedIn === true && Number.isSafeInteger(state.expiresAt) &&
    state.expiresAt > Math.floor(Date.now()/1000);
}

export default {
  async fetch(request, env) {
    try {
      const url = new URL(request.url);
      if (url.origin !== env.STAGE_ORIGIN ||
          !/^https:\/\/jopey-cori-stage\.[a-z0-9-]+\.workers\.dev$/.test(url.origin) ||
          url.search || !['GET','HEAD'].includes(request.method)) return deny();
      const site = request.headers.get('Sec-Fetch-Site');
      if (site && !['none','same-origin'].includes(site)) return deny();
      const path = url.pathname === '/' ? '/index.html' : url.pathname;
      if (!allowed.has(path) || !(await authenticated(request, env))) return deny();
      const headers = new Headers();
      const range = request.headers.get('Range');
      if (range !== null) {
        if (!/^bytes=(?:\d+-\d*|-\d+)$/.test(range)) return deny();
        headers.set('Range', range);
      }
      const asset = await env.ASSETS.fetch(new Request(url.origin + path, {
        method: request.method, headers, redirect: 'error'
      }));
      if (![200,206].includes(asset.status) || asset.redirected) return deny();
      const output = new Headers(security);
      for (const name of ['Content-Type','Content-Length','Content-Range','Accept-Ranges']) {
        if (asset.headers.has(name)) output.set(name,asset.headers.get(name));
      }
      return new Response(request.method === 'HEAD' ? null : asset.body,
        {status: asset.status, headers: output});
    } catch {
      return deny();
    }
  }
};
