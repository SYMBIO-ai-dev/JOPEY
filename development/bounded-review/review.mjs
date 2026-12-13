import {createHash} from 'node:crypto';
import {isDeepStrictEqual as equal} from 'node:util';
import {objectiveFor} from './thresholds.mjs';
import {develop} from './controller.mjs';
import {execute,inspect} from './program.mjs';

export const digest = text => createHash('sha256').update(text).digest('hex');

// Internal evaluation only. Both inputs come from the trusted host.
export async function review(request, priorSource) {
  const objective=objectiveFor(request);
  if(!objective || typeof priorSource!=='string' || priorSource.length>2048) throw Error('INVALID_SCOPE');
  const prior=JSON.parse(priorSource);
  inspect(prior);
  const result=await develop(objective);
  if(result.status!=='VERIFIED_BOUNDED'||digest(result.source)!==result.sourceSha256) throw Error('UNVERIFIED');
  const candidate=JSON.parse(result.source);
  const [action,direction,n]=objective.split('-');
  let improved=0, tests=0;
  for(let a=-2;a<=11;a++) for(let b=-2;b<=11;b++){
    const input=[b,a,b,0,10,-1];
    const expected=[];
    for(const x of input) if((direction==='above'?1:-1)*(x-Number(n))>0) expected.push(x);
    const target=action==='count'?expected.length:expected;
    tests++;
    if(!equal(execute(candidate,input),target))throw Error('REGRESSION');
    if(!equal(execute(prior,input),target)) improved++;
  }
  return {objective,tests,improved,decision:improved?'REVIEW_ONLY':'KEEP_PRIOR',
    rollback:{source:priorSource,sha256:digest(priorSource)},candidate:result,deploy:false};
}

// Only the host supplies the trusted digest map and evaluation time.
// Each digest pins a complete reviewed record, including its origin.
export function assess(claim, records, trusted, now) {
  if(typeof claim!=='string'||!claim.trim()||claim.length>200||!Array.isArray(records)||
    records.length>128||!(trusted instanceof Set)||!Number.isSafeInteger(now))return {state:'verification_failed'};
  const sides=[new Set(),new Set()];
  for(const record of records){
    if(typeof record!=='string'||record.length>4096||!trusted.has(digest(record)))return {state:'verification_failed'};
    let r;
    try{r=JSON.parse(record)}catch{return {state:'verification_failed'}}
    if(!r||typeof r.origin!=='string'||!r.origin.trim()||typeof r.claim!=='string'||
      typeof r.supports!=='boolean'||!Number.isSafeInteger(r.observed)||!Number.isSafeInteger(r.expires)||
      r.observed>=r.expires)return {state:'verification_failed'};
    if(r.claim===claim && r.observed<=now && now<r.expires) sides[+r.supports].add(r.origin);
  }
  const [against,forClaim]=sides.map(s=>[...s].sort());
  const state=against.length&&forClaim.length?'conflicting':against.length?'contradicted':
    forClaim.length>1?'corroborated':forClaim.length?'uncertain':'unsupported';
  return {state,against,forClaim};
}
