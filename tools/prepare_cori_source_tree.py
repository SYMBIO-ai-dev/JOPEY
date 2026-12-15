#!/usr/bin/env python3
"""Check out exact candidate native sources for a NEW compliant CORI build.

Never deploys, edits JOPEY, installs packages or creates credentials.
Outputs SOURCE INPUTS ONLY, not a verified binary and not yet a complete
GPL corresponding-source distribution.
"""
import argparse
import json
from pathlib import Path
import shutil
import subprocess

ROOT=Path(__file__).resolve().parents[1]
LOCK=ROOT/"tools"/"cori-source-lock.json"
REPOS=[
 ("diffusionstudio-piper-wasm","https://github.com/diffusionstudio/piper-wasm.git","69522c832bd52d7c16389e9a8aee568065027689"),
 ("wide-video-piper-phonemize","https://github.com/wide-video/piper-phonemize.git","cfff8e52ebaea37c7e953ae2d06b174acb827ac4"),
 ("rhasspy-espeak-ng","https://github.com/rhasspy/espeak-ng.git","0f65aa301e0d6bae5e172cc74197d32a6182200f"),
]
def run(*args,cwd=None):
    return subprocess.check_output(args,cwd=cwd,stderr=subprocess.STDOUT,text=True,timeout=180).strip()
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",required=True,type=Path,help="NEW destination for candidate source checkout")
    args=parser.parse_args()
    output=args.output.absolute()
    if output.exists() or output.is_symlink():
        raise SystemExit("Refusing to overwrite existing source directory")
    check=json.loads(LOCK.read_text())
    if check["status"]!="CANDIDATE_SOURCE_PINSET_NOT_VERIFIED_CORRESPONDING_SOURCE":
        raise SystemExit("Unexpected lock status")
    if shutil.which("git") is None:
        raise SystemExit("Git is required")
    output.mkdir(parents=True)
    try:
        for directory,url,commit in REPOS:
            dest=output/directory
            print("Checking pinned candidate:",directory,flush=True)
            run("git","clone","--no-checkout","--",url,str(dest))
            run("git","checkout","--detach",commit,cwd=dest)
            exact=run("git","rev-parse","HEAD",cwd=dest)
            if exact!=commit:raise RuntimeError("Checkout SHA mismatch")
            if run("git","status","--porcelain",cwd=dest):
                raise RuntimeError("Checkout contains modifications")
        (output/"SOURCE_INPUTS_ARE_NOT_CORRESPONDING_SOURCE.txt").write_text(
            "Candidate source commits verified. No WASM binary has been built, "
            "linked, reproduced or licensing-cleared. Build environment, eSpeak "
            "data sources, applied patches, complete notices and actual JS/WASM/"
            "data output must be documented and verified separately.\n"
        )
    except Exception:
        shutil.rmtree(output,ignore_errors=True)
        raise
    print("PASS: checked out 3 exact candidate source revisions.")
    print("RELEASE BLOCKED: this is NOT a verified corresponding-source bundle.")
if __name__=="__main__":main()
