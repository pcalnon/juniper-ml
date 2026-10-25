#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'check1_categories.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed, 0 unused import(s), 0 unread global(s) renamed.
"""Lane 16P-C: categorise the 289 restored paths against Phase 16's inventory ("Who, and from what"):
38 evidence files; thirteen 2026-10-10 instruments and run wrappers; four repaired census instruments;
25 briefs + the PR body draft; 10 consensus reports; ten replayable passes; 182 archived lane probes;
four review tools; two handoffs. Also count what the glob util/ad-hoc/2026-10-10_phase12_r*_*.py matches.
"""
import fnmatch
import os


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


D = os.path.dirname(os.path.abspath(__file__))
LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
H1008 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-08_canopy-pacer-731-landed-phase12-owed.md"
local = []
for line in _p16_lines(os.path.join(D, "local_namestatus.txt")):
    st, p = line.rstrip("\n").split("\t", 1)
    if p not in (LEDGER, H1008):
        local.append(p)
print("restored:", len(local))
cats = {
    "evidence (pacer-merged-live)": lambda p: p.startswith("reports/e2e-canopy-2026-09-02/pacer-merged-live/"),
    "drafts": lambda p: p.startswith("reports/e2e-canopy-2026-09-02/drafts/"),
    "consensus reports": lambda p: p.startswith("reports/e2e-canopy-2026-09-02/consensus/"),
    "handoffs": lambda p: p.startswith("prompts/"),
    "passes round{1..10}_corrections": lambda p: fnmatch.fnmatch(p, "util/ad-hoc/2026-10-10_phase12_ledger_round*_corrections.py"),
    "probes phase12_r<round>_*": lambda p: fnmatch.fnmatch(p, "util/ad-hoc/2026-10-10_phase12_r*_*.py") and not fnmatch.fnmatch(p, "util/ad-hoc/2026-10-10_phase12_ledger_round*_corrections.py"),
    "census instruments (2026-10-04/05)": lambda p: p.startswith("util/ad-hoc/2026-10-04_") or p.startswith("util/ad-hoc/2026-10-05_"),
}
assigned = {}
for p in local:
    for name, f in cats.items():
        if f(p):
            assigned.setdefault(name, []).append(p)
            break
    else:
        assigned.setdefault("other", []).append(p)
for name, ps in assigned.items():
    print(f"{name}: {len(ps)}")
for p in sorted(assigned.get("other", [])):
    print("    other:", p)
glob_hits = [p for p in local if fnmatch.fnmatch(p, "util/ad-hoc/2026-10-10_phase12_r*_*.py")]
print("glob util/ad-hoc/2026-10-10_phase12_r*_*.py matches among restored:", len(glob_hits))
glob2 = [p for p in local if fnmatch.fnmatch(p, "util/ad-hoc/2026-10-10_phase12_ledger_round*_corrections.py")]
print("glob util/ad-hoc/2026-10-10_phase12_ledger_round*_corrections.py:", len(glob2))
# probe file name shapes
shapes = {}
for p in assigned.get("probes phase12_r<round>_*", []):
    b = os.path.basename(p)
    key = b.split("_")[2] if len(b.split("_")) > 2 else b
    shapes[key] = shapes.get(key, 0) + 1
print("probe prefixes:", dict(sorted(shapes.items())))
