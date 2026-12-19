#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'g5_classify.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Classify 'for gate G5' grep hits (git grep -n output) into tool markers (the rewrite tool's MARKER as line 1, or
line 2 after a shebang) and other lines; print the per-file classification and the totals.

Usage: g5_classify.py GREP_OUTPUT
"""
import collections
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


MARKER = (
    "# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py:"
    " its home-directory path constants derive from Path.home(); --reverse restores the archived text."
)

tool = []
other = collections.defaultdict(list)
for raw in _p16_lines(sys.argv[1], encoding="utf-8"):
    raw = raw.rstrip("\n")
    rev, path, lineno, text = raw.split(":", 3)
    lineno = int(lineno)
    if text == MARKER and lineno in (1, 2):
        tool.append(path)
    else:
        other[path].append((lineno, text))

print(f"tool markers (exact MARKER at line 1 or 2): {len(tool)} files")
print(f"files with other 'for gate G5' lines: {len(other)}")
hand = []
for p, hits in sorted(other.items()):
    for ln, t in hits:
        # hand markers start with '#' within the first 5 lines and are not the exact tool marker
        if ln <= 5 and t.lstrip().startswith("#"):
            hand.append((p, ln, t[:160]))
print(f"other lines in the first 5 lines that are comments: {len(hand)}")
for p, ln, t in hand:
    print(f"  HAND? {p}:{ln}: {t}")
by_round = collections.Counter()
for p in tool:
    name = p.rsplit("/", 1)[-1]
    by_round[name[:10] + " " + "_".join(name.split("_")[1:3])] += 1
print("tool markers by date/prefix:")
for k, v in sorted(by_round.items()):
    print(f"  {k}: {v}")
