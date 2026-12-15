// Generated pins from tools/cori-lock.json, checked before transfer.
const pins = {
  "vendor/ort/ort.wasm.min.js": {
    "sha256": "654435ead2d823e56d5893ec53be49f6ddb7e827096561aae63501071470cf23",
    "bytes": 145070
  },
  "vendor/ort/ort-wasm-simd.wasm": {
    "sha256": "6783fcd6647ce1b426a527c31412a9c40894552faa609e9c931b3239a3438071",
    "bytes": 10551547
  },
  "vendor/ort/ort-wasm.wasm": {
    "sha256": "969afd00c79afead28a90b6acd01bd64abe4b5ac8bc9650c3dee3aefc6e0cea6",
    "bytes": 9726745
  },
  "vendor/phonemize/piper_phonemize.js": {
    "sha256": "fef0c2fc442d24fdef5c7c7cc37d5da2314407640fe11ab1bfe347c723dff19b",
    "bytes": 120714
  },
  "vendor/phonemize/piper_phonemize.wasm": {
    "sha256": "b777cd107a91d2bcc6a1ea46f2c26a662a7407394fe84589198aeaa83dd7a9d6",
    "bytes": 635212
  },
  "vendor/phonemize/piper_phonemize.data": {
    "sha256": "29f1025eb23a5b5c192cd14a6efbce4509402ff265405072ee6f7d1a09b78f8c",
    "bytes": 18077249
  },
  "models/en_GB-cori-medium.onnx": {
    "sha256": "2e0a55e140de672aa19b182602b407607bd2e6c35fc6020c0b1516053c02e995",
    "bytes": 63221984
  },
  "models/en_GB-cori-medium.onnx.json": {
    "sha256": "7204f5ead17759278419129290e51ebb414f09f7ac6cd0e567532592956bbbac",
    "bytes": 6354
  }
};

