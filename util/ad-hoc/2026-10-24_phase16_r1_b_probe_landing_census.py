# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-B (adversarial: what the port adds, and how it fits main) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probe_landing_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed, 0 unused import(s), 0 unread global(s) renamed.
"""Lane 16P-B probe: classify the paths the freeze 3050eaec adds/modifies against f694a450, to check
"289 files restored unchanged from the Linux host's 2026-10-10 work, plus phase16-port/ and the relocator",
and the Phase 16 inventory (13 instruments, 25 briefs, 10 reports, 10 passes, 182 probes, 4 review tools,
2 handoffs). Input: `git diff --name-status f694a450 3050eaec` saved as name_status.txt."""
import collections
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


p = sys.argv[1]
rows = [ln.rstrip("\n").split("\t") for ln in _p16_lines(p) if ln.strip()]
status = collections.Counter(r[0] for r in rows)
print("status counts:", dict(status))
paths = [r[-1] for r in rows]
print("total paths:", len(paths))


def bucket(path):
    if path == "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md":
        return "ledger"
    if path.startswith("reports/e2e-canopy-2026-09-02/phase16-port/"):
        return "phase16-port"
    if path == "util/ad-hoc/2026-10-23_phase16_canopy_line_relocator.py":
        return "relocator"
    if path.startswith("reports/e2e-canopy-2026-09-02/pacer-merged-live/"):
        return "evidence"
    if path.startswith("reports/e2e-canopy-2026-09-02/drafts/"):
        return "drafts"
    if path.startswith("reports/e2e-canopy-2026-09-02/consensus/"):
        return "consensus"
    if re.match(r"util/ad-hoc/2026-10-10_phase12_ledger_round\d+_corrections\.py$", path):
        return "passes"
    if re.match(r"util/ad-hoc/2026-10-10_phase12_r", path):
        return "lane-probes"
    if path.startswith("util/ad-hoc/2026-10-10_"):
        return "util-2026-10-10-other"
    if path.startswith("util/ad-hoc/"):
        return "util-other"
    if path.startswith("prompts/"):
        return "prompts"
    return "other"


b = collections.defaultdict(list)
for r in rows:
    b[bucket(r[-1])].append((r[0], r[-1]))
for k in sorted(b):
    print(f"\n== {k}: {len(b[k])}  statuses={dict(collections.Counter(s for s, _ in b[k]))}")
    if k not in ("lane-probes", "evidence"):
        for s, path in b[k]:
            print(f"   {s} {path}")
