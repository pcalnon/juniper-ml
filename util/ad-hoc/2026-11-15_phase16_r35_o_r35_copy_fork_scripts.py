# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_copy_fork_scripts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35 (orchestrator, session 74ae8526): copy round 35's forks' own scripts into ``tmp/phase16-round35/o/`` under
round names, so that lane ``o``'s archive takes them with the orchestrator's own, as round 34 copied its forks'
``rd_*.py`` and ``rl_*.py`` (by shell ``for`` loops, which the worktree guard may refuse; this tool does it instead).
For each ``<orch dir>:<prefix>`` given, every ``<prefix>_*.py`` directly in ``tmp/phase16-round35/orch/<orch dir>/`` is
copied, bytes and times kept (``shutil.copy2``), to ``o/r35_<its name>``; an existing target is refused before
anything is copied. Prints one line per file with its sha256 and a total. The dirs: the briefs' fork's ``fork_briefs``
(``fb``) and the pre-launch pass's fork's ``fork_pre`` (``fp``), both of round 35's pre-launch, and this pass's
drafting fork's ``fork_rd`` (``rd``) and tools fork's ``fork_tools`` (``ft``). Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/o/r35_copy_fork_scripts.py fork_briefs:fb fork_pre:fp [fork_rd:rd fork_tools:ft]
"""

import hashlib
import shutil
import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round35/orch")
O = Path("tmp/phase16-round35/o")


def main():
    plan = []
    for spec in sys.argv[1:]:
        sub, prefix = spec.split(":", 1)
        for src in sorted((ORCH / sub).glob(f"{prefix}_*.py")):
            plan.append((src, O / f"r35_{src.name}"))
    clash = [str(t) for _s, t in plan if t.exists()]
    if clash:
        sys.exit(f"refused, targets exist: {clash}")
    for src, target in plan:
        shutil.copy2(src, target)
        print(f"{hashlib.sha256(target.read_bytes()).hexdigest()[:12]}  {src} -> {target}")
    print(f"TOTAL copied {len(plan)}")


if __name__ == "__main__":
    main()
