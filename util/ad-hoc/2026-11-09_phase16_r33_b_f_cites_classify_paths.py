#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_cites/classify_paths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33B fork f_cites: classify the branch's paths (git diff --name-status f694a450 <tip>) into the PR body
draft's Files classes and count each; count archived probes per round, the .bash gate scripts, briefs and reports.

Usage: python3 classify_paths.py <name_status.txt> [label]
"""
import collections
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


rows = [ln.rstrip("\n").split("\t") for ln in _p16_lines(sys.argv[1], encoding="utf-8") if ln.strip()]
label = sys.argv[2] if len(sys.argv) > 2 else ""
paths = [r[1] for r in rows]
status = {r[1]: r[0] for r in rows}
print(f"[{label}] paths {len(paths)}; A {sum(1 for r in rows if r[0] == 'A')}, M {sum(1 for r in rows if r[0] == 'M')}")

top = collections.Counter(p.split("/")[0] for p in paths)
print("top-level dirs:", dict(top))
mods = [p for p in paths if status[p] == "M"]
print("modified:", mods)

adhoc = [p for p in paths if p.startswith("util/ad-hoc/")]
print("util/ad-hoc paths:", len(adhoc))
p12 = [p for p in adhoc if re.match(r"util/ad-hoc/2026-10-10_phase12_r[0-9]+_.*\.py$", p)]
print("  2026-10-10 phase12 lane probes (r[0-9]*_*.py):", len(p12))
p12_passes = [p for p in adhoc if re.match(r"util/ad-hoc/2026-10-10_phase12_ledger_round[0-9]+_corrections\.py$", p)]
print("  2026-10-10 passes:", len(p12_passes))
p1010_other = [p for p in adhoc if p.startswith("util/ad-hoc/2026-10-10_") and p not in p12 and p not in p12_passes]
print("  other 2026-10-10 util/ad-hoc:", len(p1010_other))
for p in p1010_other:
    print("    ", p)

p16_probe = [p for p in adhoc if re.match(r"util/ad-hoc/2026-1[01]-[0-9]{2}_phase16_r[0-9]+_.*\.py$", p)]
print("  Phase 16 round probes (_phase16_r<N>_*.py):", len(p16_probe))
per_round = collections.Counter()
per_round_lane = collections.Counter()
for p in p16_probe:
    m = re.match(r"util/ad-hoc/2026-1[01]-[0-9]{2}_phase16_r([0-9]+)_([a-z])_", p)
    if m:
        per_round[int(m.group(1))] += 1
        per_round_lane[(int(m.group(1)), m.group(2))] += 1
    else:
        m2 = re.match(r"util/ad-hoc/2026-1[01]-[0-9]{2}_phase16_r([0-9]+)_", p)
        per_round[int(m2.group(1))] += 1
        per_round_lane[(int(m2.group(1)), "?")] += 1
for r in sorted(per_round):
    lanes = {k[1]: v for k, v in per_round_lane.items() if k[0] == r}
    print(f"    round {r}: {per_round[r]} {lanes}")
p16_bash = [p for p in adhoc if re.match(r"util/ad-hoc/2026-1[01]-[0-9]{2}_phase16_.*\.bash$", p)]
print("  Phase 16 .bash in util/ad-hoc:", len(p16_bash))
for p in p16_bash:
    print("    ", p)
p16_passes = [p for p in adhoc if re.match(r"util/ad-hoc/2026-1[01]-[0-9]{2}_phase16_ledger_round[0-9]+_corrections\.py$", p)]
print("  Phase 16 passes:", len(p16_passes))
rest = [p for p in adhoc if p not in p12 and p not in p12_passes and p not in p1010_other and p not in p16_probe and p not in p16_bash and p not in p16_passes]
print("  other util/ad-hoc:", len(rest))
for p in rest:
    print("    ", p)

rep = [p for p in paths if p.startswith("reports/")]
print("reports paths:", len(rep))
rc = collections.Counter("/".join(p.split("/")[:3]) for p in rep)
for k, v in sorted(rc.items()):
    print("   ", k, v)
briefs = [p for p in rep if p.startswith("reports/e2e-canopy-2026-09-02/drafts/")]
print("  drafts/:", len(briefs))
b16 = [p for p in briefs if re.search(r"/lane16", p)]
b12 = [p for p in briefs if re.search(r"/lane12", p)]
print("   lane16 briefs", len(b16), "lane12 briefs", len(b12), "other drafts", [p for p in briefs if p not in b16 and p not in b12])
cons = [p for p in rep if p.startswith("reports/e2e-canopy-2026-09-02/consensus/")]
c16 = [p for p in cons if "phase16_port" in p]
c12 = [p for p in cons if "phase12_round" in p]
print("  consensus/:", len(cons), "phase16 reports", len(c16), "phase12 reports", len(c12), "other", [p for p in cons if p not in c16 and p not in c12])
pml = [p for p in rep if p.startswith("reports/e2e-canopy-2026-09-02/pacer-merged-live/")]
print("  pacer-merged-live:", len(pml))
p16port = [p for p in rep if p.startswith("reports/e2e-canopy-2026-09-02/phase16-port/")]
print("  phase16-port:", len(p16port))
for p in p16port:
    print("    ", p)
other_rep = [p for p in rep if p not in briefs and p not in cons and p not in pml and p not in p16port]
print("  other reports:", other_rep)
other = [p for p in paths if not p.startswith(("util/ad-hoc/", "reports/", "prompts/", "notes/"))]
print("other paths:", other)
notes = [p for p in paths if p.startswith("notes/")]
print("notes:", notes)
