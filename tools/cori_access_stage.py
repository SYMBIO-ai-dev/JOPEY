"""Prepare inert Access probes or adapt the pinned loader privately. No upload."""
import argparse
from hashlib import sha256
from pathlib import Path
import re

SUMS = '8635302c39e433a0aff0901bc2501d3c652d3920e60b3e8dd4a5e1556da1009b'
LOADER = 'cori-v1/cori-isolated.mjs'


def inventory(candidate):
    raw = (candidate / 'SHA256SUMS').read_bytes()
    if sha256(raw).hexdigest() != SUMS:
        raise ValueError('Wrong candidate manifest')
    files = {}
    for line in raw.decode().splitlines():
        digest, name = line.split('  ', 1)
        if name.startswith('./site/'):
            files[name[7:]] = digest
    if len(files) != 50:
        raise ValueError('Wrong inventory')
    return files


def adapt(candidate, origin):
    # Only a dedicated staging Worker can opt into browser-managed cookies.
    if not re.fullmatch(r'https://jopey-cori-stage\.[a-z0-9-]+\.workers\.dev', origin):
        raise ValueError('Dedicated HTTPS staging origin required')
    raw = (candidate / 'site' / LOADER).read_bytes()
    if sha256(raw).hexdigest() != inventory(candidate)[LOADER]:
        raise ValueError('Unrecognised loader')
    source = raw.decode()
    old = "credentials:'omit',mode:'same-origin',redirect:'error'"
    if source.count(old) != 1:
        raise ValueError('Unexpected fetch options')
    guard = f"if(location.origin!=='{origin}' || new URL(import.meta.url).origin!==location.origin) throw Error('STAGING_ORIGIN');\n"
    return guard + source.replace(old, "credentials:'same-origin',cache:'no-store',mode:'same-origin',redirect:'error'")


def probes(candidate, output):
    # Never copy candidate content into the directory intended for first upload.
    files = inventory(candidate)
    output.mkdir(mode=0o700)
    for name in files:
        dest = output / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text('CORI-INERT-' + sha256(name.encode()).hexdigest() + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('output', type=Path, help='New probe directory or new private .mjs file')
    parser.add_argument('--loader-origin', help='Only produce the private staging module')
    args = parser.parse_args()
    if args.loader_origin:
        module = adapt(args.candidate, args.loader_origin)
        with args.output.open('x') as target:
            target.write(module)
    else:
        probes(args.candidate, args.output)
