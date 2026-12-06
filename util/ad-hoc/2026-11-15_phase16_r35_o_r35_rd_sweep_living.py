# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_rd_sweep_living.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's drafting fork: print the living documents' hits of the named sweep classes from ``fork_rd/sweep_<class>.txt``
(written by ``rd_sweep.py``), each hit as ``<class> <doc>:<lines>: <context>``, its document shortened to a tag (h1025,
LEDGER, PR_DRAFT, ARCHIVE_RUNS, PARENT) and its context cut to the given width, so that a class's hits can be judged
against the drafts in one read. Reads only ``fork_rd/``. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_rd/rd_sweep_living.py <width> <class> [<class> ...]
"""

import sys
from pathlib import Path

D = Path("tmp/phase16-round35/orch/fork_rd")
TAGS = {
    "HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md": "h1025",
    "JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md": "LEDGER",
    "phase16_pr_body_draft.md": "PR_DRAFT",
    "probe_archive_runs.md": "ARCHIVE_RUNS",
    "HANDOFF_2026-10-03_canopy-consolidated.md": "PARENT",
}

width = int(sys.argv[1])
for name in sys.argv[2:]:
    text = (D / f"sweep_{name}.txt").read_text(encoding="utf-8")
    living = text.split("== handoffs:")[0].splitlines()[1:]
    for ln in living:
        if not ln.strip() or ln.startswith("# "):
            continue
        path, _, rest = ln.partition(":")
        tag = TAGS.get(Path(path).name, Path(path).name)
        print(f"{name} {tag}:{rest[:width]}")
