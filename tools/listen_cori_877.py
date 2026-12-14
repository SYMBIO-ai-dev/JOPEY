"""Windows 11, Python 3 and Google Chrome. No installation or speech asset downloads."""
import concurrent.futures, hashlib, http.server, os, pathlib, re, secrets
import subprocess, tempfile, threading, urllib.request, time, shutil

REV='877e5416c0cbc6d102958a26a77a27cf86dfc2b3'
BASE='https://raw.githubusercontent.com/SYMBIO-ai-dev/JOPEY/'+REV+'/'
PINS={
    'index.html': '35eed118ac4f69f85589389f0488177124b555401bd8bf7e9ae8cb0a03facb1d',
    'memory-modes.js': '71a467c115477b594523ef38ebd1d4d78c90b8675565c1db2e1b5009836b3994',
    'owner-ui-560.js': '5d2abee6deee1082b1894d9cc5fc25e6aefe1e2542c2620348c34fe76298259c',
    'cori-isolated.mjs': 'f975f39a1d26c745472a56c95a56af0c1645513179c0806587ea1621bb044ff1',
    'piper-voice-560.mjs': '825b491d546438bcb1835d88dcd386daf2322983e6d75ca4a233283bb9e9b7c3',
    'piper-fallback-560.mjs': '7f8739e1b4e2c3d1d52f3ab75264fff83b3b50f9b30704a50a3ff817bfa8cd64',
}
CSP=("default-src 'none'; connect-src 'self'; frame-src 'self'; worker-src blob:; "
     "script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval' blob:; style-src 'self' 'unsafe-inline'; "
     "img-src 'self' data: blob:; media-src blob:; font-src 'self' data:; "
     "form-action 'none'; base-uri 'none'; frame-ancestors 'none'")
PANEL="""
<aside id="coriTest" style="position:fixed;z-index:2147483647;bottom:18px;left:50%;transform:translateX(-50%);width:min(540px,90vw);padding:20px;border-radius:18px;background:#10223b;color:white;box-shadow:0 6px 30px #0005;font:16px/1.45 system-ui">
<strong style="color:#9ee2ff">CORI · Local listening test · 877e5416</strong>
<div id="cue" role="status" style="margin:10px 0">Choose only your existing piper-local folder. Chrome may say “Upload”. The files stay on this computer.</div>
<button type="button" id="hear" style="background:#b9ecff;color:#10223b;border:none;padding:10px 18px;border-radius:10px;font-weight:bold">Choose CORI folder</button>
<button type="button" id="quiet" style="background:#fff;color:#10223b;border:none;padding:10px 18px;border-radius:10px" disabled>Stop</button>
</aside>
"""
HOOK=r"""
// Test harness only. Calls the pinned page's own controls and speech functions.
(()=>{
 const cue=$('cue'), hear=$('hear'), quiet=$('quiet');
 const pick=voiceToggle.nextElementSibling;
 let run=0;
 const sleep=ms=>new Promise(r=>setTimeout(r,ms));
 function off(){if(speechEnabled)voiceToggle.click();else stopSophiaSpeech();}
 function cancel(){
   ++run;off();quiet.disabled=true;hear.disabled=false;
   hear.textContent=folderEngine?'Listen again':'Choose CORI folder';
   cue.textContent='Stopped. Voice is off.';
 }
 quiet.onclick=cancel;
 if(!piperPilotEnabled || !pick || pick.textContent!=='Choose CORI folder'){
   hear.disabled=true;cue.textContent='CORI is unavailable in this Chrome session. No substitute voice will play.';return;
 }
 const audio=()=>piperPilotCoordinator?.bridge?.audio;
 const requireTest=(ok,msg)=>{if(!ok)throw Error(msg)};
 async function sequence(){
   const id=++run;
   hear.disabled=true;quiet.disabled=false;
   async function wait(check,limit=15000){
     const end=performance.now()+limit;
     for(;;){
       requireTest(id===run,'Stopped');
       requireTest(!window.coriFallback,'CORI was unavailable. Browser speech was blocked.');
       if(check())return;
       requireTest(performance.now()<end,'CORI did not finish playing. Check Chrome audio permissions.');
       await sleep(50);
     }
   }
   async function playing(seconds){
     await wait(()=>audio() && !audio().paused && audio().currentTime>seconds);
     return audio();
   }
   async function complete(){
     const a=await playing(.12);
     await wait(()=>!audio() && !speechIsSpeaking(),25000);
     requireTest(a.paused,'Playback did not end.');
   }
   try{
     window.coriFallback=false;
     off();
     cue.textContent='1 / 5 · Voice on. Listen for the greeting.';
     voiceToggle.click();
     await complete();
     cue.textContent='2 / 5 · British pronunciation. Listen for Bath, grass, Tuesday and Leicester.';
     speakSophia('On Tuesday afternoon, I took the train from Bath to London. The grass was green, and the last coach left for Leicester at half past four.');
     await complete();
     cue.textContent='3 / 5 · The counting should stop abruptly, followed by silence.';
     speakSophia('One, two, three, four, five, six, seven, eight, nine, ten, eleven, twelve.');
     const stopped=await playing(1.3);
     stopSophiaSpeech();
     requireTest(stopped.paused && !speechIsSpeaking(),'Stop failed.');
     await sleep(1450);
     if(id!==run)return;
     cue.textContent='4 / 5 · A new reply should interrupt the first without overlap.';
     speakSophia('This sentence will be interrupted before I can finish telling you about the weather in Bristol tomorrow morning.');
     const first=await playing(1.6);
     speakSophia('I have interrupted the previous reply. Can you hear my voice clearly?');
     requireTest(first.paused,'Interruption failed.');
     await complete();
     cue.textContent='5 / 5 · Voice off should cut the final sentence short and leave silence.';
     speakSophia('I am switching my voice off before this sentence comes to an end.');
     const last=await playing(1.65);
     voiceToggle.click();
     speakSophia('This should never be heard.');
     await sleep(1100);
     if(id!==run)return;
     requireTest(!speechEnabled && last.paused && !speechIsSpeaking() && !window.coriFallback,'Voice Off failed.');
     cue.textContent='Finished · CORI played and the controls passed. Voice is off. Close this window when done.';
   }catch(e){
     if(id===run){off();cue.textContent='Test stopped. '+e.message;}
   }finally{
     if(id===run){quiet.disabled=true;hear.disabled=false;hear.textContent='Listen again';}
   }
 }
 new MutationObserver(()=>{
   if(pick.disabled){hear.disabled=true;cue.textContent='Checking all eight CORI files locally…';}
   else if(folderEngine && !quiet.disabled)return;
   else if(folderEngine)sequence();
   else{hear.disabled=false;cue.textContent='The files did not match. Choose the original piper-local folder.';}
 }).observe(pick,{attributes:true,attributeFilter:['disabled']});
 hear.onclick=()=>folderEngine?sequence():pick.click();
})();
"""
def get(name):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(BASE+name,timeout=25) as res:
                data=res.read(250000)
            if hashlib.sha256(data).hexdigest()!=PINS[name]:
                raise ValueError('Preview integrity check failed: '+name)
            return data
        except OSError:
            if attempt==2:raise
            time.sleep(1)
