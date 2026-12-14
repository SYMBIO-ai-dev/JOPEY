#!/usr/bin/env python3
"""Verify staged Piper assets before launching JOPEY's localhost test.

No network and no changes to files. Fails closed if a referenced file is
missing, altered, symlinked outside the staging directory, or too small.
"""
from pathlib import Path
import hashlib, json, sys

ROOT=Path(__file__).resolve().parent.parent
ASSETS=ROOT/"piper-local"
MANIFEST=ASSETS/"ASSET_HASHES.json"
REQUIRED={
    "vendor/ort/ort.wasm.min.js",
    "vendor/ort/ort-wasm-simd.wasm",
    "vendor/ort/ort-wasm.wasm",
    "vendor/phonemize/piper_phonemize.js",
    "vendor/phonemize/piper_phonemize.wasm",
    "vendor/phonemize/piper_phonemize.data",
    "models/en_GB-cori-medium.onnx",
    "models/en_GB-cori-medium.onnx.json",
}
def main():
    if not MANIFEST.is_file():
        raise RuntimeError("No local runtime manifest. Run the pinned staging script first.")
    data=json.loads(MANIFEST.read_text(encoding="utf-8"))
    if data.get("schema")!="JOPEY-Piper-Pilot-Assets-v1" or data.get("voice")!="en_GB-cori-medium":
        raise RuntimeError("Wrong or unsupported manifest.")
    locked=json.loads((ROOT/"tools"/"cori-lock.json").read_text(encoding="utf-8"))
    if data!=locked:
        raise RuntimeError("Runtime differs from the reviewed Cori v1.0.0 pilot lock.")
    if ASSETS.is_symlink() or any(f.is_symlink() for f in ASSETS.rglob("*")):
        raise RuntimeError("Linked pilot asset refused.")
    if {f.relative_to(ASSETS).as_posix() for f in ASSETS.rglob("*") if f.is_file()}!=REQUIRED|{MANIFEST.name}:
        raise RuntimeError("Unexpected pilot file inventory.")
    assets=data.get("assets")
    if not isinstance(assets,dict) or set(assets)!=REQUIRED:
        raise RuntimeError("Missing or unexpected staged runtime files.")
    for name,details in sorted(assets.items()):
        path=ASSETS.joinpath(*name.split("/"))
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(ASSETS.resolve()):
            raise RuntimeError("Unsafe/missing asset: "+name)
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if digest!=details.get("sha256") or path.stat().st_size!=details.get("bytes") or path.stat().st_size<44:
            raise RuntimeError("Asset integrity failed: "+name)
    print("PASS: all",len(REQUIRED),"local Piper files match the recorded SHA-256 hashes.")
    print("LOCAL PILOT ONLY: this does not certify vendor licensing or safe public deployment.")
if __name__=="__main__":
    try:main()
    except Exception as e:
        print("FAIL:",e,file=sys.stderr)
        sys.exit(1)
