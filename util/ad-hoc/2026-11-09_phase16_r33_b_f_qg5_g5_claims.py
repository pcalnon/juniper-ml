#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_qg5/g5_claims.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33B fork probe: find G5-account claims in documents by paragraph, not by phrasing.

Each file is split into units (a list item with its continuation lines, or a paragraph); a unit is reported when it
mentions G5 / Path.home / home_path_literal / 'by hand' / 'by the tool' / 'rewrit' / 'refused' AND holds one of the
figures 92, 93, 98, 99, 100, 107 (or 'ninety', 'hundred'). Prints the file, the unit's first line number, the figures
found, and the unit's round context (the nearest preceding '- **Round N**' line, for the ledger's Consensus record).

Usage: python3 g5_claims.py <file> [...]
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


TOPIC = re.compile(r"G5|Path\.home|home_path_literal|by hand|by the tool|the tool's|rewr|refused", re.I)
FIG = re.compile(r"(?<![\d.,:/`-])(92|93|98|99|100|107)(?![\d.,/])|ninety|hundred", re.I)
for path in sys.argv[1:]:
    lines = _p16_read(path, encoding="utf-8", errors="replace").splitlines()
    units = []
    cur, start = [], None
    for i, ln in enumerate(lines, 1):
        is_new = bool(re.match(r"^\s*([-*]|\d+\.)\s", ln)) or not ln.strip() or ln.startswith("#")
        if is_new and cur:
            units.append((start, " ".join(cur)))
            cur, start = [], None
        if ln.strip():
            if start is None:
                start = i
            cur.append(ln.strip())
    if cur:
        units.append((start, " ".join(cur)))
    round_at = {}
    last = None
    for i, ln in enumerate(lines, 1):
        m = re.match(r"^- \*\*Round (\d+)\*\*", ln)
        if m:
            last = int(m.group(1))
        round_at[i] = last
    for start, text in units:
        if not TOPIC.search(text):
            continue
        figs = [m.group(0) for m in FIG.finditer(text)]
        if not figs:
            continue
        ctx = round_at.get(start)
        print(f"{path}:{start} round-record={ctx} figures={sorted(set(figs))}")
        for m in re.finditer(r"[^.;]*\b(?:99|92|107|100)\b[^.;]*", text):
            s = m.group(0).strip()
            if TOPIC.search(s) or "G5" in text:
                print("      ", s[:230])
