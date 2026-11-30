#!/usr/bin/env python3
"""
Compare each listed local file's git blob id with the blob a juniper-ml ref on GitHub holds at the same path.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc — investigation (read-only: one gh api call)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: juniper-ml#2718 (part 3 of the British-spelling sweep: 255 of 255 blobs equal on main at 00fb3000);
         util/ad-hoc/2026-11-30_signed_upload_snapshot.py (the snapshot it compares)

One recursive trees call, so it scales to a whole carrier. A squash merge can still differ from the tested tree (a
re-sync merging main into the branch, a conflict resolved server-side), so compare the merge commit, not the branch.

Usage:
    python3 util/ad-hoc/2026-11-30_verify_blobs_against_ref.py REF PATHS_TXT [--root DIR]
Exit 0 when every path matches, 1 otherwise.
"""

from __future__ import annotations

import hashlib
import json
import subprocess  # nosec B404 - gh api only
import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__.split("Usage:")[1].strip(), file=sys.stderr)
        return 2
    ref, paths_file = argv[0], Path(argv[1])
    root = Path(argv[argv.index("--root") + 1]) if "--root" in argv else Path.cwd()
    out = subprocess.run(["gh", "api", f"repos/pcalnon/juniper-ml/git/trees/{ref}?recursive=1"], capture_output=True, text=True, check=True).stdout  # nosec B603 B607
    tree = json.loads(out)
    if tree.get("truncated"):
        print("ERROR: the tree listing is truncated", file=sys.stderr)
        return 1
    remote = {entry["path"]: entry["sha"] for entry in tree["tree"] if entry["type"] == "blob"}
    paths = [p.strip() for p in paths_file.read_text(encoding="utf-8").splitlines() if p.strip()]
    bad = 0
    for name in paths:
        data = (root / name).read_bytes()
        local = hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()  # git's blob id
        if remote.get(name) != local:
            bad += 1
            print(f"DIFFERENT {name}: remote {remote.get(name)} local {local}")
    print(f"{len(paths) - bad} of {len(paths)} blobs equal at {ref}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
