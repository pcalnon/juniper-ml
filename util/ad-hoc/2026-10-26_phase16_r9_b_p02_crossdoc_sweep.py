#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-10-26: Phase 16 review, round 9, Lane 16P-R9B (adversarial on round 8's changes: the guard check, O13 and the /tmp writes, item 35's guards, A9 and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p02_crossdoc_sweep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R9B probe 02: sweep the frozen documents for the statements round 9 asks about.

Reads the extractions of 76d5f2c7 in this lane's scratch (ledger, h1025, parent, r6h, r8h, PR draft, INDEX, h1021)
and prints, per pattern, every matching line number with a short window of the match (no secrets are in these files;
the patterns are statements of the rule, counts and ids). For the ledger, only Phase 16 (from its heading on) is
swept, plus any whole-file count asked for explicitly.
"""
import re
import sys
from pathlib import Path

D = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round9/lane16PR9B"
FILES = {
    "ledger": D / "ledger_76d.md",
    "h1025": D / "h1025_76d.md",
    "parent": D / "parent_76d.md",
    "r6h": D / "r6h_76d.md",
    "r8h": D / "r8h_76d.md",
    "prdraft": D / "prdraft_76d.md",
    "index": D / "index_76d.md",
    "h1021": D / "h1021_76d.md",
}
PATTERNS = {
    "every-reaper-run": r"every reaper run(?! whose)",
    "every-run-reads": r"every run reads",
    "PROTECT-check": r"PROTECT|protected\b",
    "dry-run-only": r"only with `--dry-run`",
    "item-38": r"\bitem 38\b|from 38\b|number(?:s)? (?:its )?new item",
    "F074": r"F-CANOPY-074",
    "triage-86": r"86 ?/ ?6[45] ?/ ?1 ?/ ?2 ?/ ?1[89]",
    "phase17-lands-after": r"Phase 17 lands|lands only after|after this PR merges|after that merge",
    "x-line": r"`x /tmp",
    "restore-pidfiles": r"[Rr]estor\w* the trio's pid|restored pid files|pid file restored",
    "scratchpad": r"scratchpad",
    "four-helpers": r"four gate helpers|four `2026-10-26_phase16_orchestrator",
    "g5-70": r"\b70\b[^0-9]{0,40}(?:probe|rewrit)|rewritten for G5",
    "a_n2_stack": r"a_n2_stack",
    "kill-pattern": r"kills? by pattern",
    "TMPDIR": r"TMPDIR",
    "tmp-writes": r"still write",
}


def phase16_start(lines):
    for i, l in enumerate(lines):
        if l.startswith("## Phase 16 "):
            return i
    return 0


for name, path in FILES.items():
    lines = path.read_text(encoding="utf-8").splitlines()
    start = phase16_start(lines) if name == "ledger" else 0
    print(f"===== {name} ({path.name}) lines={len(lines)} sweep_from={start + 1}")
    for pname, pat in PATTERNS.items():
        rx = re.compile(pat)
        hits = []
        for i in range(start, len(lines)):
            m = rx.search(lines[i])
            if m:
                a = max(0, m.start() - 70)
                b = min(len(lines[i]), m.end() + 70)
                hits.append(f"    {i + 1}: …{lines[i][a:b]}…")
        if hits:
            print(f"  [{pname}] {len(hits)}")
            for h in hits[:14]:
                print(h)
            if len(hits) > 14:
                print(f"    (+{len(hits) - 14} more)")
sys.exit(0)
