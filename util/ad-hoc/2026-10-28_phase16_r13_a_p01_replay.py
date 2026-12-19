#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p01_replay.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 1: replay round 12's pass on 4dcd0cd7's copies of its 8 files, compare with cc2bd0ba's.

Extracts r4d_8.tar into replay/ and cc2_8.tar into want/, runs the pass (pass_r12.py, git show cc2bd0ba's copy)
with --check and then for real from replay/'s root, and compares each result byte for byte with want/.
"""

import hashlib
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPLAY = HERE / "replay"
WANT = HERE / "want"


def extract(tar, dest):
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir()
    with tarfile.open(tar) as tf:
        tf.extractall(dest, filter="data")
    return sorted(p.relative_to(dest).as_posix() for p in dest.rglob("*") if p.is_file())


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]


def main():
    a = extract(HERE / "r4d_8.tar", REPLAY)
    b = extract(HERE / "cc2_8.tar", WANT)
    print("replay files:", len(a), "want files:", len(b), "same set:", a == b)
    passpy = HERE / "pass_r12.py"
    before = {f: sha(REPLAY / f) for f in a}
    r = subprocess.run([sys.executable, "-B", str(passpy), "--check"], cwd=REPLAY, capture_output=True, text=True)
    print("--check rc", r.returncode, "|", r.stdout.strip(), "|", r.stderr.strip()[:300])
    after = {f: sha(REPLAY / f) for f in a}
    print("--check wrote nothing:", before == after)
    r = subprocess.run([sys.executable, "-B", str(passpy)], cwd=REPLAY, capture_output=True, text=True)
    print("run rc", r.returncode, "|", r.stdout.strip(), "|", r.stderr.strip()[:300])
    allok = True
    for f in a:
        same = (REPLAY / f).read_bytes() == (WANT / f).read_bytes()
        allok &= same
        print(("SAME " if same else "DIFF ") + f)
    print("ALL BYTE-IDENTICAL:", allok)
    # A second run must fail (each substitution's old text is gone) -- the pass is not idempotent by design.
    r = subprocess.run([sys.executable, "-B", str(passpy), "--check"], cwd=REPLAY, capture_output=True, text=True)
    print("second --check rc", r.returncode, "|", r.stdout.strip()[:200], "|", r.stderr.strip()[:200])


if __name__ == "__main__":
    main()
