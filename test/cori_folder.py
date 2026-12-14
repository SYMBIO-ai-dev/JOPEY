"""Chromium test of the exact candidate with a simulated HTTPS origin. All requests intercepted."""
from pathlib import Path
import os, tempfile, shutil
from playwright.sync_api import sync_playwright
def until(expr):
 for i in range(160):
  if p.evaluate(expr):return
  p.wait_for_timeout(100)
 raise AssertionError(expr)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--disable-gpu'])
 p=b.new_page()
 origin='https://jopey.uk/'
 seen=[]
 errors=[]
 def route(r):
  seen.append(r.request.url)
  f=r.request.url.removeprefix(origin).split('?')[0] or 'index.html'
  if r.request.url.startswith(origin) and f in ('index.html','owner-ui-560.js','memory-modes.js','development-journal.js','piper-voice-560.mjs','cori-isolated.mjs','piper-fallback-560.mjs'):
   r.fulfill(path=f,content_type='text/html' if f=='index.html' else 'text/javascript')
  else:r.abort()
 p.route('**/*',route)
 p.on('pageerror',lambda err:errors.append(str(err)[:120]))
 p.on('console',lambda m:print(m.text[:115]) if 'Piper' in m.text else None)
 p.add_init_script("""if(top===self){
 Object.defineProperties(navigator,{deviceMemory:{value:8},hardwareConcurrency:{value:8}});
 window.plays=[];const play=HTMLMediaElement.prototype.play;
 HTMLMediaElement.prototype.play=async function(){await play.call(this);plays.push(this)};
 window.calls=0;speechSynthesis.speak=()=>calls++;
 }""")
 p.goto(origin+'?piperPilot=1')
 assert not p.locator('button',has_text='Choose CORI folder').count()
 assert not any('piper-local/' in url for url in seen)
 p.goto(origin+'?cori=local')
 seen.clear()
 def choose(directory):
  with p.expect_file_chooser(timeout=4000) as picker:
   p.locator('button',has_text='Choose CORI folder').evaluate('el=>el.click()')
  picker.value.set_files(Path(directory).resolve(),timeout=5000)
  until("!Array.from(document.querySelectorAll('button')).some(b=>b.textContent.includes('CORI') && b.disabled)")
 with tempfile.TemporaryDirectory() as tmp:
  clone=Path(tmp)/'piper-local'
  shutil.copytree('piper-local',clone)
  cfg=next((clone/'models').glob('*.json'))
  raw=cfg.read_bytes()
  cfg.write_bytes(bytes([raw[0]^1])+raw[1:])
  choose(clone)
  assert p.locator('button',has_text='Choose CORI folder').count()
  assert not p.workers
 choose('old')
 assert p.locator('button',has_text='Choose CORI folder').count()
 choose('piper-local')
 until("document.body.textContent.includes('Disconnect CORI')")
 p.evaluate("document.querySelector('#voiceToggle').click()")
 until("plays.length===1 && plays[0].currentTime>0")
 assert p.evaluate('calls===0')
 assert p.workers[-1].evaluate('self.origin==="null"')
 assert p.workers[-1].evaluate("""()=>new Promise(resolve=>{
    const x=new XMLHttpRequest();
    x.onerror=()=>resolve(true);x.onload=()=>resolve(false);
    x.open('GET','https://example.invalid/denied');x.send();
 })""")
 assert p.workers[-1].evaluate("""async()=>{try{await fetch('https://example.invalid/no');return false}catch{return true}}""")
 p.locator('button',has_text='Disconnect CORI').evaluate('el=>el.click()')
 assert p.evaluate("plays[0].paused && !document.querySelector('iframe[sandbox]')")
 assert all(u in [origin+n for n in ['cori-isolated.mjs','piper-voice-560.mjs','piper-fallback-560.mjs']] for u in seen),seen
 assert not errors,errors
 print('PASS isolated HTTPS, opt-in, wrong folder, verified folder, playback, blocked network, disconnect',seen)
 b.close()
