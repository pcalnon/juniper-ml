#!/usr/bin/env python3
"""Round-2 lane b: does the GNU tar loop in archive_evidence.py's docstring reproduce the committed cells.tar.gz from
an extraction of it (provenance claim), and does pack_cells() with the duplicate-'cells' fix proposed in fixes.json
(components sort, include_hidden, normpath filter) reproduce the committed members exactly?

Writes only under tmp/validation-r2-b/fx_pack_gnu/. Run from the worktree root.
"""
from __future__ import annotations

import calendar
import glob
import gzip
import hashlib
import os
import shutil
import subprocess
import tarfile
import time

W = os.getcwd()
FX = os.path.join(W, "tmp", "validation-r2-b", "fx_pack_gnu")
R = os.path.join(W, "reports", "2026-12-01_lmu-equities-skill-study")
MTIME = calendar.timegm(time.strptime("2026-12-02T00:00:00Z", "%Y-%m-%dT%H:%M:%SZ"))


def fixed_pack_cells(suite_dir: str, mtime: int) -> str:
    """archive_evidence.pack_cells with the proposed fix (see fixes.json), kept otherwise identical."""
    src = os.path.join(suite_dir, "cells")
    out = os.path.join(suite_dir, "cells.fixed.tar.gz")
    found = [p for p in glob.glob(os.path.join(src, "**"), recursive=True, include_hidden=True) if os.path.normpath(p) != src]
    paths = [src] + sorted(found, key=lambda p: os.path.relpath(p, src).split(os.sep))

    def normalise(info: tarfile.TarInfo) -> tarfile.TarInfo:
        info.uid = info.gid = 0
        info.uname = info.gname = ""
        info.mtime = mtime
        return info

    with open(out, "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz, tarfile.open(fileobj=gz, mode="w", format=tarfile.GNU_FORMAT) as tar:
        for path in paths:
            tar.add(path, arcname=os.path.relpath(path, suite_dir), recursive=False, filter=normalise)
    return out


def members(tgz: str) -> list[tuple]:
    out = []
    with tarfile.open(tgz, "r:gz") as tar:
        for m in tar.getmembers():
            digest = hashlib.sha256(tar.extractfile(m).read()).hexdigest() if m.isfile() else None
            out.append((m.name, m.type, oct(m.mode), m.size, m.mtime, m.uid, m.gid, m.uname, m.gname, m.linkname, digest))
    return out


def main() -> int:
    shutil.rmtree(FX, ignore_errors=True)
    os.makedirs(FX)
    for tgz in sorted(glob.glob(os.path.join(R, "service", "suites", "*", "cells.tar.gz"))):
        sid = os.path.basename(os.path.dirname(tgz))
        work = os.path.join(FX, sid)
        os.makedirs(work)
        with tarfile.open(tgz, "r:gz") as tar:
            assert all((m.isfile() or m.isdir()) and m.name.split("/")[0] == "cells" and ".." not in m.name.split("/") for m in tar.getmembers())
            tar.extractall(work, filter="fully_trusted")
        gnu = os.path.join(FX, f"{sid}.gnu.tar.gz")
        subprocess.run(["tar", "--sort=name", "--mtime=2026-12-02 00:00Z", "--owner=0", "--group=0", "--numeric-owner", "-czf", gnu, "-C", work, "cells"], check=True)
        committed = open(tgz, "rb").read()
        print(f"{sid}: GNU tar loop -> .tar.gz byte-identical to the committed one={open(gnu, 'rb').read() == committed}; "
              f"uncompressed identical={gzip.decompress(open(gnu, 'rb').read()) == gzip.decompress(committed)}")
        fixed = fixed_pack_cells(work, MTIME)
        print(f"    fixed pack_cells: members equal to the committed ones={members(fixed) == members(tgz)} ({len(members(fixed))} vs {len(members(tgz))}); "
              f"uncompressed tar identical={gzip.decompress(open(fixed, 'rb').read()) == gzip.decompress(committed)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
