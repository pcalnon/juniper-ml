# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5B (adversarial on round 4's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p04_changed_by_session.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R5B p04: classify every path `git diff --name-status f694a450 11966d19` lists into the categories h1025's
"Changed by this session" and the PR body draft's Files list name, and print the counts each states, so both lists
can be checked for coverage and numbers.

Usage: python3 -I p04_changed_by_session.py <lane_dir>
"""
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

d = Path(sys.argv[1])
rows = [ln.split("\t") for ln in (d / "branch_name_status.txt").read_text().splitlines() if ln]
st = Counter(r[0] for r in rows)
print("name-status:", dict(st), "total", len(rows))
cats = defaultdict(list)
for s, p in rows:
    if p == "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md":
        cats["ledger"].append(p)
    elif p.startswith("prompts/thread-handoff_automated-prompts/"):
        cats["handoffs " + s].append(p)
    elif p.startswith("reports/e2e-canopy-2026-09-02/pacer-merged-live/"):
        cats["pacer-merged-live"].append(p)
    elif p.startswith("reports/e2e-canopy-2026-09-02/phase16-port/"):
        cats["phase16-port"].append(p)
    elif p.startswith("reports/e2e-canopy-2026-09-02/drafts/"):
        name = p.rsplit("/", 1)[1]
        if name.startswith("lane12") :
            cats["drafts 2026-10-10 briefs"].append(p)
        elif name.startswith("lane16P"):
            cats["drafts lane16P briefs"].append(p)
        else:
            cats["drafts other"].append(p)
    elif p.startswith("reports/e2e-canopy-2026-09-02/consensus/"):
        name = p.rsplit("/", 1)[1]
        cats["consensus " + ("10-10" if name.startswith("2026-10-10") else "phase16")].append(p)
    elif p.startswith("util/ad-hoc/"):
        name = p.rsplit("/", 1)[1]
        if s == "M":
            cats["util repairs (M)"].append(p)
        elif re.match(r"2026-10-10_phase12_r\d", name):
            cats["util 10-10 lane probes"].append(p)
        elif re.match(r"2026-10-10_phase12_ledger_round\d+_corrections\.py", name):
            cats["util 10-10 passes"].append(p)
        elif name.startswith("2026-10-10_"):
            cats["util 10-10 other"].append(p)
        elif re.match(r"2026-10-2[45]_phase16_r\d", name):
            cats["util phase16 lane probes"].append(p)
        elif re.match(r"2026-10-25_phase16_ledger_round\d_corrections\.py", name):
            cats["util phase16 passes"].append(p)
        else:
            cats["util phase16 other"].append(p)
    else:
        cats["OTHER " + s].append(p)
for k in sorted(cats):
    print(f"{k}: {len(cats[k])}")
for k in ("handoffs A", "handoffs M", "drafts other", "util 10-10 other", "util repairs (M)", "util phase16 other", "phase16-port"):
    for p in cats.get(k, []):
        print("   ", k, "|", p)
for k in sorted(cats):
    if k.startswith("OTHER"):
        for p in cats[k]:
            print("   ", k, "|", p)
pr = Counter()
for p in cats["util phase16 lane probes"]:
    m = re.match(r"2026-10-2[45]_phase16_(r\d)_([a-c])_", p.rsplit("/", 1)[1])
    pr[m.group(1) + m.group(2)] += 1
print("phase16 probes by round/lane:", dict(sorted(pr.items())))
