// Node fixture only. No network access, real sessions or production bindings.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import paths from './paths.mjs';
import gateway from './gateway.mjs';

const hash = data => createHash('sha256').update(data).digest('hex');
const source = readFileSync(process.argv[2]);
assert.equal(hash(source),'05a9ef82f67b1e873b4f389d929fc697afbcc57b108a05720e267d67f4c3a318');
const account = (await import('data:text/javascript;base64,' + source.toString('base64'))).default;
const origin = 'https://jopey-cori-stage.example.workers.dev';
const fixture = 'a'.repeat(64);
const cookie = '__Host-cori-stage=' + fixture;
let valid = true, accesses = 0, checks = 0;
const db = {prepare(sql) {
  assert.match(sql, /^SELECT .* FROM jopey_56_sessions .*a.slot=1 .*s.expires>\?/);
  return {bind(key, epoch) {
    return {async first() {
      return valid && key === hash('jopey-56:session:' + fixture) ? {expires:epoch+300} : null;
    }};
  }};
}};
const env = {
  STAGE_ORIGIN:origin,
  SYNTHETIC_SESSION:{fetch(req) {
    checks++;
    assert.equal(req.url,'https://session.invalid/account/session');
    assert.equal(req.headers.has('cookie'),false);
    return account.fetch(req,{JOPEY_ACCOUNT_ENABLED:'true',JOPEY_ACCOUNT_DB:db});
  }},
  ASSETS:{async fetch(req) {
    accesses++;
    assert.deepEqual([...req.headers.keys()].filter(k=>k!=='range'),[]);
    const path = new URL(req.url).pathname;
    const body = readFileSync(new URL('./probes'+path,import.meta.url),'utf8');
    assert.equal(body,'CORI-INERT-'+hash(path.slice(1))+'\n');
    const range = req.headers.has('range');
    const headers = {'Set-Cookie':'ignored','Access-Control-Allow-Origin':'*'};
    if (range) headers['Content-Range']='bytes 0-0/'+body.length;
    return new Response(range?body[0]:body,{status:range?206:200,headers});
  }}
};
async function run(path,headers={},method='GET',settings=env,base=origin) {
  const response = await gateway.fetch(new Request(base+path,{headers,method}),settings);
  assert.match(response.headers.get('Cache-Control'),/no-store/);
  assert.equal(response.headers.has('set-cookie'),false);
  assert.equal(response.headers.has('access-control-allow-origin'),false);
  return response;
}
async function denied(...args) {
  const before = accesses;
  const r = await run(...args);
  assert.equal(r.status,403);
  assert.equal(await r.text(),'');
  assert.equal(accesses,before);
}
assert.equal(new Set(paths).size,50);
for (const path of ['/',...paths]) {
  for (const headers of [{},{Range:'bytes=0-0'}]) {
    await denied(path,headers);
    await denied(path,{...headers,Cookie:'__Host-cori-stage='+'b'.repeat(64)});
    const r = await run(path,{...headers,Cookie:cookie});
    assert.equal(r.status,headers.Range?206:200);
    assert.equal(await r.text(),headers.Range?'C':'CORI-INERT-'+hash(path.slice(1)||'index.html')+'\n');
  }
  await denied(path,{},'HEAD');
  assert.equal((await run(path,{Cookie:cookie},'HEAD')).status,200);
}
assert.equal(accesses,153);
assert.equal(checks,255);
for (const headers of [{Cookie:cookie+'; '+cookie},{Cookie:cookie,'Sec-Fetch-Site':'cross-site'},
  {Cookie:cookie,Range:'bytes=0-2,5-6'},{Authorization:'Bearer '+fixture}]) await denied('/',headers);
for (const path of ['/unknown','/?alias=1','/cori-v1/%2Findex.html']) await denied(path,{Cookie:cookie});
await denied('/',{Cookie:cookie},'GET',env,'https://jopey.uk');
await denied('/',{Cookie:cookie},'POST');
for (const verifier of [undefined,{fetch(){throw Error()}},{fetch:()=>Response.redirect(origin)},
  {fetch:()=>Response.json({signedIn:true,expiresAt:1})},{fetch:()=>Response.json({signedIn:'true'})}])
  await denied('/',{Cookie:cookie},'GET',{...env,SYNTHETIC_SESSION:verifier});
valid=false;
await denied('/',{Cookie:cookie});
console.log('PASS 51 paths x GET/Range/HEAD anonymous and authenticated, 102 wrong sessions, revocation and failure controls');

// Optional loopback adapter for the Playwright cookie test. Serves only inert
// markers, using the fake session store. Never bind this adapter externally.
if (process.argv[3] === '--loopback') {
  const {createServer} = await import('node:http');
  valid = true;
  const server = createServer(async (req,res) => {
    try {
      if (req.url === '/fixture-start') {
        res.writeHead(200,{'Content-Type':'text/html'});
        return res.end('<!doctype html><title>Offline cookie fixture</title>');
      }
      if (req.url === '/fixture-login') {
        res.writeHead(204,{'Set-Cookie':'fixture=synthetic; Path=/; HttpOnly; SameSite=Strict'});
        return res.end();
      }
      // HTTP-only adapter maps a dummy marker to the in-memory test session.
      // The deployed module has no fixture endpoint or cookie translation.
      const headers = {...req.headers};
      if (headers.cookie === 'fixture=synthetic') headers.cookie = cookie;
      else delete headers.cookie;
      const r = await run(req.url,headers,req.method);
      res.writeHead(r.status,Object.fromEntries(r.headers));
      res.end(Buffer.from(await r.arrayBuffer()));
    } catch {
      res.writeHead(500);
      res.end();
    }
  });
  server.listen(0,'127.0.0.1',()=>console.log(server.address().port));
}