// The older phonemizer emits separate vowels. Use the model's Piper 1.5 map.
export function encode(parts,cfg) {
  const map=cfg.phoneme_id_map;
  const ids=[...map['^'],...map['_']];
  for(let i=0;i<parts.length;i++){
    let key=parts[i];
    if(cfg.vowel_clusters.some(([a,b])=>a===key && b===parts[i+1])) key+=parts[++i];
    if(Object.hasOwn(map,key)) ids.push(...map[key],...map['_']);
  }
  if(ids.length<=2 || ids.length>1200) throw Error('PHONEMES');
  return ids.concat(map['$']);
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

// Runs in a dedicated worker under an opaque sandbox origin, with no HTTP access.
function engine(){
  let session, phon, cfg, parts;
  const url=(bytes,type)=>URL.createObjectURL(new Blob([bytes],{type}));
  async function initialize(files){
    const memory=new Map();
    self.fetch=async key=>{if(!memory.has(String(key)))throw Error('NETWORK_DISABLED');return new Response(memory.get(String(key)),{headers:{'Content-Type':'application/wasm'}});};
    const vendor=name=>files['vendor/'+name];
    const js=name=>url(vendor(name),'text/javascript');
    importScripts(js('ort/ort.wasm.min.js'),js('phonemize/piper_phonemize.js'));
    ort.env.wasm.numThreads=1;
    ort.env.wasm.wasmPaths={};
    for(const name of ['ort-wasm.wasm','ort-wasm-simd.wasm']){
      ort.env.wasm.wasmPaths[name]=url(vendor('ort/'+name),'application/wasm');
      memory.set(ort.env.wasm.wasmPaths[name],vendor('ort/'+name));
    }
    const key='models/en_GB-cori-medium.onnx';
    cfg=JSON.parse(new TextDecoder().decode(files[key+'.json']));
    session=await ort.InferenceSession.create(files[key],{executionProviders:['wasm']});
    phon=await createPiperPhonemize({
      wasmBinary:vendor('phonemize/piper_phonemize.wasm'),
      getPreloadedPackage:()=>vendor('phonemize/piper_phonemize.data'),
      print:line=>{parts=JSON.parse(line).phonemes;}, printErr:()=>{}
    });
  }
  onmessage=async({data})=>{
    try {
      if(data.files){
        await initialize(data.files);
        postMessage({ready:true});
        return;
      }
      parts=null;
      const rc=phon.callMain(['-l',cfg.espeak.voice,'--input',JSON.stringify([{text:data.text}]),'--espeak_data','/espeak-ng-data']);
      if(rc || !Array.isArray(parts)) throw Error('SPEECH');
      const ids=encode(parts,cfg);
      const c=cfg.inference;
      const result=await session.run({
        input:new ort.Tensor('int64',BigInt64Array.from(ids,BigInt),[1,ids.length]),
        input_lengths:new ort.Tensor('int64',BigInt64Array.of(BigInt(ids.length)),[1]),
        scales:new ort.Tensor('float32',Float32Array.of(c.noise_scale,c.length_scale,c.noise_w),[3])
      });
      const samples=result.output.data;
      if(!samples.length || samples.length>22050*90 || !samples.every(Number.isFinite)) throw Error('AUDIO');
      postMessage({id:data.id,audio:wav(samples,cfg.audio.sample_rate)});
    }catch{postMessage({failed:true});}
  };
}
function relay(){
  addEventListener('message',event=>{
    if(event.source!==parent || !event.ports.length)return;
    const port=event.ports[0];
    const worker=new Worker(URL.createObjectURL(new Blob([event.data],{type:'text/javascript'})));
    worker.onmessage=e=>port.postMessage(e.data);
    worker.onerror=()=>port.postMessage({failed:true});
    port.onmessage=e=>worker.postMessage(e.data,e.data.files?Object.values(e.data.files):[]);
  },{once:true});
}
let active, serial=0;
function shutdown(state){
  if(active===state)active=null;
  clearTimeout(state.timer);
  state.abort.abort();
  state.frame.remove();
  state.port.close();
  state.reject?.(Error('CORI_UNAVAILABLE'));
  state.reject=null;
}
let selected=null;
async function check(bytes,pin){
    const digest=new Uint8Array(await crypto.subtle.digest('SHA-256',bytes));
    if(bytes.byteLength!==pin.bytes || Array.from(digest,x=>x.toString(16).padStart(2,'0')).join('')!==pin.sha256)throw Error('PIN');
    return bytes;
}
export function release(){
  if(active)shutdown(active);
  selected=null;
}
export async function selectFiles(list,current=()=>true){
  const candidate=new Map();
  for(const file of list){
    const path=file.webkitRelativePath.split('/').slice(1).join('/');
    if(!Object.hasOwn(pins,path))continue;
    if(candidate.has(path) || file.size!==pins[path].bytes)throw Error('SIZE');
    candidate.set(path,file);
  }
  if(candidate.size!==Object.keys(pins).length)throw Error('INCOMPLETE');
  for(const [path,file] of candidate){
    if(!current())throw Error('CANCELLED');
    await check(await file.arrayBuffer(),pins[path]);
  }
  if(!current())throw Error('CANCELLED');
  release();
  selected=candidate;
}
async function start(state){
  const files={};
  const source=selected;
  for(const [path,pin] of Object.entries(pins)){
    if(active!==state)return;
    let bytes;
    if(source){
      bytes=await source.get(path).arrayBuffer();
    }else{
      // The public visitor path serves pinned assets from JOPEY's own origin.
      // No visitor directory selection or third-party runtime connections.
      const loopback=location.hostname==='127.0.0.1';
      const publicSite=location.origin==='https://jopey.uk';
      if(!loopback && !publicSite)throw Error('ORIGIN');
      const privatePilot=loopback && new URLSearchParams(location.search).get('piperPilot')==='1';
      const prefix=privatePilot?'./piper-local/':'./cori-public/';
      const fetchPinned=async name=>{
        const target=new URL(prefix+name,import.meta.url);
        if(target.origin!==location.origin)throw Error('CROSS_ORIGIN');
        const response=await fetch(target,{credentials:'omit',mode:'same-origin',redirect:'error',referrerPolicy:'no-referrer',signal:state.abort.signal});
        if(!response.ok || response.url!==target.href)throw Error('ASSET');
        return response.arrayBuffer();
      };
      if(path==='models/en_GB-cori-medium.onnx' && !privatePilot){
        // Cloudflare's static assets must each be <=25 MiB. Three pieces
        // reassemble to the ORIGINAL pinned model before SHA-256 checking.
        const pieces=[];
        for(let i=0;i<3;i++){
          const part=await fetchPinned(path+'.part'+String(i).padStart(2,'0'));
          const expected=i<2?24*1024*1024:pin.bytes-48*1024*1024;
          if(part.byteLength!==expected)throw Error('CHUNK_SIZE');
          pieces.push(new Uint8Array(part));
        }
        bytes=new Uint8Array(pin.bytes);
        let offset=0;
        for(const piece of pieces){bytes.set(piece,offset);offset+=piece.byteLength;}
        bytes=bytes.buffer;
      }else{
        bytes=await fetchPinned(path);
      }
    }
    await check(bytes,pin);
    files[path]=bytes;
  }
  if(active!==state)return;
  const frame=state.frame;
  frame.hidden=true;
  frame.sandbox='allow-scripts';
  frame.referrerPolicy='no-referrer';
  frame.onload=()=>{
    if(active!==state)return;
    const source=[encode,wav,engine].map(fn=>fn.toString()).join('\n')+'\nengine();';
    frame.contentWindow.postMessage(source,'*',[state.peer]);
    state.port.postMessage({files},Object.values(files));
  };
  frame.srcdoc=`<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline' 'wasm-unsafe-eval' blob:; connect-src 'none'; worker-src blob:; base-uri 'none'; form-action 'none'"><script>(${relay.toString()})();</script>`;
  document.body.append(frame);
}
export function predict({text,voiceId,signal}){
  if(signal?.aborted)throw Error('CANCELLED');
  if(voiceId!=='en_GB-cori-medium'||typeof text!=='string'||!text.trim()||text.length>280)throw Error('INPUT');
  if(active?.reject)shutdown(active);
  return new Promise((resolve,reject)=>{
    if(!active){
      const channel=new MessageChannel();
      active={frame:document.createElement('iframe'),abort:new AbortController(),port:channel.port1,peer:channel.port2};
    }
    const state=active,id=++serial;
    state.reject=reject;
    signal?.addEventListener('abort',()=>{if(active===state && serial===id && state.reject)shutdown(state);},{once:true});
    clearTimeout(state.timer);
    // A cold public download may require more time than the local-file pilot.
    const publicLoading=!selected && location.origin==='https://jopey.uk';
    state.timer=setTimeout(()=>shutdown(state),publicLoading?45000:10500);
    const speak=()=>state.port.postMessage({text,id});
    state.port.onmessage=({data})=>{
      if(state!==active)return;
      if(data.ready){state.ready=true;speak();return;}
      if(data.failed||data.id!==id||!(data.audio instanceof Blob)||data.audio.type!=='audio/wav'){shutdown(state);return;}
      clearTimeout(state.timer);
      state.reject=null;
      state.timer=setTimeout(()=>shutdown(state),60000);
      resolve(data.audio);
    };
    if(state.ready)speak();
    else start(state).catch(()=>shutdown(state));
  });
}
addEventListener('pagehide',()=>{if(active)shutdown(active);});
