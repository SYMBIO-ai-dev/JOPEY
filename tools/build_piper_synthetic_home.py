#!/usr/bin/env python3
"""Build an isolated Chrome-only test copy of JOPEY's actual homepage.
This is not a production build. Only synthetic messages, no API requests.
"""
from pathlib import Path
import hashlib
import json
import shutil

ROOT=Path(__file__).resolve().parent.parent
DEST=ROOT/"pilot-local"
ALLOW=("memory-modes.js","owner-ui-560.js","piper-voice-560.mjs",
       "piper-fallback-560.mjs","piper-local-backend-560.mjs",
       "piper-network-audit.html","cori-isolated.mjs")
MARKER='function addChatMessage(name,text,kind){'
CSP=("default-src 'self' data: blob:; connect-src 'self'; "
     "script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval' blob:; "
     "style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; "
     "media-src 'self' blob:; worker-src 'self' blob:; "
     "font-src 'self' data:; frame-src 'self'; object-src 'none'; "
     "form-action 'none'; base-uri 'none'")
TEST_HOOK = """
// Local-only synthetic conversation test. Never present in JOPEY production.
if(location.hostname==='127.0.0.1'&&location.search.includes('piperPilot=1')){
  window.jopeyPiperPilot={
    reply(text){
      if(typeof text!=='string'||text.length>1000)throw Error('SYNTHETIC_TEXT_REQUIRED');
      if(!speechEnabled){speechEnabled=true;voiceToggle.textContent='Voice: On';voiceToggle.setAttribute('aria-pressed','true');}
      addChatMessage('JOPEY',text,'sophia');
    },
    welcome(){renderWelcome();},
    async sampleTurn(){
      const savedFetch=window.fetch;
      const previous={ready,turnstileToken};
      ready=true; turnstileToken='synthetic';
      input.value='Synthetic local check';
      window.fetch=(url,opts)=>String(url)===WORKER_URL
        ? Promise.resolve(Response.json({response:"Your answer is forty two. [[SOPHIA_MEMORY:canary]]"}))
        : savedFetch(url,opts);
      try{await sendMessage();}
      finally{window.fetch=savedFetch;ready=previous.ready;turnstileToken=previous.turnstileToken;}
    },
    speaking(){return speechIsSpeaking();},
    stop(){stopSophiaSpeech();},
    disable(){speechEnabled=false;stopSophiaSpeech();voiceToggle.textContent='Voice: Off';voiceToggle.setAttribute('aria-pressed','false');}
  };
}
"""
OVERLAY = """\
<div id="jopeyPilotToolbar" style="position:fixed;bottom:10px;right:10px;z-index:999999;
 background:#17243a;color:#fff;border:2px solid #83b4e9;border-radius:12px;
 padding:14px;max-width:330px;font:14px system-ui;">
 <strong>LOCAL SYNTHETIC VOICE TEST ONLY</strong>
 <p>Owner accounts and live chat are disabled by the test-page CSP.</p>
 <button type="button" id="jopeyPilotSay">Speak sample</button>
 <button type="button" id="jopeyPilotInterrupt">Interrupt</button>
 <button type="button" id="jopeyPilotStop">Stop</button>
 <span id="jopeyPilotStatus" role="status"></span>
</div>
<script>
(()=>{
 const status=document.getElementById('jopeyPilotStatus');
 function run(text){
   if(!window.jopeyPiperPilot){status.textContent='Main homepage speech not ready';return;}
   window.jopeyPiperPilot.reply(text);
   status.textContent='Synthetic reply sent to original JOPEY speech route';
 }
 document.getElementById('jopeyPilotSay').onclick=()=>run('Hello, this is JOPEY speaking with Cori in a private browser test.');
 document.getElementById('jopeyPilotInterrupt').onclick=()=>run('I have stopped the previous reply and started a new response.');
 document.getElementById('jopeyPilotStop').onclick=()=>{
   window.jopeyPiperPilot?.stop();status.textContent='Stop requested';
 };
})();
</script>
"""
def build():
    if DEST.exists():
        raise SystemExit("pilot-local exists: refusing overwrite. Preserve the previous test.")
    src=(ROOT/"index.html").read_text(encoding="utf-8")
    if src.count(MARKER)!=1 or src.count("<head>")!=1 or src.count("</body>")!=1:
        raise SystemExit("Exact original homepage anchors have changed; stopped safely.")
    if 'get("piperPilot")==="1"' not in src:
        raise SystemExit("Pilot-gated Piper integration absent; refusing to build.")
    import re
    src,count=re.subn(r'<script src="https://(?:challenges.cloudflare.com/turnstile/|jopey.uk/development-journal)[^>]*></script>', '',src)
    if count!=2:raise SystemExit("Unexpected external script inventory")
    DEST.mkdir()
    try:
        page=src.replace("<head>", '<head><meta http-equiv="Content-Security-Policy" content="' + CSP + '">', 1)
        page=page.replace(MARKER,TEST_HOOK+MARKER,1)
        page=page.replace("</body>",OVERLAY+"</body>",1)
        (DEST/"index.html").write_text(page,encoding="utf-8")
        for name in ALLOW:
            p=ROOT/name
            if not p.is_file():raise FileNotFoundError(name)
            shutil.copy2(p,DEST/name)
        if (ROOT/"piper-local").is_dir():
            import verify_piper_local as verifier
            verifier.main()
            shutil.copytree(ROOT/"piper-local",DEST/"piper-local")
        sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
        inventory={p.relative_to(DEST).as_posix():sha(p)
                   for p in DEST.rglob("*") if p.is_file()}
        (DEST/"PILOT_HASHES.json").write_text(json.dumps({
            "status":"LOCAL_ONLY_SYNTHETIC_NOT_PRODUCTION",
            "assets":inventory},indent=2)+chr(10),encoding="utf-8")
        print("Synthetic homepage prepared:",DEST)
        print("Local-only: py -m http.server 8765 --bind 127.0.0.1")
        print("In Chrome: http://127.0.0.1:8765/pilot-local/?piperPilot=1")
        print("Never sign in or enter real messages in the local synthetic test.")
    except:
        shutil.rmtree(DEST)
        raise
if __name__=="__main__": build()
