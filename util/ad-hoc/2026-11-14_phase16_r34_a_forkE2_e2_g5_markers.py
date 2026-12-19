#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkE2/e2_g5_markers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Fork E2 of Lane 16P-R34A: count the G5 markers under util/ad-hoc of an extracted tree, by round and lane.

usage: e2_g5_markers.py <extracted root> [<extracted root> ...]
A tool marker is a line that begins with the G5 tool's MARKER text (read from the tool's own source in that tree, so
this script holds no copy of it); a hand marker is a line beginning "# Edited <date> by hand for gate G5". Prints
the totals, the breakdown by archive group (2026-10-10 probes; Phase 16's round and lane), where the marker line sits
in each file (line number), and any file with more than one marker or with both kinds. Also counts files that still
hold the needle (the home path, built by concatenation) and, of the tool-marked files, how many hold the tool's
ADDED import line.
"""
import collections
import os
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


NEEDLE = "/home/" + "pcalnon"
HAND = re.compile(r"^# Edited \d{4}-\d{2}-\d{2} by hand for gate G5")

for root in sys.argv[1:]:
    d = os.path.join(root, "util", "ad-hoc")
    tool_src = _p16_read(os.path.join(d, "2026-10-24_phase16_home_path_literal_rewrite.py"), encoding="utf-8")
    m = re.search(r'MARKER = \(\s*"([^"]*)"\s*"([^"]*)"\s*\)', tool_src)
    marker = (m.group(1) + m.group(2)).replace("\\n", "")
    added = re.search(r'ADDED = "([^"]*)"', tool_src).group(1).replace("\\n", "")
    tool, hand, needle_files = {}, {}, []
    for dp, _dn, files in os.walk(d):
        for f in files:
            p = os.path.join(dp, f)
            try:
                lines = _p16_read(p, encoding="utf-8", errors="replace").split("\n")
            except OSError:
                continue
            t = [i + 1 for i, ln in enumerate(lines) if ln.startswith(marker)]
            h = [i + 1 for i, ln in enumerate(lines) if HAND.match(ln)]
            if t:
                tool[f] = (t, any(ln == added for ln in lines))
            if h:
                hand[f] = h
            if any(NEEDLE in ln for ln in lines):
                needle_files.append(f)
    print(f"== {root}: tool-marked {len(tool)}, hand-marked {len(hand)}, total {len(set(tool) | set(hand))}; both kinds {sorted(set(tool) & set(hand))}")
    print(f"   tool marker on line: {dict(collections.Counter(v[0][0] for v in tool.values()))}; files with 2+ tool markers: {[f for f, v in tool.items() if len(v[0]) > 1]}")
    print(f"   hand marker on line: {dict(collections.Counter(v[0] for v in hand.values()))}; files with 2+ hand markers: {[f for f, v in hand.items() if len(v) > 1]}")
    print(f"   tool-marked files holding the tool's added import line: {sum(1 for v in tool.values() if v[1])}")

    def group(f):
        if f.startswith("2026-10-10_phase12_"):
            return "2026-10-10"
        mm = re.match(r"\d{4}-\d{2}-\d{2}_phase16_r(\d+)_([a-z])_", f)
        if mm:
            return f"r{int(mm.group(1)):02d}{mm.group(2)}"
        return "other:" + f

    gt = collections.Counter(group(f) for f in tool)
    gh = collections.Counter(group(f) for f in hand)
    byround = collections.Counter()
    for g, c in list(gt.items()) + list(gh.items()):
        byround[g[:3] if g.startswith("r") else g] += c
    print(f"   by round (tool+hand): {dict(sorted(byround.items()))}")
    print(f"   tool by round+lane: {dict(sorted(gt.items()))}")
    print(f"   hand by round+lane: {dict(sorted(gh.items()))}; hand files: {sorted(hand)}")
    marked = set(tool) | set(hand)
    print(f"   files under util/ad-hoc still holding the needle: {len(needle_files)}; of them G5-marked: {len([f for f in needle_files if f in marked])}")
