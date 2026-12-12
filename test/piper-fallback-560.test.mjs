// node --test test/piper-fallback-560.test.mjs
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {PiperFallbackCoordinator} from '../piper-fallback-560.mjs';
const deferred=()=>{let resolve,reject;const promise=new Promise((a,b)=>{resolve=a;reject=b});return {promise,resolve,reject};};
const fake=({speak,stop}={})=>({speak:speak||(()=>Promise.resolve({status:'playing'})),stop:stop||(()=>{}),isSpeaking:()=>true});
test('success no fallback',async()=>{let calls=0;const c=new PiperFallbackCoordinator({loadBridge:async()=>fake(),fallback:()=>calls++});assert.equal((await c.speak('hello')).status,'playing');assert.equal(calls,0);});
test('error calls fallback',async()=>{const causes=[];const c=new PiperFallbackCoordinator({loadBridge:async()=>{throw Error('offline')},fallback:(text,e)=>causes.push([text,e.message])});assert.equal((await c.speak('hello')).status,'fallback');assert.deepEqual(causes,[['hello','offline']]);});
test('Piper inference failure fallback',async()=>{let called=0;const c=new PiperFallbackCoordinator({loadBridge:async()=>fake({speak:async()=>{throw Error('inference failure');}}),fallback:()=>called++});assert.equal((await c.speak('hi')).status,'fallback');assert.equal(called,1);});
test('stall timeout triggers fallback',async()=>{const wait=deferred();let called=0;const c=new PiperFallbackCoordinator({loadBridge:()=>wait.promise,fallback:()=>called++,timeoutMs:5});assert.equal((await c.speak('hi')).status,'fallback');assert.equal(called,1);});
test('late loader cannot play after timeout',async()=>{const wait=deferred();let called=0,played=0,stopped=0;const c=new PiperFallbackCoordinator({loadBridge:()=>wait.promise,fallback:()=>called++,timeoutMs:5});const result=await c.speak('hi');wait.resolve(fake({speak:()=>{played++;return Promise.resolve({status:'playing'});},stop:()=>stopped++}));await new Promise(r=>setImmediate(r));assert.equal(result.status,'fallback');assert.equal(played,0);assert.equal(stopped,1);assert.equal(called,1);});
test('manual cancellation suppresses fallback',async()=>{const wait=deferred();let called=0,stopped=0;const c=new PiperFallbackCoordinator({loadBridge:()=>wait.promise,fallback:()=>called++,timeoutMs:50});const p=c.speak('hi');c.stop();wait.resolve(fake({stop:()=>stopped++}));assert.equal((await p).status,'cancelled');assert.equal(called,0);assert.equal(stopped,1);});
test('playback error callback fails over once',async()=>{let errorCb,called=0;const c=new PiperFallbackCoordinator({loadBridge:async()=>fake({speak:async(_,cb)=>{errorCb=cb.onError;return {status:'playing'};}}),fallback:()=>called++});await c.speak('hi');errorCb(Error('playback'));errorCb(Error('late'));assert.equal(called,1);});
test('superseded request cannot call fallback',async()=>{const old=deferred();let called=0,iteration=0;const c=new PiperFallbackCoordinator({loadBridge:()=>++iteration===1?old.promise:Promise.resolve(fake()),fallback:()=>called++});const first=c.speak('one');await c.speak('two');old.reject(Error('stale'));assert.equal((await first).status,'cancelled');assert.equal(called,0);});

test('browser timer methods retain the global receiver (Chrome Illegal invocation regression)',async()=>{
 const nativeSet=globalThis.setTimeout,nativeClear=globalThis.clearTimeout;
 let nextId=0,started=0,cleared=0;
 globalThis.setTimeout=function(callback,ms){
   if(this!==globalThis)throw new TypeError('Illegal invocation');
   started++;return ++nextId;
 };
 globalThis.clearTimeout=function(timer){
   if(this!==globalThis)throw new TypeError('Illegal invocation');
   cleared++;
 };
 try {
   const c=new PiperFallbackCoordinator({
     loadBridge:async()=>fake(),
     fallback:()=>{throw Error('Unexpected browser fallback')}
   });
   assert.equal((await c.speak('Hello')).status,'playing');
   assert.equal(started,1);assert.equal(cleared,1);
 } finally {globalThis.setTimeout=nativeSet;globalThis.clearTimeout=nativeClear;}
});
