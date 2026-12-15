#!/usr/bin/env python3
"""Read-only integrity audit of a previously authorised HTTPS CORI preview.

This tool does not deploy, upload or authenticate. A passing run does not
establish licensing permission, browser audio, live user data or production
readiness. Use the exact static release bundle's manifest and notices.
"""
import urllib.error
import argparse, hashlib, json, urllib.parse, urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
MODEL='models/en_GB-cori-medium.onnx'
MAX_FILE=25*1024*1024
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        raise RuntimeError('REDIRECT_FORBIDDEN')

def fetch(opener,origin,name,limit=MAX_FILE):
    url=urllib.parse.urljoin(origin,name)
    if urllib.parse.urlsplit(url).netloc!=urllib.parse.urlsplit(origin).netloc:
        raise RuntimeError('CROSS_ORIGIN')
    request=urllib.request.Request(url,headers={'Accept-Encoding':'identity','User-Agent':'JOPEY-CORI-Preview-Integrity/1'})
    with opener.open(request,timeout=30) as response:
        if response.status!=200 or response.geturl()!=url:
            raise RuntimeError('UNEXPECTED_RESPONSE: '+name)
        if response.headers.get('Content-Encoding','identity')!='identity':
            raise RuntimeError('CONTENT_ENCODING: '+name)
        data=response.read(limit+1)
        if len(data)>limit:
            raise RuntimeError('OVERSIZED_ASSET: '+name)
        if name.endswith('.wasm') and response.headers.get_content_type()!='application/wasm':
            raise RuntimeError('WASM_MIME: '+name)
        if name.endswith(('.mjs','.js')) and response.headers.get_content_type() not in ('text/javascript','application/javascript'):
            raise RuntimeError('MODULE_MIME: '+name)
        return data

def assert_denied(opener, origin, paths):
    # No cookies, authentication, redirects or response-body reads.
    for name in sorted(set(paths) | {''}):
        for headers in ({}, {'Range': 'bytes=0-0'}):
            request=urllib.request.Request(origin+name, headers=headers)
            try:
                with opener.open(request, timeout=30):
                    raise RuntimeError('ANONYMOUS_ACCESS: /'+name)
            except urllib.error.HTTPError as error:
                with error:
                    if error.code not in (401,403):
                        raise RuntimeError(f'UNPROVEN_DENIAL {error.code}: /{name}') from None

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--origin',required=True,help='An already authorised isolated HTTPS preview origin')
    parser.add_argument('--site',type=Path,required=True,help='Extracted, checksum-verified candidate site directory')
    parser.add_argument("--check-denial",action="store_true",help="Require anonymous 401/403 on root and every file, including range reads")
    args=parser.parse_args()
    u=urllib.parse.urlsplit(args.origin)
    if u.scheme!='https' or not u.hostname or u.username or u.password or u.path not in ('','/') or u.query or u.fragment:
        raise SystemExit('Refusing non-HTTPS or non-root, credential-bearing origin')
    origin=f'https://{u.netloc}/'
    local=args.site.resolve(strict=True)
    root=local/'cori-v1'
    manifest=json.loads((root/'assets.json').read_text())
    chunks=json.loads((root/'model-parts.json').read_text())
    if len(manifest)!=8 or len(chunks)!=3:raise RuntimeError('UNEXPECTED_RELEASE_MANIFEST')
    opener=urllib.request.build_opener(NoRedirect(),urllib.request.ProxyHandler({}))
    paths={file.relative_to(local).as_posix() for file in local.rglob('*') if file.is_file()}
    if len(paths)!=50:raise RuntimeError('UNEXPECTED_SITE_INVENTORY')
    if args.check_denial:
        assert_denied(opener, origin, paths)
        print('PASS: anonymous GET and Range denied on root and all 50 paths')
        return
    checked=set()
    def verify(name,expected):
        name='cori-v1/'+name
        if name not in paths:raise RuntimeError('UNKNOWN_ASSET')
        checked.add(name)
        data=fetch(opener,origin,name)
        if len(data)!=expected['bytes'] or hashlib.sha256(data).hexdigest()!=expected['sha256']:
            raise RuntimeError('HASH_MISMATCH: '+name)
        return data
    for name,pin in manifest.items():
        if name!=MODEL:verify(name,pin)
    md=hashlib.sha256()
    size=0
    for chunk in chunks:
        data=verify(chunk['name'],chunk)
        md.update(data);size+=len(data)
    if size!=manifest[MODEL]['bytes'] or md.hexdigest()!=manifest[MODEL]['sha256']:
        raise RuntimeError('ORIGINAL_MODEL_MISMATCH')
    if len(checked)!=10:raise RuntimeError('PHYSICAL_ASSET_COUNT')
    for name in sorted(paths-checked):
        if fetch(opener,origin,name)!=(local/name).read_bytes():
            raise RuntimeError('RELEASE_FILE_MISMATCH: '+name)
    if fetch(opener,origin,'')!=(local/'index.html').read_bytes():
        raise RuntimeError('ROOT_HOMEPAGE_DIFFERENCE')
    print('PASS: exact HTTPS root, 50 files, 10 physical assets and 8 logical hashes')
    print('LIMIT: HTTP integrity only; browser playback, visitor functionality, permissions and legal clearance require separate evidence')

if __name__=='__main__':main()
