from playwright.sync_api import sync_playwright
from pathlib import Path
from urllib.parse import urlsplit
import time,json,os
root='https://jopey.uk/'
import hashlib,subprocess
# Run from the repository root with Playwright. All website requests are intercepted.
baseline=Path(os.environ['JOPEY_BASELINE']).read_bytes() if 'JOPEY_BASELINE' in os.environ else subprocess.check_output(['git','show','b3982d409e58dec3df944cd8ebefc225ff634d03:index.html'])
assert hashlib.sha256(baseline).hexdigest()=='e48fcda4656edf1cd05e6720786b50960b8c0f999b6023a939b992b2039a9870'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--disable-gpu'])
 def check(html,query):
  p=b.new_page(viewport={'width':1366,'height':768})
  p.set_default_timeout(3500)
  errors=[];chat=[];calls=[];unexpected=[];state={'bad':True,'identity':False,'signout':False}
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.on('dialog',lambda d:d.accept())
  def route(r):
   req=r.request;u=urlsplit(req.url);path=u.path.strip('/')
   if u.netloc=='jopey.uk':
    if not path:return r.fulfill(body=baseline if html=="pub" else Path(html).read_bytes(),content_type='text/html; charset=utf-8')
    if path in ['owner-ui-560.js','development-journal.js','memory-modes.js','cori-isolated.mjs','piper-fallback-560.mjs','piper-voice-560.mjs']:return r.fulfill(path=path,content_type='text/javascript')
    if path=='identity-core-v1.4.json':
     return r.fulfill(json={'identity':{'name':'JOPEY','version':'1.4','identity_statement':'Synthetic'},'core_values':[],'reasoning_principles':['test']} if state['identity'] else {})
   if u.netloc=='challenges.cloudflare.com':return r.fulfill(content_type='text/javascript',body="window.turnstile={render:(e,o)=>{window.resetMock=()=>o.callback('dummy');setTimeout(()=>o.callback('dummy'),20);return 1},reset(){resetMock()}};window.sophiaTurnstileOnload()")
   if u.netloc=='api.jopey.uk':
    data=req.post_data_json if req.post_data else {}
    auth=req.headers.get('authorization')
    calls.append((path,auth,data))
    def respond(value,status=200):return r.fulfill(json=value,status=status,headers={'Access-Control-Allow-Origin':'https://jopey.uk'})
    if not path:
     chat.append(data)
     if data['messages'][-1]['content'].startswith('fail test'):return respond({'error':'synthetic failure'},500)
     return respond({'response':'Synthetic reply '+str(len(chat))})
    if path=='account/sign-in':return respond({'session':'b'*64,'expiresAt':int(time.time())+1200})
    if path=='account/private-state':return respond({'document':{'memoryMode':'manual','memories':['synthetic']*(8 if state['bad'] else 9)},'revision':7})
    if path=='account/sign-out':return respond({} if state['signout'] else {'error':'retry'},200 if state['signout'] else 503)
    if path=='account/develop':
     cmd=data['command']
     return respond({'result':{'state':'VERIFIED_REASONING','steps':[{'id':'a','decimal':'42'}]} if cmd.startswith('/reason') else {'state':'VERIFIED_BOUNDED','receipt':{'operation':cmd.split()[1],'id':'sample','proof':'test'},'evidence':{'source':'sample output'}}})
   unexpected.append(req.url);r.abort()
  p.route('**/*',route)
  p.add_init_script("""if(top===self && location.origin==='https://jopey.uk'){
    localStorage.setItem('sophia_saved_memories',JSON.stringify(['test green','test blue']));
    window.heard=[];speechSynthesis.speak=u=>heard.push(u.text);
    window.SpeechRecognition=class{constructor(){window.rec=this} start(){this.onstart()}stop(){}};
    window.chosen=0;document.addEventListener('change',e=>{if(e.target.webkitdirectory)chosen++},true);
  }""")
  if query.startswith('?'):
   p.goto(root+'?cori=local')
   assert p.evaluate('jopeyOwnerButton.hidden && jopeyOwnerPanel.hidden && !window.rec && chosen===0')
   assert not calls and not p.workers
   p.goto('about:blank')
  p.goto(root+query)
  def js(expr):return p.evaluate(expr)
  def click(sel):p.locator(sel).first.evaluate('e=>e.click()')
  def nav(v):click('[data-view='+v+']');assert p.locator('#view-'+v).evaluate("e=>e.classList.contains('active')")
  def until(expr):
   for _ in range(70):
    if js(expr):return
    p.wait_for_timeout(40)
   raise AssertionError((expr,errors,unexpected,js('document.querySelector("#status").textContent')))
  assert js('jopeyOwnerButton.hidden && !jopeyOwnerPanel.hidden && !window.rec && chosen===0')
  click('#jopeyOwnerClose')
  layout=[]
  for width in [1366,390,320]:
   p.set_viewport_size({'width':width,'height':760});p.wait_for_timeout(220)
   layout.append(js('[openingInput.getBoundingClientRect().toJSON(),document.documentElement.scrollWidth]'))
   assert p.locator('#openingInput').is_visible()
  p.set_viewport_size({'width':1366,'height':768})
  views=js("Array.from(document.querySelectorAll('#sidebar [data-view]'),e=>e.dataset.view)")
  assert len(views)>=12
  for v in views:nav(v)
  nav('chat')
  click('#startButton');until("startButton.textContent.includes('again')")
  state['identity']=True;click('#startButton');until("!userInput.disabled && startButton.textContent.includes('ready')")
  def send(msg):
   p.locator('#userInput').fill(msg);click('#sendButton');until('!sendButton.disabled')
   return js('conversation.lastElementChild.textContent')
  assert 'Sign in' in send('/develop recall sample')
  nav('memory')
  assert js('memoryMode.value==="manual" && memoryChoices.querySelectorAll("input").length===2')
  click('#memoryChoices input');nav('chat')
  assert 'Synthetic reply' in send('hello')
  assert chat[-1]['memories']==['test green']
  assert 'Synthetic reply' in send('/verify 20% of 120')
  assert chat[-1]['memories']==[] and chat[-1]['messages'][-1]['content'].startswith('/verify 20% of 120')
  send('fail test');assert 'Synthetic reply' in send('recover chat')
  assert not any(m['content'].startswith('fail test') for m in chat[-1]['messages'])
  nav('memory');p.locator('#newMemory').fill('test amber');click('#addMemory')
  with p.expect_download() as d:click('#exportMemoryBackup')
  saved=json.loads(d.value.path().read_text());assert 'test amber' in saved['memories']
  p.locator('#memoryBackupFile').set_input_files({'name':'synthetic.json','mimeType':'application/json','buffer':b'["test indigo"]'})
  until("localStorage.getItem('sophia_saved_memories').includes('test indigo')")
  nav('chat')
  def signin():
   js("jopeyOwnerKey.value='a'.repeat(64)");click('#jopeyOwnerSubmit')
  signin();until("jopeyOwnerStatus.textContent.includes('NINE_MEMORY')")
  state['bad']=False;signin();until("jopeyOwnerButton.textContent==='Sign Out'")
  click('#jopeyOwnerRecovery');until("jopeyOwnerStatus.textContent.includes('revision 7')")
  click('#jopeyOwnerClose')
  for cmd,out in [('/develop build sample','Verified build'),('/develop recall sample','Verified recall'),('/reason sample','a = 42')]:assert out in send(cmd)
  assert len(chat)==4
  click('#jopeyOwnerButton');until("jopeyOwnerStatus.textContent.includes('could not')")
  assert js("jopeyOwnerButton.textContent==='Sign Out'")
  state['signout']=True;click('#jopeyOwnerButton');until("jopeyOwnerButton.textContent==='Sign In'")
  assert 'Sign in' in send('/reason sample')
  assert all(auth==('Bearer '+'b'*64 if path and path!='account/sign-in' else None) for path,auth,_ in calls)
  assert js("!JSON.stringify([localStorage,sessionStorage,location.href]).includes('b'.repeat(64)) && !jopeyOwnerKey.value")
  click('#voiceToggle')
  if not query.startswith('?'):assert js('heard.length>0')
  click('#voiceToggle');click('#listenToggle')
  js("rec.onresult({resultIndex:0,results:[Object.assign([{transcript:'synthetic spoken question'}],{isFinal:true})]})")
  until('!sendButton.disabled');click('#listenToggle')
  assert chat[-1]['messages'][-1]['content'].startswith('synthetic spoken')
  print(html,query,'PASS',len(calls),'API requests, errors',errors,'other',unexpected,'layout',[x[1] for x in layout])
  assert not errors and not unexpected
  p.close();return layout
 ref=check('pub','#owner-sign-in')
 for query in ['#owner-sign-in','?cori=local#owner-sign-in']:assert check('index.html',query)==ref
 b.close()
