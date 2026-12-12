// node --test test/piper-local-backend-560.test.mjs
// No internet, no browser, no voice models: synthetic ONNX + phonemizer mocks.
import {test} from 'node:test';
import assert from 'node:assert/strict';
const URL_BACKEND=new URL('../piper-local-backend-560.mjs',import.meta.url);
test('local backend rejects invalid voice before any network',async()=>{
 let called=0;globalThis.fetch=()=>{called++;throw Error('Unexpected fetch')};
 const backend=await import(URL_BACKEND.href+'?invalid=1');
 await assert.rejects(backend.predict({voiceId:'invalid',text:'Hello'}),/INVALID_LOCAL_SPEECH_REQUEST/);
 await assert.rejects(backend.predict({voiceId:'en_GB-cori-medium',text:' '}),/INVALID_LOCAL_SPEECH_REQUEST/);
 await assert.rejects(backend.predict({voiceId:'en_GB-cori-medium',text:'a'.repeat(3001)}),/INVALID_LOCAL_SPEECH_REQUEST/);
 assert.equal(called,0);
});
test('predict generates valid RIFF/WAV using same-origin synthetic assets',async()=>{
 const calls=[];
 globalThis.window={
   ort:{
     env:{wasm:{}},
     Tensor:class {constructor(type,data,shape){this.type=type;this.data=data;this.shape=shape}},
     InferenceSession:{create:async()=>({run:async()=>({output:{data:new Float32Array([0,0.25,-0.25,0])}})})}
   },
   createPiperPhonemize:async ({print,locateFile})=>{
     assert.match(locateFile('piper_phonemize.data'),/\/piper-local\/vendor\/phonemize\/piper_phonemize\.data$/);
     return {callMain:args=>{assert.ok(args.includes('--input'));print(JSON.stringify({phoneme_ids:[1,2,3]}));return 0}};
   }
 };
 const cfg={phoneme_id_map:{a:[1]},espeak:{voice:'en-gb'},audio:{sample_rate:22050},inference:{noise_scale:0.667,length_scale:1,noise_w:0.8}};
 globalThis.fetch=async url=>{
   calls.push(String(url));
   assert.match(String(url),/\/piper-local\/models\/en_GB-cori-medium\.onnx(?:\.json)?$/);
   if(String(url).endsWith('.json'))return {ok:true,url:String(url),json:async()=>cfg};
   return {ok:true,url:String(url),arrayBuffer:async()=>new ArrayBuffer(128)};
 };
 const backend=await import(URL_BACKEND.href+'?valid=1');
 const output=await backend.predict({voiceId:'en_GB-cori-medium',text:'Hello from JOPEY'});
 assert.ok(output instanceof Blob);
 const bytes=new Uint8Array(await output.arrayBuffer());
 assert.equal(new TextDecoder().decode(bytes.slice(0,4)),'RIFF');
 assert.equal(new TextDecoder().decode(bytes.slice(8,12)),'WAVE');
 assert.equal(output.size,52);
 assert.equal(calls.length,2);
 assert.ok(calls.every(x=>x.startsWith(new URL('../piper-local/',URL_BACKEND).href)));
});
