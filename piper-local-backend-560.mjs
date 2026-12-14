/*
 * JOPEY browser Piper local-only backend (pilot).
 * All executable JS, WASM, espeak data, model files and configuration are
 * fetched from this website's same origin. No external URLs or CDN fallback.
 * Implementation follows Piper ONNX/phonemizer formats; all vendor licences
 * remain separate and must accompany any eventual distribution.
 */
const ROOT = new URL('./piper-local/', import.meta.url);
const local = path => new URL(path, ROOT).href;
const voice = 'en_GB-cori-medium';
let enginePromise;
let scriptsPromise;
// Development-only stage telemetry: no spoken text, credentials or model data.
const stage = name => console.info('[JOPEY Piper local]', name);
async function localFetch(path, kind) {
  const url = local(path);
  const r = await fetch(url, { mode: 'same-origin', credentials: 'omit', cache: 'force-cache', redirect: 'error' });
  if (!r.ok || r.url !== url) throw Error('LOCAL_ASSET_UNAVAILABLE: '+path);
  return kind === 'json' ? r.json() : r.arrayBuffer();
}
async function loadScript(path, symbol) {
  if (typeof window[symbol] !== 'undefined') return;
  await new Promise((resolve, reject) => {
    const el = document.createElement('script');
    el.src = local(path);
    el.async = false;
    el.crossOrigin = 'anonymous';
    el.onload = resolve;
    el.onerror = () => reject(Error('LOCAL_SCRIPT_UNAVAILABLE: '+path));
    document.head.append(el);
  });
  if (typeof window[symbol] === 'undefined') throw Error('LOCAL_SYMBOL_MISSING: '+symbol);
}
async function scripts() {
  scriptsPromise ||= (async () => {
    await loadScript('vendor/ort/ort.wasm.min.js', 'ort');
    await loadScript('vendor/phonemize/piper_phonemize.js', 'createPiperPhonemize');
  })();
  return scriptsPromise;
}
function wav(samples, rate) {
  const length = 44 + samples.length * 2;
  const bytes = new ArrayBuffer(length), v = new DataView(bytes);
  const str = (i, s) => { for (let j=0;j<s.length;j++) v.setUint8(i+j,s.charCodeAt(j)); };
  str(0,'RIFF');v.setUint32(4,length-8,true);str(8,'WAVE');str(12,'fmt ');
  v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,1,true);
  v.setUint32(24,rate,true);v.setUint32(28,rate*2,true);
  v.setUint16(32,2,true);v.setUint16(34,16,true);
  str(36,'data');v.setUint32(40,samples.length*2,true);
  for(let i=0;i<samples.length;i++)v.setInt16(44+2*i,Math.max(-1,Math.min(1,samples[i]))*32767,true);
  return new Blob([bytes],{type:'audio/wav'});
}
async function createEngine() {
  stage('01 starting local script loading');
  await scripts();
  stage('02 local scripts loaded');
  const ort = window.ort;
  ort.env.wasm.numThreads = 1;
  ort.env.wasm.wasmPaths = local('vendor/ort/');
  stage('03 fetching model configuration and ONNX weights');
  const [cfg,model] = await Promise.all([
    localFetch('models/'+voice+'.onnx.json','json'),
    localFetch('models/'+voice+'.onnx','binary')
  ]);
  stage('04 model files loaded');
  if (!cfg?.phoneme_id_map || !cfg?.espeak?.voice || !cfg?.audio?.sample_rate) throw Error('INVALID_LOCAL_VOICE_CONFIG');
  stage('05 creating ONNX inference session');
  const session = await ort.InferenceSession.create(model,{executionProviders:['wasm']});
  stage('06 ONNX session ready');
  let printed=[];
  stage('07 initializing local phonemizer');
  const phonemizer=await window.createPiperPhonemize({
    print:line=>{try{printed.push(JSON.parse(line));}catch{throw Error('INVALID_PHONEMES');}},
    printErr:()=>{},
    locateFile:name => local('vendor/phonemize/'+name)
  });
  stage('08 phonemizer ready');
  return {cfg,session,phonemizer,phonemize(text) {
    printed=[];
    const status=phonemizer.callMain(['-l',cfg.espeak.voice,'--input',JSON.stringify([{text}]),'--espeak_data','/espeak-ng-data']);
    if((status!==undefined && status!==0)||!Array.isArray(printed[0]?.phoneme_ids)) throw Error('LOCAL_PHONEMIZER_FAILED');
    return printed[0].phoneme_ids;
  }};
}
export async function predict({text,voiceId}) {
  if(voiceId!==voice || typeof text!=='string' || !text.trim() || text.length>3000) throw Error('INVALID_LOCAL_SPEECH_REQUEST');
  enginePromise ||= createEngine().catch(error=>{stage('engine error: '+(error?.name||'Error')+': '+(error?.message||'unknown'));enginePromise=null;throw error;});
  const {cfg,session,phonemize} = await enginePromise;
  stage('09 beginning phonemization');
  const ids=phonemize(text.trim());
  stage('10 phonemization complete');
  if(!ids.length || ids.length>20000) throw Error('INVALID_PHONEME_LENGTH');
  const ort=window.ort;
  const feeds={
    input:new ort.Tensor('int64',BigInt64Array.from(ids.map(BigInt)),[1,ids.length]),
    input_lengths:new ort.Tensor('int64',BigInt64Array.of(BigInt(ids.length)),[1]),
    scales:new ort.Tensor('float32',Float32Array.of(cfg.inference?.noise_scale??0.667,cfg.inference?.length_scale??1,cfg.inference?.noise_w??0.8),[3])
  };
  if(Object.keys(cfg.speaker_id_map||{}).length)feeds.sid=new ort.Tensor('int64',BigInt64Array.of(0n),[1]);
  stage('11 running ONNX model');
  const result=await session.run(feeds);
  stage('12 ONNX inference complete');
  const samples=result.output?.data;
  if(!(samples instanceof Float32Array) || !samples.length)throw Error('INVALID_LOCAL_AUDIO');
  return wav(samples,cfg.audio.sample_rate);
}
