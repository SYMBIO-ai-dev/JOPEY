// Executable offline regression: node --test test/piper-voice-560.test.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { PiperVoiceBridge } from '../piper-voice-560.mjs';
function pending(){let resolve;const promise=new Promise(r=>resolve=r);return {promise,resolve};}
function fixture(opts={}){
  const urls=[], revoked=[], audio=[];
  class FakeAudio {
    constructor(src){this.src=src;this.paused=true;audio.push(this);}
    async play(){if(opts.rejectPlay)throw Error('autoplay denied');this.paused=false;}
    pause(){this.paused=true;}
    removeAttribute(){}
  }
  const b=new PiperVoiceBridge({
    loadEngine:opts.loadEngine||(()=>Promise.resolve({predict:opts.predict||(()=>Promise.resolve(new Blob([new Uint8Array(128)])))})),
    AudioCtor:FakeAudio,
    URLApi:{createObjectURL:()=>{const url='blob:jopey-'+urls.length;urls.push(url);return url;},revokeObjectURL:u=>revoked.push(u)}
  });
  return {b,urls,revoked,audio};
}
test('empty text does not fetch engine',async()=>{let fetched=0;const {b}=fixture({loadEngine:()=>{fetched++;return Promise.resolve({});}});await assert.rejects(b.speak(' '),/EMPTY_SPEECH_TEXT/);assert.equal(fetched,0);});
test('oversize text rejected',async()=>{const {b}=fixture();await assert.rejects(b.speak('a'.repeat(3001)),/SPEECH_TEXT_TOO_LONG/);});
test('generates, starts, ends, releases',async()=>{const {b,revoked}=fixture();let starts=0,ends=0;assert.equal((await b.speak('hello',{onStart:()=>starts++,onEnd:()=>ends++})).status,'playing');assert.equal(starts,1);assert.equal(b.isSpeaking(),true);b.audio.onended();assert.equal(ends,1);assert.equal(b.isSpeaking(),false);assert.deepEqual(revoked,['blob:jopey-0']);});
test('stop ends audio and releases URL',async()=>{const {b,revoked,audio}=fixture();await b.speak('hello');b.stop();assert.equal(audio[0].paused,true);assert.deepEqual(revoked,['blob:jopey-0']);assert.equal(b.isSpeaking(),false);});
test('cancel during engine load',async()=>{const wait=pending();let predictCalls=0;const {b}=fixture({loadEngine:()=>wait.promise});const p=b.speak('hello');b.stop();wait.resolve({predict:()=>{predictCalls++;return new Blob([new Uint8Array(128)]);}});assert.equal((await p).status,'cancelled');assert.equal(predictCalls,0);});
test('cancel during inference',async()=>{const wait=pending();const {b,urls}=fixture({predict:()=>wait.promise});const p=b.speak('hello');await Promise.resolve();b.stop();wait.resolve(new Blob([new Uint8Array(128)]));assert.equal((await p).status,'cancelled');assert.equal(urls.length,0);});
test('new phrase cancels previous audio',async()=>{const {b,audio,revoked}=fixture();await b.speak('one');await b.speak('two');assert.equal(audio[0].paused,true);assert.equal(audio[1].paused,false);assert.deepEqual(revoked,['blob:jopey-0']);});
test('predict error resets state',async()=>{const {b}=fixture({predict:()=>Promise.reject(Error('offline'))});await assert.rejects(b.speak('hello'),/offline/);assert.equal(b.isSpeaking(),false);});
test('playback rejection cleans up',async()=>{const {b,revoked}=fixture({rejectPlay:true});await assert.rejects(b.speak('hello'),/autoplay denied/);assert.equal(b.isSpeaking(),false);assert.deepEqual(revoked,['blob:jopey-0']);});
test('playback error calls callback',async()=>{const {b}=fixture();let errors=0;await b.speak('hello',{onError:()=>errors++});b.audio.onerror();assert.equal(errors,1);assert.equal(b.isSpeaking(),false);});
test('invalid audio fails closed',async()=>{const {b}=fixture({predict:()=>Promise.resolve(new Blob(['x']))});await assert.rejects(b.speak('hello'),/INVALID_PIPER_AUDIO/);});
