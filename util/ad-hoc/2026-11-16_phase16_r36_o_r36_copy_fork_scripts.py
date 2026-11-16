# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_copy_fork_scripts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36 (orchestrator, session 5c37c94e): copy round 36's forks' own scripts into ``tmp/phase16-round36/o/`` under
round names, so that lane ``o``'s archive takes them with the orchestrator's own, as round 35's ``r35_copy_fork_scripts.py``
did (its copied form, round 35's with its paths moved, is
``tmp/phase16-round36/orch/pre_hand/r36_copy_fork_scripts.py.copied.txt``). For each ``<orch dir>:<prefix>[:<infix>]``
given, every ``<prefix>_*.py`` directly in ``tmp/phase16-round36/orch/<orch dir>/`` is copied, bytes and times kept
(``shutil.copy2``), to ``o/r36_<its name>``, or, given an infix, to ``o/r36_<infix>_<its name after the prefix>``; an
existing target is refused before anything is copied. The infix is new in round 36: the copy tool had already copied
round 35's ``o/r35_fb_*.py`` into ``o/`` as ``r36_fb_*.py``, so round 36's pre-launch fork's two ``fb_*.py`` scripts
(``orch/fork_briefs/fb_cite_check.py`` and ``fb_debug_guard.py``, outside ``o/``: Lane 16P-R36A's MAJOR 1's like) need
other names (``fork_briefs:fb:fbpre`` gives ``o/r36_fbpre_cite_check.py``). Prints one line per file with its sha256
and a total. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_copy_fork_scripts.py fork_briefs:fb:fbpre [fork_rd:rd fork_tools:ft fork_check:fc]
"""

import hashlib
import shutil
import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round36/orch")
O = Path("tmp/phase16-round36/o")


def main():
    plan = []
    for spec in sys.argv[1:]:
        sub, prefix, *infix = spec.split(":")
        for src in sorted((ORCH / sub).glob(f"{prefix}_*.py")):
            name = f"r36_{infix[0]}_{src.name[len(prefix) + 1:]}" if infix else f"r36_{src.name}"
            plan.append((src, O / name))
    clash = [str(t) for _s, t in plan if t.exists()]
    if clash:
        sys.exit(f"refused, targets exist: {clash}")
    for src, target in plan:
        shutil.copy2(src, target)
        print(f"{hashlib.sha256(target.read_bytes()).hexdigest()[:12]}  {src} -> {target}")
    print(f"TOTAL copied {len(plan)}")


if __name__ == "__main__":
    main()
