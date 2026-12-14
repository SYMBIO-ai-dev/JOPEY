#!/usr/bin/env python3
"""Start JOPEY's local-only, synthetic Chrome Piper test with one command.

Command: py tools/run_piper_pilot.py
Never opens production, changes Cloudflare or touches Owner credentials/memories.
"""
import functools
import http.server
import pathlib
import socketserver
import sys
import webbrowser

ROOT=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"tools"))
import prepare_piper_local
import verify_piper_local
import build_piper_synthetic_home

class LocalServer(http.server.ThreadingHTTPServer):
    daemon_threads=True
    allow_reuse_address=True

class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Referrer-Policy","no-referrer")
        super().end_headers()
    def log_message(self,format,*args):
        # No query string / spoken content written to logs.
        if args and str(args[0]).startswith('"GET '):
            print("LOCAL PILOT HTTP REQUEST", file=sys.stderr)
        else:
            print("LOCAL PILOT HTTP EVENT", file=sys.stderr)

def main():
    print("JOPEY Piper local-only voice test — no production changes.")
    assets=ROOT/"piper-local"
    if not assets.exists():
        print("Preparing pinned runtime and copying existing local Cori voice...")
        prepare_piper_local.main()
    verify_piper_local.main()
    destination=ROOT/"pilot-local"
    if destination.exists():
        print("Previous pilot-local folder exists. Refusing overwrite to preserve evidence.")
        print("Review/rename it manually if a fresh test is needed.")
        return 2
    build_piper_synthetic_home.build()
    handler=functools.partial(Handler,directory=str(destination))
    with LocalServer(("127.0.0.1",0),handler) as server:
        port=server.server_address[1]
        url=f"http://127.0.0.1:{port}/?piperPilot=1"
        print("Chrome test URL:",url)
        print("Use the three synthetic voice buttons on the original JOPEY page.")
        print("Do not sign in or send personal messages. Press Ctrl+C to stop.")
        # The owner explicitly selected Google Chrome, never Edge.
        import os, subprocess
        candidates=[
            pathlib.Path(os.environ.get("PROGRAMFILES",r"C:\\Program Files"))/"Google"/"Chrome"/"Application"/"chrome.exe",
            pathlib.Path(os.environ.get("PROGRAMFILES(X86)",r"C:\\Program Files (x86)"))/"Google"/"Chrome"/"Application"/"chrome.exe",
            pathlib.Path(os.environ.get("LOCALAPPDATA", ""))/"Google"/"Chrome"/"Application"/"chrome.exe",
        ]
        chrome=next((p for p in candidates if p.is_file()),None)
        if chrome:
            subprocess.Popen([str(chrome),url])
        else:
            print("Chrome installation path not detected. Open this URL manually in Google Chrome:",url)
        
        try:server.serve_forever()
        except KeyboardInterrupt:print("Local pilot stopped.")
    return 0
if __name__=="__main__":
    sys.exit(main())
