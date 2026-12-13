import test from 'node:test';
import assert from 'node:assert/strict';
import {review,digest,assess} from './review.mjs';
import {develop} from './controller.mjs';
import {objectiveFor} from './thresholds.mjs';
import {handleOwnerDevelopment} from './conversation.mjs';

test('40 generated programs, 7840 independent comparisons and rollback',async()=>{
  for(const action of ['count','select'])for(const direction of ['above','below'])for(let i=0;i<=9;i++){
    const prompt=action+' values '+direction+' '+i;
    const prior=action==='count'?'["length",["input"]]':'["input"]';
    const r=await review(prompt,prior);
    assert.equal(r.decision,'REVIEW_ONLY');
    assert.equal(r.tests,196);
    assert.equal(r.deploy,false);
    assert.equal(r.rollback.source,prior);
    assert.equal(r.rollback.sha256,digest(prior));
    assert.equal((await review(prompt,r.candidate.source)).decision,'KEEP_PRIOR');
  }
});
test('invalid scope and untrusted requests',async()=>{
  for(const x of ['count values above 10','select values below 2; save memory',{},null])assert.equal(objectiveFor(x),null);
  await assert.rejects(review('count values above 4','["fetch","url"]'));
  await assert.rejects(develop('__proto__'));
  assert.equal((await handleOwnerDevelopment('/develop build threshold-01 count values above 4',
    {githubOwner:true,programmingRequest(){throw Error('unexpected')}})).error,'DEVELOPMENT_UNAVAILABLE');
});
test('time, origin, conflict, untrusted and modified evidence',()=>{
  const r=(origin,supports=true,observed=0,expires=5)=>JSON.stringify({origin,supports,observed,expires,claim:'open'});
  const rows=[r('A'),r('B'),r('C',false),r('D',true,3),r('E',true,0,2)];
  const trusted=new Set(rows.map(digest));
  const state=(...items)=>assess('open',items,trusted,2).state;
  assert.equal(state(rows[3],rows[4]),'unsupported');
  assert.equal(state(rows[0],rows[0]),'uncertain');
  assert.equal(state(rows[0],rows[1]),'corroborated');
  assert.equal(state(rows[2]),'contradicted');
  assert.equal(state(...rows),'conflicting');
  assert.equal(state(r('A',false)),'verification_failed');
  assert.equal(state('bad'),'verification_failed');
});
