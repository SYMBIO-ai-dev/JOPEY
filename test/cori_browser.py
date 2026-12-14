"""Run from repository root after building pilot-local. Requires Playwright."""
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import os
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory='pilot-local'))
Thread(target=server.serve_forever,daemon=True).start()
root=f'http://127.0.0.1:{server.server_port}/'
def until(p,expr):
 for _ in range(150):
  if p.evaluate(expr):return
  p.wait_for_timeout(100)
 raise AssertionError(expr)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--disable-gpu'])
 errors=[]
 print(b.version)
 def page(ua='Desktop',ram=8,missing=False):
  p=b.new_page(user_agent=ua)
  p.set_default_timeout(15000)
  paths=[]
  def route(r):
   url=r.request.url
   paths.append(url)
   if not url.startswith(root) or (missing and url.endswith('.onnx')):r.abort()
   else:r.continue_()
  p.route('**/*',route)
  p.on('pageerror',lambda e:errors.append(str(e)[:130]))
  p.on('console',lambda m:print(m.text[:125]) if 'Piper' in m.text else None)
  p.add_init_script('''Object.defineProperties(navigator,{deviceMemory:{value:%s},hardwareConcurrency:{value:8}});
  if(window!==top)return;
  window.sent=[];
  const send=MessagePort.prototype.postMessage;
  MessagePort.prototype.postMessage=function(value,...args){if(value?.text)sent.push(value.text);return send.call(this,value,...args)};
  window.plays=[];window.nativeCalls=0;window.violations=[];
  document.addEventListener('securitypolicyviolation',e=>violations.push(e.blockedURI));
  const play=HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play=async function(){await play.call(this);plays.push(this)};
  speechSynthesis.getVoices=()=>[{localService:true,lang:'en-GB'}];window.SpeechSynthesisUtterance=class {};speechSynthesis.speak=()=>nativeCalls++;'''%ram)
  p.goto(root+'?piperPilot=1')
  return p,paths
 p,paths=page()
 p.evaluate("document.querySelector('#voiceToggle').click()")
 until(p,'plays.length===1 && plays[0].currentTime>0')
 p.evaluate('jopeyPiperPilot.welcome()')
 until(p,'plays.length===2 && plays[0].paused && !plays[1].paused')
 assert 'JOPEY' in p.evaluate('sent.at(-1)')
 frame=p.frames[-1]
 assert frame.evaluate("self.origin==='null' && (()=>{try{return !parent.document}catch{return true}})()")
 assert p.workers
 assert p.workers[-1].evaluate("typeof document==='undefined' && typeof localStorage==='undefined' && self.origin==='null'")
 p.evaluate("document.querySelector('#voiceToggle').click()")
 assert p.locator('#voiceToggle').get_attribute('aria-pressed')=='false'
 p.evaluate('jopeyPiperPilot.welcome()')
 assert p.evaluate('sent.length===2')
 p.evaluate("document.querySelector('#voiceToggle').click()")
 until(p,'plays.length===3')
 p.click('#jopeyPilotStop')
 assert p.evaluate('plays[2].paused && !jopeyPiperPilot.speaking()')
 p.evaluate('jopeyPiperPilot.sampleTurn()')
 until(p,"plays.length===4 && !jopeyPiperPilot.speaking()")
 assert p.evaluate("sent.at(-1)==='Your answer is forty two' && !sent.join('').includes('canary')")
 for i in (5,6):
  p.evaluate("jopeyPiperPilot.reply('Hello again')")
  until(p,f'plays.length==={i} && !jopeyPiperPilot.speaking()')
 assert p.evaluate('nativeCalls===0 && violations.length===0')
 assert all(u.startswith(root) and 'Hello' not in u for u in paths)
 print('play, interrupt, stop, repeat PASS',len(paths),p.evaluate('violations'))
 p.evaluate("fetch('https://example.invalid/probe').catch(()=>{})")
 until(p,"violations.some(x=>x.includes('example.invalid'))")
 assert all(u.startswith(root) for u in paths)
 p.close()
 for ua,ram,missing in [('Android Mobile',8,False),('CrOS',8,False),('Desktop',4,False),('Desktop',8,True)]:
  p,paths=page(ua,ram,missing)
  p.click('#jopeyPilotSay')
  until(p,'nativeCalls>0')
  assert p.evaluate('plays.length===0') and all(u.startswith(root) for u in paths)
  assert any('.onnx' in u for u in paths)==missing
  print('fallback PASS',ua,ram,missing)
  p.close()
 p,paths=page('iPhone Mobile')
 p.evaluate('speechSynthesis.getVoices=()=>[{localService:false,lang:"en-US"}]')
 p.click('#jopeyPilotSay')
 assert p.evaluate('nativeCalls===0 && !jopeyPiperPilot.speaking()')
 assert not any('piper-local/' in u for u in paths)
 print('remote-only native voice suppressed PASS')
 p.close()
 p,paths=page()
 p.evaluate("jopeyPiperPilot.reply('Cancel before loading');jopeyPiperPilot.stop()")
 p.wait_for_timeout(900)
 assert p.evaluate('nativeCalls===0 && !jopeyPiperPilot.speaking() && plays.length===0')
 assert not any('.onnx' in u for u in paths)
 print('early stop PASS')
 assert not errors, errors
 b.close()
server.shutdown()
