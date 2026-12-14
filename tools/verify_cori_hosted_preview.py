#!/usr/bin/env python3
"""Read-only integrity audit of a previously authorised HTTPS CORI preview.

This tool does not deploy, upload or authenticate. A passing run does not
establish licensing permission, browser audio, live user data or production
readiness. Use the exact static release bundle's manifest and notices.
"""
import argparse, hashlib, json, urllib.parse, urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
MODEL='models/en_GB-cori-medium.onnx'
MAX_FILE=25*1024*1024
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        raise RuntimeError('REDIRECT_FORBIDDEN')

def fetch(opener,origin,name,limit=MAX_FILE):
    url=urllib.parse.urljoin(origin,'cori-v1/'+name)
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
        if name.endswith('.mjs') and response.headers.get_content_type() not in ('text/javascript','application/javascript'):
            raise RuntimeError('MODULE_MIME: '+name)
        return data

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--origin',required=True,help='An already authorised isolated HTTPS preview origin')
    parser.add_argument('--site',type=Path,required=True,help='Extracted, checksum-verified candidate site directory')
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
    def verify(name,expected):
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
    required=['credits.html','source/BUILD.md','source/build.sh','source/rhasspy.tgz',
      'source/wide-video.tgz','source/sources.sha256','source/outputs.sha256',
      'notices/COPYING','notices/CORI-MODEL-CARD.md','notices/CC-BY-4.0.txt',
      'cori-isolated.mjs','piper-voice-560.mjs','piper-fallback-560.mjs']
    for name in required:
        data=fetch(opener,origin,name)
        if data!=(root/name).read_bytes():
            raise RuntimeError('RELEASE_FILE_MISMATCH: '+name)
    url=urllib.parse.urljoin(origin,'index.html')
    request=urllib.request.Request(url,headers={'Accept-Encoding':'identity'})
    with opener.open(request,timeout=30) as response:
        if response.status!=200 or response.geturl()!=url:raise RuntimeError('HOMEPAGE_ERROR')
        page=response.read(2*1024*1024+1)
    if page!= (local/'index.html').read_bytes():raise RuntimeError('HOMEPAGE_DIFFERENCE')
    print('PASS: 10 physical voice assets, 8 logical hashes, 3 original-model parts, 13 source/runtime/notice files and exact HTTPS homepage')
    print('LIMIT: HTTP integrity only; browser playback, visitor functionality, permissions and legal clearance require separate evidence')

if __name__=='__main__':main()
