#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkC/o13_crosscheck.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R34A fork C: cross-check the pre-launch pass's part of the parent's O13 (and h1025's Git state) against the
HEAD reflogs as read by reflogs.py (head_1109_1113.txt).

For a span of lines of a file at 1e5ac104 it extracts every HH:MM:SSZ time and every backticked 8-hex sha, and reports
(a) each sha that is not an old or new sha of any reflog row in the listing, (b) each time that is not the time of
any reflog row; then (c) each reflog row of the span 2026-11-09 15:08:53Z .. 2026-11-12 23:11:06Z whose message opens
with pull/merge and whose new sha the text does not hold.

usage: o13_crosscheck.py <file> <first line> <last line> <reflog listing>
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()

def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


path, a, b, listing = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
text = " ".join(_p16_read(path, encoding="utf-8").split("\n")[a - 1 : b])
rows = []
for ln in _p16_lines(listing, encoding="utf-8"):
    m = re.match(r"^(\d{4}-\d\d-\d\d) (\d\d:\d\d:\d\d)Z (\S+)\s+([0-9a-f]{8}) -> ([0-9a-f]{8}) (.*)$", ln.rstrip("\n"))
    if m:
        rows.append(m.groups())
shas_text = set(re.findall(r"`([0-9a-f]{8})`", text))
times_text = set(re.findall(r"\b(\d\d:\d\d:\d\d)Z", text))
shas_log = {r[3] for r in rows} | {r[4] for r in rows}
times_log = {r[1] for r in rows}
print(f"{path.rsplit('/', 1)[-1]} :{a}-{b}: {len(shas_text)} shas, {len(times_text)} times in the text; {len(rows)} reflog rows")
print("shas in the text that no reflog row of the listing holds:", sorted(shas_text - shas_log))
print("times in the text that no reflog row of the listing has:", sorted(times_text - times_log))
missing = []
for d, t, repo, old, new, msg in rows:
    stamp = f"{d} {t}"
    if not ("2026-11-09 15:08:53" < stamp <= "2026-11-12 23:11:06"):
        continue
    if msg.split(":")[0].split()[0] in ("pull", "merge") and new not in shas_text:
        missing.append(f"{stamp}Z {repo} {old}->{new} {msg.split(':')[0]}")
print(f"pull/merge rows of the span whose new sha the text does not hold: {len(missing)}")
for m in missing:
    print("   ", m)
