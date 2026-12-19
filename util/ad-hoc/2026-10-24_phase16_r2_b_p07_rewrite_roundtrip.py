#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2B (adversarial on round 1's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p07_rewrite_roundtrip.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2B probe 07: is "--reverse prints each probe as the lane ran it" true for all 70 rewritten probes?

For every util/ad-hoc/2026-10-10_phase12_r*.py that differs between tree305/ (3050eaec) and tree486/ (486e05ba),
runs the freeze's rewrite script `--reverse` on the 486e05ba copy and compares its stdout byte-for-byte with the
3050eaec copy and with the 1c38266a copy (tree1c38/, the provenance tip the lanes' files were restored from).
Also counts: files rewritten, needle lines in the originals, and files that already used Path.home() before the
rewrite (a case --reverse would mistake for its own work).
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
T305, T486, T1C = HERE / "tree305" / "util" / "ad-hoc", HERE / "tree486" / "util" / "ad-hoc", HERE / "tree1c38" / "util" / "ad-hoc"
RW = T486 / "2026-10-24_phase16_home_path_literal_rewrite.py"
NEEDLE = ("/home/" + "pcalnon").encode()

changed = []
for p in sorted(T486.glob("2026-10-10_phase12_r*.py")):
    q = T305 / p.name
    if not q.exists():
        print("NEW at 486e05ba:", p.name)
        continue
    if p.read_bytes() != q.read_bytes():
        changed.append(p.name)
print(f"2026-10-10_phase12_r* files differing between 3050eaec and 486e05ba: {len(changed)}")

needle_lines = 0
ok305 = ok1c = 0
bad = []
pre_home = []
for name in changed:
    orig = (T305 / name).read_bytes()
    needle_lines += sum(1 for raw in orig.split(b"\n") if NEEDLE in raw)
    if re.search(rb"Path\.home\(\)", orig):
        pre_home.append(name)
    proc = subprocess.run([sys.executable, "-I", str(RW), "--reverse", str(T486 / name)], capture_output=True)
    out = proc.stdout
    if out == orig:
        ok305 += 1
    else:
        bad.append((name, proc.returncode, len(out), len(orig)))
    c1 = T1C / name
    if c1.exists() and out == c1.read_bytes():
        ok1c += 1
print(f"needle lines in the 3050eaec originals: {needle_lines}")
print(f"--reverse equals the 3050eaec original: {ok305} of {len(changed)}; equals 1c38266a: {ok1c}")
print(f"originals that already used Path.home(): {len(pre_home)} {pre_home[:5]}")
for b in bad[:10]:
    print("   MISMATCH", b)

# all 2026-10-10_phase12_r* in 3050eaec vs 1c38266a identical?
same = diff = 0
for q in sorted(T305.glob("2026-10-10_phase12_r*.py")):
    c1 = T1C / q.name
    if c1.exists() and c1.read_bytes() == q.read_bytes():
        same += 1
    else:
        diff += 1
print(f"3050eaec vs 1c38266a for 2026-10-10_phase12_r*: {same} identical, {diff} differ/missing")