def build():
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        assets=dict(zip(PINS,pool.map(get,PINS)))
    page=assets['index.html'].decode()
    page,n=re.subn(r'<script src="https://[^"]+"[^>]*></script>','',page)
    anchor='function addChatMessage(name,text,kind){'
    if n!=2 or page.count(anchor)!=1: raise ValueError('Unexpected homepage')
    page=page.replace('<body>','<body>'+PANEL,1)
    if PANEL not in page:raise ValueError('Panel not inserted')
    page=page.replace(anchor,HOOK+anchor,1)
    page=page.replace('function speakSophiaBrowser(text){','function speakSophiaBrowser(text){window.coriFallback=true;return;')
    assets['index.html']=page.encode()
    return assets
def serve(assets):
    prefix='/'+secrets.token_hex(16)+'/'
    class Local(http.server.BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_GET(self):
            path=self.path.split('?')[0]
            if self.headers.get('Host')!=self.server.server_address[0]+':'+str(self.server.server_port) or not path.startswith(prefix):
                return self.send_error(404)
            name=path[len(prefix):] or 'index.html'
            if name not in assets:return self.send_error(404)
            data=assets[name]
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8' if name=='index.html' else 'text/javascript')
            self.send_header('Content-Length',str(len(data)))
            self.send_header('Content-Security-Policy',CSP)
            self.send_header('Cache-Control','no-store')
            self.send_header('Permissions-Policy','microphone=(), camera=(), geolocation=()')
            self.send_header('Referrer-Policy','no-referrer')
            self.send_header('X-Content-Type-Options','nosniff')
            self.end_headers()
            self.wfile.write(data)
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Local)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    return server,'http://127.0.0.1:'+str(server.server_port)+prefix+'?cori=local'
def main():
    roots=['PROGRAMFILES','PROGRAMFILES(X86)','LOCALAPPDATA']
    choices=[pathlib.Path(os.environ[k])/'Google/Chrome/Application/chrome.exe' for k in roots if os.environ.get(k)]
    chrome=next((p for p in choices if p.is_file()),None)
    if not chrome:raise SystemExit('Google Chrome was not found.')
    print('Preparing the verified JOPEY preview. No voice assets will be downloaded.')
    server,url=serve(build())
    profile=tempfile.mkdtemp(prefix='JOPEY-CORI-')
    try:
        subprocess.run([str(chrome),'--user-data-dir='+profile,'--no-first-run','--no-default-browser-check',
                        '--disable-background-mode','--disable-sync','--disable-extensions','--app='+url],check=True)
    finally:
        server.shutdown()
        server.server_close()
        shutil.rmtree(profile,ignore_errors=True)
if __name__=='__main__':main()
