#!/usr/bin/env python3
# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24B (adversarial on round 23's changes: the demo legs' copies and their keeping, the legs' control stream and its REST fallback, O13's citing files and seconds, round 22's corrected record, the outputs rule's report logs, #2360's third conflict, the banners, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p15_replay.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24B p15: replay round 23's pass on 7be65215's seven files in a scratch tree, and compare its output with
da8a682d's seven files byte for byte.

Usage: p15_replay.py <req_7be6.txt> <batch_7be6.bin> <req_da8a.txt> <batch_da8a.bin> <pass.py.txt> <treedir>
Writes only under <treedir>. Runs the pass with --check first, then for real, both with cwd=<treedir>."""

import shutil
import subprocess
import sys
from pathlib import Path


def objects(req_file, batch_file):
    reqs = [r for r in Path(req_file).read_text().splitlines() if r.strip()]
    data = Path(batch_file).read_bytes()
    pos, out = 0, {}
    for req in reqs:
        nl = data.index(b"\n", pos)
        header = data[pos:nl].decode()
        pos = nl + 1
        _sha, _typ, size = header.split(" ")
        size = int(size)
        out[req.split(":", 1)[1]] = data[pos: pos + size]
        pos += size + 1
    return out


def main():
    before = objects(sys.argv[1], sys.argv[2])
    after = objects(sys.argv[3], sys.argv[4])
    tree = Path(sys.argv[6])
    if tree.exists():
        shutil.rmtree(tree)
    for p, b in before.items():
        f = tree / p
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(b)
    pass_py = tree / "pass_r23.py"
    shutil.copyfile(sys.argv[5], pass_py)
    r = subprocess.run([sys.executable, "-I", "-B", str(pass_py), "--check"], cwd=tree, capture_output=True, text=True)
    print("CHECK exit", r.returncode, "|", r.stdout.strip().splitlines()[-1:] if r.stdout.strip() else "", r.stderr.strip()[-300:])
    r = subprocess.run([sys.executable, "-I", "-B", str(pass_py)], cwd=tree, capture_output=True, text=True)
    print("APPLY exit", r.returncode, "|", r.stdout.strip().splitlines()[-1:] if r.stdout.strip() else "", r.stderr.strip()[-300:])
    for p, b in after.items():
        got = (tree / p).read_bytes()
        print(f"{'SAME' if got == b else 'DIFF'} {p}")


if __name__ == "__main__":
    main()
