#!/usr/bin/env python3
"""JOPEY: prepare a PRIVATE same-origin Piper browser pilot on Windows.
No production deployment, credentials, browser upload or paid services.
Requires installed Cori voice at ~/JOPEY-Piper/voices.
Fetches exact npm versions, verifies npm's SHA-512 registry SRI and
records SHA-256 for every staged file. Independent release audit required.
"""
import base64, hashlib, io, json, pathlib, shutil, tarfile, urllib.request
from urllib.parse import quote, urlparse

HERE = pathlib.Path(__file__).resolve().parent.parent
TARGET = HERE / "piper-local"
VOICE = "en_GB-cori-medium"
MODEL_SOURCE = pathlib.Path.home() / "JOPEY-Piper" / "voices"
PKGS = {
    "onnxruntime-web": ("1.17.3", {
        "dist/ort.wasm.min.js": "vendor/ort/ort.wasm.min.js",
        "dist/ort-wasm-simd.wasm": "vendor/ort/ort-wasm-simd.wasm",
        "dist/ort-wasm.wasm": "vendor/ort/ort-wasm.wasm",
    }),
    "@diffusionstudio/piper-wasm": ("1.0.0", {
        "build/piper_phonemize.js": "vendor/phonemize/piper_phonemize.js",
        "build/piper_phonemize.wasm": "vendor/phonemize/piper_phonemize.wasm",
        "build/piper_phonemize.data": "vendor/phonemize/piper_phonemize.data",
    })
}
class RegistryOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if urlparse(newurl).netloc!="registry.npmjs.org" or urlparse(newurl).scheme!="https":
            raise RuntimeError("Off-registry redirect refused")
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def fetch(url):
    # Accept npm registry redirects only when they remain HTTPS on the registry.
    # Failing closed avoids silently retrieving an executable package elsewhere.
    with urllib.request.build_opener(RegistryOnly).open(urllib.request.Request(url, headers={"User-Agent":"JOPEY-Piper-Offline-Pilot/1"}), timeout=45) as r:
        final=urlparse(r.geturl())
        if final.scheme != "https" or final.hostname != "registry.npmjs.org":
            raise RuntimeError("Unexpected npm response origin: " + final.hostname.__str__())
        return r.read()
def sha(data):
    return hashlib.sha256(data).hexdigest()
def save(rel, data, hashes):
    path = TARGET / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    hashes[rel] = {"sha256":sha(data),"bytes":len(data)}
def main():
    if TARGET.exists(): raise SystemExit("Refusing to overwrite existing piper-local directory. Preserve prior evidence.")
    models = [MODEL_SOURCE / (VOICE+".onnx"), MODEL_SOURCE / (VOICE+".onnx.json")]
    missing=[str(p) for p in models if not p.is_file()]
    if missing: raise SystemExit("Missing local voice model: "+", ".join(missing))
    cfg=json.loads(models[1].read_text(encoding="utf-8"))
    if not (isinstance(cfg.get("phoneme_id_map"),dict) and cfg.get("espeak",{}).get("voice") and cfg.get("audio",{}).get("sample_rate")):
        raise SystemExit("Voice configuration is not valid. No download started.")
    lock=json.loads((HERE/"tools"/"cori-lock.json").read_text(encoding="utf-8"))
    for path in models:
        if sha(path.read_bytes())!=lock["assets"]["models/"+path.name]["sha256"]:
            raise RuntimeError("Existing Cori files differ from the tested ProBook pair. Keep originals unchanged.")
    hashes={}
    provenance=[]
    try:
        for name,(version,mapping) in PKGS.items():
            metadata=json.loads(fetch("https://registry.npmjs.org/"+quote(name,safe="@")+"/"+version))
            dist=metadata["dist"];integrity=dist["integrity"]
            algorithm, b64=integrity.split("-",1)
            if algorithm!="sha512": raise RuntimeError("Unsupported package SRI: "+name)
            url=dist["tarball"]
            parsed=urlparse(url)
            if parsed.scheme!="https" or parsed.hostname!="registry.npmjs.org":
                raise RuntimeError("Unexpected package host for "+name)
            pin=next(p for p in lock["packages"] if p["name"]==name)
            if (version,url,integrity)!=(pin["version"],pin["tarball"],pin["sri"]):
                raise RuntimeError("npm release lock mismatch")
            archive=fetch(url)
            if sha(archive)!=pin["sha256"]:raise RuntimeError("Archive lock mismatch")
            actual=base64.b64encode(hashlib.sha512(archive).digest()).decode()
            if actual!=b64: raise RuntimeError("npm SRI mismatch: "+name)
            with tarfile.open(fileobj=io.BytesIO(archive),mode="r:gz") as tar:
                members={member.name:member for member in tar.getmembers() if member.isfile()}
                for rel,destination in mapping.items():
                    member=members.get("package/"+rel)
                    if member is None: raise RuntimeError("Missing npm package file "+name+"/"+rel)
                    blob=tar.extractfile(member).read()
                    save(destination,blob,hashes)
            provenance.append({"name":name,"version":version,"tarball":url,"sri":integrity,"sha256":sha(archive)})
            print("Verified exact npm package:",name,version)
        for path in models:
            save("models/"+path.name,path.read_bytes(),hashes)
            print("Copied local voice:",path.name)
        doc={"schema":"JOPEY-Piper-Pilot-Assets-v1",
             "status":"LOCAL_PILOT_ONLY_NO_PRODUCTION_ATTESTATION",
             "voice":VOICE,"packages":provenance,"assets":hashes}
        if doc!=lock:raise RuntimeError("Staged runtime lock mismatch")
        (TARGET/"ASSET_HASHES.json").write_text(json.dumps(doc,indent=2)+"\n",encoding="utf-8")
        print("PASS: staged",len(hashes),"same-origin assets with recorded SHA-256.")
        print("Browser test directory:",HERE)
        print("NO hosting/public deployment was performed.")
    except Exception:
        if TARGET.exists(): shutil.rmtree(TARGET)
        raise
if __name__=="__main__": main()
