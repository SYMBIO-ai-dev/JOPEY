#!/usr/bin/env python3
"""Offline whole-page Chromium integration check for JOPEY New Chat.
No Cloudflare, AI, GitHub or other external network calls are made.
Run against the checked-out index.html; third-party scripts are removed only
from the generated local test copy. Real app scripts and DOM are retained.
"""
from pathlib import Path
import re
import sys

root=Path(__file__).resolve().parents[1]
original=(root/"index.html").read_text(encoding="utf-8")
assert original.count('id="newChatButton"')==1, "New Chat button missing"
assert 'messages.length=0;' in original, "Conversation reset missing"

prelude=r'''
<script>
(function(){
  const nine=Array.from({length:9},(_,i)=>"Synthetic test memory "+(i+1));
  localStorage.setItem("sophia_saved_memories",JSON.stringify(nine));
  window.__jopeyCalls=[];
  window.__blocked=[];
  window.__holdNext=false;
  window.__releaseReply=null;
  window.__confirmResult=true;
  window.__confirmCount=0;
  window.confirm=function(){window.__confirmCount++;return window.__confirmResult;};
  const expires=Math.floor(Date.now()/1000)+3600;
  const token=btoa(JSON.stringify({exp:expires})).replace(/\+/g,"-").replace(/\//g,"_").replace(/=/g,"")+".test-only";
  const identity={identity:{name:"JOPEY",version:"1.4",identity_statement:"Offline integration test only"},
                  core_values:[],reasoning_principles:{verified:true}};
  window.fetch=async function(url,opts={}){
    const target=String(url);
    if(target==="https://jopey.uk/identity-core-v1.4.json")
      return new Response(JSON.stringify(identity),{status:200,headers:{"Content-Type":"application/json"}});
    if(target==="https://api.jopey.uk"){
      const payload=JSON.parse(opts.body);
      window.__jopeyCalls.push(payload);
      if(window.__holdNext){
        window.__holdNext=false;
        return await new Promise(resolve=>{window.__releaseReply=()=>resolve(
          new Response(JSON.stringify({response:"Offline answer",chatSession:token}),
          {status:200,headers:{"Content-Type":"application/json"}}))});
      }
      return new Response(JSON.stringify({response:"Offline answer",chatSession:token}),
                          {status:200,headers:{"Content-Type":"application/json"}});
    }
    window.__blocked.push(target);
    throw new Error("External network request blocked: "+target);
  };
  window.turnstile={
    render:function(_host,options){window.__turnstileOptions=options;return 17;},
    reset:function(){if(window.__turnstileOptions)window.__turnstileOptions.callback("offline-only");},
    remove:function(){}
  };
  window.addEventListener("error",e=>(window.__pageErrors??=[]).push(String(e.message)));
  window.addEventListener("unhandledrejection",e=>(window.__pageErrors??=[]).push(String(e.reason)));
})();
</script>
'''
test_script=r'''
<script type="module">
(async function(){
  const outcome=document.createElement("pre");
  outcome.id="new-chat-integration-results";
  document.body.appendChild(outcome);
  const result=[];
  const tick=()=>new Promise(resolve=>setTimeout(resolve,30));
  const wait=async(fn,label)=>{
    for(let n=0;n<80;n++){if(fn())return;await tick();}
    throw Error("Timed out: "+label);
  };
  const ok=(label,condition)=>{
    if(!condition)throw Error("FAIL "+label);
    result.push(label);console.log("PASS "+label);
  };
  const $=id=>document.getElementById(id);
  const input=$("userInput");
  const send=$("sendButton");
  const newChat=$("newChatButton");
  const current=()=>JSON.parse(localStorage.getItem("sophia_saved_memories")||"[]");
  const sendText=async(message)=>{
    input.value=message;
    input.dispatchEvent(new Event("input",{bubbles:true}));
    const n=window.__jopeyCalls.length;
    send.click();
    await wait(()=>window.__jopeyCalls.length>n&&!send.disabled,"send "+message);
  };
  const sendLocal=async(message)=>{
    input.value=message;
    input.dispatchEvent(new Event("input",{bubbles:true}));
    send.click();
    await wait(()=>!send.disabled,"local command "+message);
  };
  try{
    await wait(()=>document.querySelector('button[data-view="chat"]'),"app boot");
    document.querySelector('button[data-view="chat"]').click();
    await wait(()=>!input.disabled,"identity initialization");
    ok("complete page boot and real identity initialization", $("identityBadge").textContent==="Identity Core loaded");
    ok("real chat header contains New Chat",Boolean(newChat&&newChat.closest(".chat-head")));
    const memorySelector=$("memoryMode");
    ok("manual memory mode unchanged",Boolean(memorySelector&&memorySelector.value==="manual"));
    const originalMemories=JSON.stringify(current());
    ok("nine synthetic memories established",current().length===9);

    window.dispatchEvent(new Event("sophia-turnstile-ready"));
    if(window.__turnstileOptions)window.__turnstileOptions.callback("offline-only");
    await sendText("FIRST-CONVERSATION-SECRET");
    ok("real chat request was intercepted offline",window.__jopeyCalls.length===1);
    ok("first request contains expected message",window.__jopeyCalls[0].messages.some(m=>m.content.includes("FIRST-CONVERSATION-SECRET")));
    ok("response appeared in real chat DOM",$("conversation").textContent.includes("Offline answer"));

    input.value="UNSENT DRAFT";
    window.__confirmResult=false;
    const oldCount=$("conversation").children.length;
    newChat.click();
    ok("cancel retains conversation and draft",input.value==="UNSENT DRAFT"&&$("conversation").children.length===oldCount);
    window.__confirmResult=true;
    $("openingInput").value="UNSENT HOME";
    newChat.click();
    ok("confirmed New Chat clears visible history and drafts",
       $("conversation").children.length===0&&input.value===""&&$("openingInput").value==="");
    ok("New Chat retains nine saved memories",JSON.stringify(current())===originalMemories);
    ok("New Chat retains Manual setting",memorySelector.value==="manual");
    ok("identity remains initialized",$("identityBadge").textContent==="Identity Core loaded");

    await sendText("SECOND-CONVERSATION-ONLY");
    const second=window.__jopeyCalls.at(-1);
    ok("new request excludes prior history",
       second.messages.length===1&&!JSON.stringify(second.messages).includes("FIRST-CONVERSATION-SECRET"));
    ok("authenticated session remains usable",window.__jopeyCalls.length===2);

    await sendLocal("remember: a test-only preference that must never be saved");
    ok("pending memory suggestion appears",$("conversation").textContent.includes("Reply yes to save it"));
    newChat.click();
    await sendText("yes");
    ok("new chat discards earlier approval prompt",
       JSON.stringify(current())===originalMemories&&window.__jopeyCalls.length===3);

    const f=$("sophiaFileFallback");
    const dt=new DataTransfer();
    dt.items.add(new File(["FILE-ONLY-PRIVATE-TEST-CONTENT"],"example.txt",{type:"text/plain"}));
    f.files=dt.files;
    f.dispatchEvent(new Event("change",{bubbles:true}));
    await wait(()=>$("sophiaChatAttachments").classList.contains("visible"),"attachment prepared");
    newChat.click();
    ok("New Chat clears pending file notice",!$("sophiaChatAttachments").classList.contains("visible"));
    await sendText("POST-ATTACHMENT-NEW-CHAT");
    ok("old file is excluded from new request",
       !JSON.stringify(window.__jopeyCalls.at(-1)).includes("FILE-ONLY-PRIVATE-TEST-CONTENT"));

    window.__holdNext=true;
    input.value="HOLD-RESPONSE";
    send.click();
    await wait(()=>send.disabled&&window.__releaseReply,"busy request");
    const before=window.__confirmCount;
    newChat.click();
    ok("busy request blocks New Chat",window.__confirmCount===before&&$("conversation").textContent.includes("HOLD-RESPONSE"));
    window.__releaseReply();
    await wait(()=>!send.disabled,"held reply completion");
    newChat.click();
    ok("New Chat works after reply completes",$("conversation").children.length===0);
    ok("no real Cloudflare/AI calls escaped mocks",window.__blocked.length===0);
    ok("no uncaught frontend exceptions",(window.__pageErrors||[]).length===0);
    document.documentElement.dataset.jopeyTests="PASS";
    outcome.textContent="JOPEY_NEW_CHAT_INTEGRATION_PASS "+result.length+"/"+result.length+"\n"+result.join("\n");
  }catch(e){
    document.documentElement.dataset.jopeyTests="FAIL";
    outcome.textContent="JOPEY_NEW_CHAT_INTEGRATION_FAIL "+String(e.stack||e)
      +"\nPASS "+result.length+"\n"+result.join("\n")
      +"\nPAGE_ERRORS "+JSON.stringify(window.__pageErrors||[])
      +"\nBLOCKED "+JSON.stringify(window.__blocked);
    console.error(outcome.textContent);
  }
})();
</script>
'''
# The original app is unchanged in structure and inline runtime code.
# Disable only external third-party scripts in this offline copy.
generated=re.sub(r'<script\b[^>]*\bsrc="https?://[^"]+"[^>]*>\s*</script>', '', original, flags=re.I)
anchor='<script type="module" src="./memory-modes.js"></script>'
assert anchor in generated
generated=generated.replace(anchor,prelude+anchor,1)
assert '</body>' in generated
generated=generated.replace('</body>',test_script+'</body>',1)
(root/"new-chat-integration.html").write_text(generated,encoding="utf-8")
print("Created offline whole-page test copy:",len(generated.encode()),"bytes")
print("Original application inline code remains unchanged; external scripts stubbed.")
