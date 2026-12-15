import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {exercise} from './private-probe.mjs';
import gateway from './gateway.mjs';
import verifier from './verifier.mjs';
import paths from './paths.mjs';

const origin = 'https://jopey-cori-stage.example.workers.dev';
let reads = 0;
const env = {STAGE_ORIGIN:origin,SYNTHETIC_SESSION:verifier,ASSETS:{fetch(req) {
  reads++;
  const path = new URL(req.url).pathname;
  const data = readFileSync(new URL('./probes'+path,import.meta.url));
  assert.equal(data.toString(),'CORI-INERT-'+createHash('sha256').update(path.slice(1)).digest('hex')+'\n');
  const range = req.headers.has('Range');
  return new Response(range?data.slice(0,1):data,{status:range?206:200,
    headers:range?{'Content-Range':'bytes 0-0/'+data.length}:{}});
}}};
assert.equal(new Set(paths).size,50);
for (const path of ['/',...paths]) {
  for (const method of ['GET','HEAD','RANGE']) {
    for (const label of ['', 'b','c','d','a']) {
      const headers = new Headers({'X-Cori-Private-Simulation':'fixture-only'});
      if (label) headers.set('Cookie','__Host-cori-stage='+label.repeat(64));
      if (method==='RANGE') headers.set('Range','bytes=0-0');
      const req = new Request(origin+path,{headers,method:method==='HEAD'?'HEAD':'GET'});
      const before = reads;
      assert.equal((await gateway.fetch(req,env)).status,403);
      assert.equal(reads,before);
      const r = await exercise(req,env);
      const ok = label==='a';
      assert.equal(r.status,ok?(method==='RANGE'?206:200):403);
      assert.equal(reads,before+Number(ok));
      if (ok && method==='RANGE') assert.equal(r.headers.get('content-range'),'bytes 0-0/76');
      assert.equal((await r.text()).length,!ok||method==='HEAD'?0:method==='RANGE'?1:76);
    }
  }
}
assert.equal(reads,153);
assert.equal((await exercise(new Request(origin,{headers:{Cookie:'__Host-cori-stage='+'a'.repeat(64)}}),
  {...env,SYNTHETIC_SESSION:undefined})).status,403);
assert.equal(reads,153);
console.log('PASS private pair: 153 valid, 612 negative, 765 public fixture denials, disconnected verifier denied');
