# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_pre_dryrun_classes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34, pre-launch pass (the orchestrator's fork): class the entries that a ``--update-baseline --dry-run`` of
``main``'s G-TMP checker, run in this worktree against a copy of ``main``'s baseline, says it would change: the
branch's own files (added), and, among the others, those raised, lowered and dropped. h1025's landing step says never
to regenerate the baseline in this worktree and gives those counts as they stood at juniper-ml#2360's old head; this
re-derives them at ``main``. Reads the dry run's kept output and the branch's path list; writes nothing. Usage, from
the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_pre_dryrun_classes.py <dry run output> <branch path list>
"""

import re
import sys
from pathlib import Path


def n(x):
    return int(x) if x.isdigit() else 0


def main():
    rows = []
    for ln in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        m = re.match(r"DRY-RUN (\S+): (\d+|absent|-) -> (\d+|absent|-|removed)", ln)
        if m:
            rows.append(m.groups())
        elif ln.startswith("DRY-RUN") and "would write" not in ln:
            print("unparsed:", ln[:160])
        elif "would write" in ln:
            print(ln[:240])
    branch = set(Path(sys.argv[2]).read_text(encoding="utf-8").split())
    own = [r for r in rows if r[0] in branch]
    other = [r for r in rows if r[0] not in branch]
    raised = [r for r in other if n(r[2]) > n(r[1])]
    lowered = [r for r in other if 0 < n(r[2]) < n(r[1])]
    dropped = [r for r in other if n(r[2]) == 0]
    print(f"entries changed {len(rows)}: the branch's own {len(own)} ({sum(n(r[2]) for r in own)} lines); others raised {len(raised)}, lowered {len(lowered)}, dropped {len(dropped)}")
    for label, group in (("raised", raised), ("lowered", lowered), ("dropped", dropped)):
        for r in group:
            print(f"  {label}: {r[0]} {r[1]} -> {r[2]}")


if __name__ == "__main__":
    main()
