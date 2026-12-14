#!/usr/bin/env python3
"""Prepare pinned CORI public static assets OFFLINE. Never deploy automatically.

Input: an existing private piper-local directory with the eight locked assets.
Output: new, unpublished asset directory. Do not distribute until licences and
corresponding native/phonemizer source have been independently cleared.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "tools" / "cori-lock.json"
MAX_FILE = 25 * 1024 * 1024
CHUNK = 24 * 1024 * 1024
MODEL = "models/en_GB-cori-medium.onnx"


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(block)
    return sha.hexdigest()


def main():
    ap = argparse.ArgumentParser(description="OFFLINE preparation only; does not publish")
    ap.add_argument("--source", required=True, type=Path, help="existing piper-local directory")
    ap.add_argument("--output", required=True, type=Path, help="new, empty/nonexistent directory")
    args = ap.parse_args()
    source = args.source.resolve(strict=True)
    output = args.output.absolute()
    if output.exists() or output.is_symlink():
        raise RuntimeError("Output already exists; refusing overwrite")
    if source == output or source in output.parents or output in source.parents:
        raise RuntimeError("Input/output directories must be separate")
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    if lock.get("voice") != "en_GB-cori-medium":
        raise RuntimeError("Unexpected voice lock")
    assets = lock["assets"]
    expected = set(assets) | {"ASSET_HASHES.json"}
    actual = {p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file()}
    if actual != expected or any(p.is_symlink() for p in source.rglob("*")):
        raise RuntimeError("Source inventory differs from locked pilot")
    manifest = json.loads((source / "ASSET_HASHES.json").read_text(encoding="utf-8"))
    if manifest != lock:
        raise RuntimeError("Source manifest differs from release lock")
    for name, meta in assets.items():
        file = source.joinpath(*name.split("/"))
        if not file.is_file() or file.stat().st_size != meta["bytes"] or digest(file) != meta["sha256"]:
            raise RuntimeError("Source integrity failure: " + name)
    try:
        output.mkdir(parents=True)
        output_files = {}
        for name in assets:
            input_file = source.joinpath(*name.split("/"))
            if name == MODEL:
                with input_file.open("rb") as stream:
                    index = 0
                    while True:
                        data = stream.read(CHUNK)
                        if not data:
                            break
                        out_name = f"{MODEL}.part{index:02d}"
                        dest = output / out_name
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        dest.write_bytes(data)
                        output_files[out_name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
                        index += 1
                if index != 3:
                    raise RuntimeError("Unexpected model chunk count")
            else:
                dest = output / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(input_file, dest)
                output_files[name] = {"bytes": dest.stat().st_size, "sha256": digest(dest)}
        if any(meta["bytes"] > MAX_FILE for meta in output_files.values()):
            raise RuntimeError("Asset exceeds Cloudflare 25 MiB limit")
        result = {
            "status": "UNPUBLISHED_LICENSING_GATE_REQUIRED",
            "lock_voice": lock["voice"],
            "source_model_sha256": assets[MODEL]["sha256"],
            "source_model_bytes": assets[MODEL]["bytes"],
            "part_size": CHUNK,
            "assets": output_files,
        }
        (output / "PUBLIC_ASSET_MANIFEST.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    except Exception:
        shutil.rmtree(output, ignore_errors=True)
        raise
    print("PASS: eight locked source assets verified; 3 model chunks prepared; output remains private.")
    print("BLOCKED: no public redistribution until licence/source review and deployment approval.")
    print("Output:", output)


if __name__ == "__main__":
    main()
