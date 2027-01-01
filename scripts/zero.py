"""Check a reviewed ZERO pin and all staged assets without executing upstream scripts."""

import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path

PIN = Path("zero-revision.txt")
REQUIRED = {"index.html", "library.mjs", "model.litq8", "literary.wasm", "classic.html"}


def revision(path=PIN):
    value = path.read_text(encoding="ascii").strip()
    if not re.fullmatch("[0-9a-f]{40}", value):
        raise ValueError("expected a full ZERO commit SHA")
    return value


def verify(root):
    manifest_path = root / "release.json"
    if manifest_path.is_symlink():
        raise ValueError("symlinked release manifest")
    manifest = json.loads(manifest_path.read_bytes())
    if manifest.get("version") != 1:
        raise ValueError("unsupported release manifest")
    assets = manifest["sha256"]
    offline = manifest["offline"]
    if not isinstance(assets, dict) or not isinstance(offline, list):
        raise ValueError("invalid manifest")
    if not REQUIRED <= set(offline) <= assets.keys() or "offline.js" not in assets:
        raise ValueError("incomplete offline reader")
    found = set()
    for path in root.rglob("*"):
        name = path.relative_to(root).as_posix()
        if path.is_symlink():
            raise ValueError(f"symlink: {name}")
        if path.is_dir() or path == manifest_path:
            continue
        data = path.read_bytes()
        if not data or hashlib.sha256(data).hexdigest() != assets.get(name):
            raise ValueError(f"empty, changed or unexpected asset: {name}")
        found.add(name)
    if missing := assets.keys() - found:
        raise ValueError(f"missing assets: {sorted(missing)}")
    return len(found)


def stage(source, target):
    verify(source)
    shutil.copytree(source, target)
    if (target / "release.json").read_bytes() != (source / "release.json").read_bytes():
        raise ValueError("staged manifest differs from source")
    print(f"Verified {verify(target)} files at {target}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["revision", "stage"])
    if parser.parse_args().action == "revision":
        print(revision())
    else:
        stage(Path("zero-source/docs"), Path("_site/zero"))
