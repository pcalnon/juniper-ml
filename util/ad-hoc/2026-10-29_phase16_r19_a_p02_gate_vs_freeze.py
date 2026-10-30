# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19A (replay and re-derivation of round 18's generated pass, its template's assembly, records, probes and its two hand edits) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p02_gate_vs_freeze.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 19, lane A, probe 02: compare round 18's width gate's added lines with the freeze's actual added lines.

Inputs: a unified diff (git diff -U0 8471c092 7b300397 -- <the 6 files>) saved to a file, and round 18's
r18_added_lines.txt and r18_added_lines_parent.txt. Prints every added line of the freeze that the gate's files do not
hold (as a multiset), every gate line the freeze does not hold, and, for every added line, its width against its
file's wrap (118; 140 for the parent; 117 for the round-16 handoff's quoted banner; the PR draft has none but 512),
its backtick parity, and whether the gate saw it.

Usage: python3 p02_gate_vs_freeze.py <diff.txt> <r18_added_lines.txt> <r18_added_lines_parent.txt>
"""

import collections
import sys
from pathlib import Path

diff_path, gate_path, gate_parent_path = (Path(x) for x in sys.argv[1:4])
PARENT = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md"
WRAP = {
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md": 118,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md": 118,
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md": 118,
    PARENT: 140,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-29_canopy-phase16-round16-frozen-round17-next.md": 118,
    "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md": 512,
}

added = []  # (path, new_lineno, text)
cur = None
newno = 0
for line in diff_path.read_text(encoding="utf-8").split("\n"):
    if line.startswith("+++ "):
        cur = line[6:] if line.startswith("+++ b/") else None
        continue
    if line.startswith("--- "):
        continue
    if line.startswith("@@ "):
        # @@ -a,b +c,d @@
        plus = line.split(" ")[2]
        c = plus[1:].split(",")[0]
        newno = int(c)
        continue
    if cur and line.startswith("+"):
        added.append((cur, newno, line[1:]))
        newno += 1

gate = collections.Counter(ln[1:] for ln in gate_path.read_text(encoding="utf-8").split("\n") if ln.startswith("+"))
gate_parent = collections.Counter(ln[1:] for ln in gate_parent_path.read_text(encoding="utf-8").split("\n") if ln.startswith("+"))
print(f"freeze added lines: {len(added)}; gate lines: {sum(gate.values())} + parent {sum(gate_parent.values())}")
per_file = collections.Counter(p for p, _, _ in added)
for p, n in per_file.items():
    print(f"  {n:4d} added in {p}")

remaining = gate.copy()
remaining_parent = gate_parent.copy()
unseen = []
for p, n, t in added:
    pool = remaining_parent if p == PARENT else remaining
    if pool[t] > 0:
        pool[t] -= 1
        seen = True
    else:
        seen = False
        unseen.append((p, n, t))
    w = WRAP[p]
    flags = []
    if len(t) > 512:
        flags.append("OVER-512")
    if len(t) > w:
        flags.append(f"OVER-{w}")
    if t.count("`") % 2:
        flags.append("ODD-BACKTICKS")
    if flags:
        print(f"FLAG {p.split('/')[-1][:40]}:{n} ({len(t)}) {' '.join(flags)} gate-saw={seen} :: {t[:90]!r}")
print(f"\nfreeze added lines the gate did not hold: {len(unseen)}")
for p, n, t in unseen:
    print(f"  {p.split('/')[-1][:45]}:{n} ({len(t)}) {t[:150]!r}")
left = [(t, c) for t, c in remaining.items() if c > 0] + [(t, c) for t, c in remaining_parent.items() if c > 0]
print(f"\ngate lines the freeze does not hold: {sum(c for _, c in left)}")
for t, c in left:
    print(f"  x{c} ({len(t)}) {t[:150]!r}")
