#!/usr/bin/env python3
"""Isolated Chromium check of CORI's same-origin PUBLIC asset request path.

NO actual voice files, credentials, public hosting or paid services required.
Replaces model hashes, model size and chunk size only IN MEMORY in the served
module. Does NOT test actual WASM inference, real public hosting or licensing.
Run from repo root: python test/cori_public_assets_browser.py
Requires Playwright Chromium already installed in the testing environment.
"""
import hashlib
import json
import re
import os
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SOURCE = (ROOT / "cori-isolated.mjs").read_text(encoding="utf-8")
PIN_SOURCE = json.loads((ROOT / "tools/cori-lock.json").read_text(encoding="utf-8"))["assets"]
MODEL = "models/en_GB-cori-medium.onnx"
PREFIX = "https://jopey.uk/"
MODEL_DATA = b"CORI-test-fixture-123456789"  # 27 bytes, three 9-byte pieces
assert len(MODEL_DATA) == 27
CHUNK = 9

# The real production implementation has 3 chunks of 24 MiB each, except
# the last. Use proportionally smaller synthetic chunks for this route test.
assert "24*1024*1024" in SOURCE and "48*1024*1024" in SOURCE
fake_assets = {}
for name in PIN_SOURCE:
    if name == MODEL:
        fake_assets[name] = MODEL_DATA
    else:
        fake_assets[name] = ("fake-CORI:" + name).encode()
fake_pins = {
    name: {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    for name, data in fake_assets.items()
}
module = re.sub(
    r"const pins = \{[\s\S]*?\n\};",
    "const pins = " + json.dumps(fake_pins, indent=2) + ";",
    SOURCE,
    count=1,
)
assert module != SOURCE
module = module.replace("24*1024*1024", str(CHUNK)).replace(
    "48*1024*1024", str(CHUNK * 2)
)
assert "pin.bytes-18" in module
public_assets = {}
for name, data in fake_assets.items():
    if name == MODEL:
        for i in range(3):
            public_assets[f"cori-public/{MODEL}.part{i:02d}"] = data[i*CHUNK:(i+1)*CHUNK]
    else:
        public_assets["cori-public/" + name] = data
assert len(public_assets) == 10  # 7 ordinary assets + 3 model chunks

def trial(browser, tamper=False, missing=False):
    page = browser.new_page(service_workers="block")
    requests = []
    errors = []

    def route(route):
        url = route.request.url
        path = urlsplit(url).path.lstrip("/")
        requests.append(url)
        if not url.startswith(PREFIX):
            errors.append("EXTERNAL:" + url)
            route.abort()
            return
        if path == "index.html" or path == "":
            route.fulfill(status=200, content_type="text/html", body="<html><body>CORI public asset route test</body></html>")
        elif path == "cori-isolated.mjs":
            route.fulfill(status=200, content_type="text/javascript", body=module)
        elif path in public_assets:
            if missing and path.endswith(".part02"):
                route.fulfill(status=404, body="Missing")
                return
            data = public_assets[path]
            if tamper and path.endswith(".part02"):
                data = bytes([data[0] ^ 1]) + data[1:]
            route.fulfill(status=200, body=data, headers={"Content-Type":"application/octet-stream"})
        else:
            errors.append("UNEXPECTED:" + path)
            route.abort()

    page.route("**/*", route)
    page.goto(PREFIX, wait_until="domcontentloaded")
    page.evaluate("""() => {
        window.coriFramesSeen=0;
        new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(n=>{
          if(n.tagName==='IFRAME')window.coriFramesSeen++;
        }))).observe(document.body,{childList:true});
    }""")
    result = page.evaluate("""async () => {
        const mod=await import('/cori-isolated.mjs');
        try { await mod.predict({text:'Synthetic CORI public test.',voiceId:'en_GB-cori-medium'});
              return {success:true,frames:window.coriFramesSeen};
        } catch (e) { return {success:false,frames:window.coriFramesSeen,
                    error:String(e).slice(0,90)}; }
    }""")
    assert not result["success"], "Fake vendor binaries must not synthesise!"
    assert not errors, errors
    assert not any("piper-local/" in u for u in requests)
    assert not any("http:" in u for u in requests)
    assert len([u for u in requests if "/cori-public/" in u]) == 10, requests
    if tamper or missing:
        assert result["frames"] == 0, result  # Reject BEFORE running vendor code
    else:
        assert result["frames"] >= 1, result  # Verified all assets; vendor fixture fails later
    assert not page.locator("iframe[sandbox]").count(), "Sandbox was not released"
    page.close()
    return result

with sync_playwright() as p:
    executable = os.getenv("CHROME") or None
    browser = p.chromium.launch(executable_path=executable, headless=True, args=["--no-sandbox"])
    print("valid route (synthetic vendor rejected after integrity):", trial(browser))
    print("tampered part rejected before vendor execution:", trial(browser,tamper=True))
    print("missing part rejected before vendor execution:", trial(browser,missing=True))
    browser.close()

print("PASS: synthetic public asset browser route, same-origin, 3 chunks, integrity rejection, cleanup")
print("LIMIT: not an actual-model browser test, real public hosting test, or licensing clearance")
