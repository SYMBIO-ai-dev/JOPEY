"""Offline checks against the private split ZIP extraction, without external traffic."""
import sys
import subprocess
import tempfile
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from cori_access_stage import adapt, inventory, probes, LOADER
from verify_cori_hosted_preview import assert_denied, NoRedirect

candidate = Path(sys.argv[1]).resolve()
origin = 'https://jopey-cori-stage.example.workers.dev'
for bad in ['https://jopey.uk', 'http://jopey-cori-stage.example.workers.dev',
            origin + '.invalid', origin + '/other', origin + '@invalid']:
    try:
        adapt(candidate, bad)
    except ValueError:
        continue
    raise AssertionError('Invalid origin accepted')

with tempfile.TemporaryDirectory() as temp:
    root = Path(temp) / 'probes'
    probes(candidate, root)
    files = inventory(candidate)
    observed = set()

    class Gate(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            observed.add((self.path, self.headers.get('Range')))
            self.send_error(403)

    with ThreadingHTTPServer(('127.0.0.1', 0), Gate) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            opener = urllib.request.build_opener(NoRedirect(), urllib.request.ProxyHandler({}))
            assert_denied(opener, f'http://127.0.0.1:{server.server_port}/', files)
            assert len(observed) == 102
        finally:
            server.shutdown()
            thread.join()
    assert all((root / name).read_bytes().startswith(b'CORI-INERT-') for name in files)
    print('PASS 102 loopback denial checks, inert inventory and origin validation', flush=True)
    # Reuse the pinned Node harness, changing only its simulated origin and expectations.
    from hashlib import sha256
    raw = (candidate / 'verify_static_node.mjs').read_bytes()
    if sha256(raw).hexdigest() != '1901ddf6bfdf34a6bb03383e1fa3082c66f696cff282cb2c4167053b0ec45956':
        raise ValueError('Unexpected harness')
    harness = raw.decode().replace('https://jopey.uk', origin)
    harness = harness.replace("opts?.credentials!=='omit'", "opts?.credentials!=='same-origin'||opts.cache!=='no-store'")
    harness = harness.replace("['valid','tamper','missing']", "['valid','tamper','missing','expired']")
    harness = harness.replace("if(scenario==='missing'", "if(scenario==='expired'&&u.pathname.endsWith('onnx.part02'))return new Response(null,{status:403});\n    if(scenario==='missing'")
    harness = harness.replace('all 10 public', 'all 10 staging')
    private = Path(temp) / 'site' / 'cori-v1'
    private.mkdir(parents=True)
    for name in files:
        if name.startswith('cori-v1/') and name != LOADER:
            dest = Path(temp) / 'site' / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.symlink_to(candidate / 'site' / name)
    (Path(temp) / 'site' / LOADER).write_text(adapt(candidate, origin))
    runner = Path(temp) / 'test.mjs'
    runner.write_text(harness)
    subprocess.run(['node', str(runner)], check=True)
