#!/usr/bin/env python3
"""Round-2 lane b: ``2026-12-01_lmu_equities_archive_evidence.py --pack-cells`` -- claimed (round-1 handoff)
"deterministic; reproduces a committed tarball's 155 members exactly".

For every committed service/suites/<suite>/cells.tar.gz: extract it (tarfile, filter="tar": modes as archived) into
tmp/validation-r2-b/fx_pack/<suite>/, re-pack it with the script's own pack_cells() at the docstring's mtime, and
compare (1) the member lists (order, name, type, mode, size, mtime, uid, gid, uname, gname, linkname, content sha256),
(2) the uncompressed tar bytes, (3) the .tar.gz bytes, (4) a second pack of the same tree. Then two probes of
pack_cells' own contract on a small tree: a dotfile in cells/, and the same tree under umask 022.
Writes only under tmp/validation-r2-b/fx_pack/. Run from the worktree root.
"""
from __future__ import annotations

import calendar
import glob
import gzip
import hashlib
import importlib.util
import io
import os
import shutil
import sys
import tarfile
import time

W = os.getcwd()
FX = os.path.join(W, "tmp", "validation-r2-b", "fx_pack")
R = os.path.join(W, "reports", "2026-12-01_lmu-equities-skill-study")
MTIME = calendar.timegm(time.strptime("2026-12-02T00:00:00Z", "%Y-%m-%dT%H:%M:%SZ"))


def load_archive_module():
    path = os.path.join(W, "util", "ad-hoc", "2026-12-01_lmu_equities_archive_evidence.py")
    spec = importlib.util.spec_from_file_location("lmu_archive_evidence", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["lmu_archive_evidence"] = mod
    spec.loader.exec_module(mod)
    return mod


def members(tgz: str) -> list[tuple]:
    out = []
    with tarfile.open(tgz, "r:gz") as tar:
        for m in tar.getmembers():
            digest = hashlib.sha256(tar.extractfile(m).read()).hexdigest() if m.isfile() else None
            out.append((m.name, m.type, oct(m.mode), m.size, m.mtime, m.uid, m.gid, m.uname, m.gname, m.linkname, digest))
    return out


def raw_tar(tgz: str) -> bytes:
    with gzip.open(tgz, "rb") as fh:
        return fh.read()


def header(tgz: str) -> bytes:
    with open(tgz, "rb") as fh:
        return fh.read(10)


def main() -> int:
    mod = load_archive_module()
    shutil.rmtree(FX, ignore_errors=True)
    os.makedirs(FX)
    for tgz in sorted(glob.glob(os.path.join(R, "service", "suites", "*", "cells.tar.gz"))):
        sid = os.path.basename(os.path.dirname(tgz))
        work = os.path.join(FX, sid)
        os.makedirs(work)
        with tarfile.open(tgz, "r:gz") as tar:
            # Our own committed study artifact: only plain files and directories under cells/ (checked here), so it is
            # extracted with the modes as archived (the "tar" filter would clear group-write: 0775 -> 0755).
            assert all((m.isfile() or m.isdir()) and m.name.split("/")[0] == "cells" and ".." not in m.name.split("/") for m in tar.getmembers())
            tar.extractall(work, filter="fully_trusted")
        shutil.copytree(work, work + ".again")
        packed = mod.pack_cells(work, MTIME)
        again = mod.pack_cells(work + ".again", MTIME)
        a, b = members(tgz), members(packed)
        first_diff = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None)
        print(f"{sid}: committed {len(a)} members, re-packed {len(b)}; member lists equal={a == b}"
              + (f" (first difference at #{first_diff}: committed {a[first_diff][:5]} vs re-packed {b[first_diff][:5]})" if first_diff is not None else ""))
        dedup = [m for i, m in enumerate(b) if not (i > 0 and m[0] == "cells" and b[0][0] == "cells")]
        print(f"    re-packed names that occur more than once: {sorted({m[0] for m in b if [x[0] for x in b].count(m[0]) > 1})}; "
              f"member lists equal once the duplicate 'cells' entry is dropped={a == dedup}")
        ra, rb = raw_tar(tgz), raw_tar(packed)
        print(f"    uncompressed tar bytes equal={ra == rb} (committed {len(ra)} B, re-packed {len(rb)} B); .tar.gz bytes equal={open(tgz, 'rb').read() == open(packed, 'rb').read()}")
        print(f"    gzip header committed {header(tgz).hex()} re-packed {header(packed).hex()}; two packs of one tree byte-identical={open(packed, 'rb').read() == open(again, 'rb').read()}")
        if ra != rb:
            # locate the first differing 512-byte block and describe it
            blk = next(i for i in range(0, min(len(ra), len(rb)), 512) if ra[i : i + 512] != rb[i : i + 512])
            ca, cb = ra[blk : blk + 512], rb[blk : blk + 512]
            fields = {"name": (0, 100), "mode": (100, 108), "uid": (108, 116), "gid": (116, 124), "size": (124, 136), "mtime": (136, 148), "chksum": (148, 156), "type": (156, 157), "magic": (257, 265), "uname": (265, 297), "gname": (297, 329), "devmajor": (329, 337), "devminor": (337, 345)}
            diffs = {k: (ca[s:e], cb[s:e]) for k, (s, e) in fields.items() if ca[s:e] != cb[s:e]}
            print(f"    first differing tar block at offset {blk}: name {ca[:100].rstrip(bytes(1))!r}; differing header fields {diffs}")

    # Probe 1: a dotfile inside cells/ -- glob('**') skips it, and pack_cells then rmtree()s the source.
    probe = os.path.join(FX, "probe-dotfile")
    os.makedirs(os.path.join(probe, "cells", "c000-x", "run"))
    for rel, text in (("cells/c000-x/run/manifest.json", "{}"), ("cells/c000-x/run/.hidden_note", "keep me"), ("cells/.cellsindex", "keep me too")):
        with open(os.path.join(probe, rel), "w") as fh:
            fh.write(text)
    packed = mod.pack_cells(probe, MTIME)
    names = [m[0] for m in members(packed)]
    print(f"probe-dotfile: packed members {names}; cells/ still on disk: {os.path.exists(os.path.join(probe, 'cells'))}")

    # Probe 2: the same tiny tree written under umask 0o022 and 0o002 (modes are not normalised).
    digests = {}
    for mask in (0o002, 0o022):
        d = os.path.join(FX, f"probe-umask-{mask:03o}")
        old = os.umask(mask)
        try:
            os.makedirs(os.path.join(d, "cells", "c000-x", "run"))
            with open(os.path.join(d, "cells", "c000-x", "run", "manifest.json"), "w") as fh:
                fh.write("{}")
        finally:
            os.umask(old)
        p = mod.pack_cells(d, MTIME)
        digests[mask] = hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
        print(f"probe-umask {mask:03o}: member modes {[m[2] for m in members(p)]} sha256 {digests[mask]}")
    print(f"probe-umask: identical tarballs across umasks={len(set(digests.values())) == 1}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
