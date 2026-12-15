"""Validate synthetic inputs and exercise the local gateway via Playwright."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tomllib
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent
cfg = tomllib.loads((root / 'wrangler.toml').read_text())
assert cfg['workers_dev'] is False and cfg['preview_urls'] is False and cfg['routes'] == []
assert cfg['assets'] == dict(directory='./probes', binding='ASSETS', run_worker_first=True,
                             html_handling='none', not_found_handling='none')
paths = json.loads((root / 'paths.mjs').read_text().removeprefix('export default ').strip().removesuffix(';'))
probes = root / 'probes'
assert not probes.is_symlink()
entries = list(probes.rglob('*'))
assert not any(p.is_symlink() for p in entries)
assert len(paths) == 50 and set(paths) == {'/'+p.relative_to(probes).as_posix() for p in entries if p.is_file()}
for path in paths:
    marker = 'CORI-INERT-' + hashlib.sha256(path[1:].encode()).hexdigest() + '\n'
    assert (probes / path[1:]).read_bytes() == marker.encode()

server = subprocess.Popen(['node', str(root/'test.mjs'),sys.argv[1],'--loopback'],
                          stdout=subprocess.PIPE, text=True)
try:
    print(server.stdout.readline().strip())
    url = 'http://127.0.0.1:' + str(int(server.stdout.readline()))
    with sync_playwright() as pw:
        client = pw.request.new_context(base_url=url)
        # HTTP loopback does not emulate TLS. Use a synthetic cookie only.
        assert client.get('/').status == 403
        login = client.get('/fixture-login')
        assert login.status == 204
        public = pw.request.new_context(base_url=url)
        for path in ['/', *paths]:
            name = (path[1:] or 'index.html').encode()
            expected = b'CORI-INERT-' + hashlib.sha256(name).hexdigest().encode() + b'\n'
            for headers in [{}, {'Range':'bytes=0-0'}]:
                anon = public.get(path,headers=headers,max_redirects=0)
                assert anon.status == 403 and not anon.body()
                response = client.get(path,headers=headers,max_redirects=0)
                assert response.status == (206 if headers else 200)
                assert response.body() == (expected[:1] if headers else expected)
        print('PASS 102 anonymous and 102 authenticated Playwright HTTP fixture requests')
        if '--browser' in sys.argv:
            browser = pw.chromium.launch()
            page = browser.new_page()
            page.goto(url+'/fixture-start')
            assert page.evaluate("document.cookie") == ''
            assert page.evaluate("fetch('/fixture-login').then(r=>r.status)") == 204
            assert page.evaluate("document.cookie") == ''
            page.goto(url+'/')
            assert page.locator('body').inner_text().startswith('CORI-INERT-')
            assert page.evaluate("""async paths => {
                for (const path of paths) {
                    const load = credentials => fetch(path,{credentials,mode:'same-origin',
                        redirect:'error',cache:'no-store'});
                    if ((await load('omit')).status!==403) return false;
                    const r = await load('same-origin');
                    if (r.status!==200 || !(await r.text()).startsWith('CORI-INERT-')) return false;
                }
                return true;
            }""",paths)
            browser.close()
            print('PASS Chromium HTTP fixture')
finally:
    server.terminate()
    server.wait()
