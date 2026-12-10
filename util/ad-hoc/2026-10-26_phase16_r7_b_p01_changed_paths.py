#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 7, Lane 16P-R7B (adversarial on round 6's changes: the reaper rule, the trio, the holders and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p01_changed_paths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R7B probe p01: categorise `git diff --name-status f694a450 9c285e55` (saved to a file)
and print the counts the PR body draft and h1025's "Changed by this session" state."""
import re
import sys
from collections import Counter, defaultdict


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


path = sys.argv[1]
rows = [line.rstrip("\n").split("\t") for line in _p16_lines(path, encoding="utf-8") if line.strip()]
status = Counter(r[0] for r in rows)
print("TOTAL", len(rows), dict(status))

cats = defaultdict(list)
for st, p in rows:
    if p.startswith("notes/"):
        cats["notes"].append((st, p))
    elif p.startswith("prompts/"):
        cats["prompts"].append((st, p))
    elif p.startswith("reports/e2e-canopy-2026-09-02/pacer-merged-live/"):
        cats["pacer-merged-live"].append((st, p))
    elif p.startswith("reports/e2e-canopy-2026-09-02/phase16-port/"):
        cats["phase16-port"].append((st, p))
    elif p.startswith("reports/e2e-canopy-2026-09-02/drafts/"):
        cats["drafts"].append((st, p))
    elif p.startswith("reports/e2e-canopy-2026-09-02/consensus/"):
        cats["consensus"].append((st, p))
    elif p.startswith("util/ad-hoc/"):
        cats["util-ad-hoc"].append((st, p))
    else:
        cats["other"].append((st, p))

for k, v in cats.items():
    print(f"\n== {k}: {len(v)} ({dict(Counter(s for s, _ in v))})")
    if k in ("notes", "prompts", "phase16-port", "other", "consensus"):
        for s, p in v:
            print("  ", s, p)

# drafts breakdown
d = [p for _, p in cats["drafts"]]
b1010 = [p for p in d if re.search(r"/lane12", p)]
b16 = [p for p in d if re.search(r"/lane16P", p)]
other_d = [p for p in d if p not in b1010 and p not in b16]
print("\ndrafts: 2026-10-10 briefs", len(b1010), "| lane16P* briefs", len(b16), "| other", other_d)
print("lane16P* briefs:", sorted(x.rsplit("/", 1)[1] for x in b16))

# util/ad-hoc breakdown
u = [(s, p.rsplit("/", 1)[1]) for s, p in cats["util-ad-hoc"]]
pats = {
    "1010_instruments_wrappers": r"^2026-10-10_(?!phase12_)",
    "1010_passes": r"^2026-10-10_phase12_ledger_round\d+_corrections\.py$",
    "1010_lane_probes": r"^2026-10-10_phase12_r[0-9]",
    "1010_other_phase12": r"^2026-10-10_phase12_(?!ledger_round)(?!r[0-9])",
    "p16_passes": r"^2026-10-2\d_phase16_ledger_round\d+_corrections\.py$",
    "p16_probes": r"^2026-10-2\d_phase16_r\d+_",
}
assigned = set()
for name, pat in pats.items():
    hits = [n for s, n in u if re.search(pat, n)]
    assigned.update(hits)
    print(f"{name}: {len(hits)}")
    if name in ("1010_instruments_wrappers", "1010_other_phase12", "p16_passes"):
        for h in sorted(hits):
            print("    ", h)
rest = [(s, n) for s, n in u if n not in assigned]
print("unassigned util/ad-hoc:", len(rest))
for s, n in sorted(rest, key=lambda x: x[1]):
    print("    ", s, n)

# per-round Phase 16 probes
per = Counter()
for s, n in u:
    m = re.match(r"^(2026-10-2\d)_phase16_r(\d+)_([a-c])", n)
    if m:
        per[(m.group(2), m.group(3))] += 1
print("p16 probes by round/lane:", sorted(per.items()))
tot = Counter()
for (r, l), c in per.items():
    tot[r] += c
print("p16 probes by round:", sorted(tot.items(), key=lambda x: int(x[0])), "sum", sum(tot.values()))
