#!/usr/bin/env python3
"""
Freeze validated files into a snapshot directory for a signed batch upload, with a sha256 manifest.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc — one-off (the British-spelling sweep's uploads; reusable for any whole-file carrier)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-07_flood4_signed_push_batches.py (its --snapshot); juniper-ml#2718 (part 3, uploaded
         from such a snapshot); util/ad-hoc/2026-11-30_verify_blobs_against_ref.py (the check after the merge)

Copies each repo-relative path in PATHS_TXT to SNAPSHOT/<path>, checks every copy's sha256 against its source, and
writes SNAPSHOT.sha256 in sha256sum format (repo paths), so `sha256sum -c` from the repo root re-checks the worktree
against the frozen copy before the upload. Refuses an existing SNAPSHOT.

Usage:
    python3 util/ad-hoc/2026-11-30_signed_upload_snapshot.py PATHS_TXT SNAPSHOT
"""

from __future__ import annotations

import hashlib
import shutil
import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.split("Usage:")[1].strip(), file=sys.stderr)
        return 2
    paths = [p for p in Path(argv[0]).read_text(encoding="utf-8").splitlines() if p]
    snap = Path(argv[1])
    if snap.exists():
        print(f"refusing: {snap} exists", file=sys.stderr)
        return 1
    lines = []
    for name in paths:
        dest = snap / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(name, dest)
        digest = hashlib.sha256(dest.read_bytes()).hexdigest()
        if digest != hashlib.sha256(Path(name).read_bytes()).hexdigest():
            print(f"copy differs: {name}", file=sys.stderr)
            return 1
        lines.append(f"{digest}  {name}")
    Path(f"{snap}.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"snapshot {snap}: {len(paths)} files, {sum((snap / name).stat().st_size for name in paths)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
