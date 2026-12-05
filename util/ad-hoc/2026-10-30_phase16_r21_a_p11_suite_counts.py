# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21A (replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p11_suite_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21A probe 11: suite counts. For each ci.yml given, the number of distinct test modules run by
``python3 -m unittest`` (and the raw line count); for each AGENTS.md, every stated count of the form "<n>
``python3 -m unittest`` commands" or "full ordered list of <n>"; for a CHANGELOG, every "(<n> suites)".

Usage: python3 p11_suite_counts.py <file> [<file> ...]   (kind by name: ci_*, agents_*, changelog_*)
"""

import re
import sys
from pathlib import Path

for f in sys.argv[1:]:
    p = Path(f)
    t = p.read_text(encoding="utf-8")
    if p.name.startswith("ci_"):
        raw = re.findall(r"python3 -m unittest[^\n]*", t)
        mods = []
        for ln in raw:
            for m in re.findall(r"(tests[./][A-Za-z0-9_./-]+)", ln):
                mods.append(m.replace("/", ".").removesuffix(".py"))
        conflict = t.count("<<<<<<<")
        print(f"{p.name:24s} unittest lines {len(raw):4d}; distinct modules {len(set(mods)):4d}; conflict markers {conflict}")
    elif p.name.startswith("agents_"):
        a = re.findall(r"full ordered list of (\d+)", t)
        b = re.findall(r"(\d+) `python3 -m unittest`", t)
        print(f"{p.name:24s} 'full ordered list of' {a}; '<n> `python3 -m unittest`' {b}; Last Updated {re.findall(r'Last Updated\*\*: ([0-9-]+)', t)}")
    elif p.name.startswith("changelog_"):
        print(f"{p.name:24s} '(<n> suites)' {re.findall(r'[(](\d+) suites[)]', t)[:6]}")
