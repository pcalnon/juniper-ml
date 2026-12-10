# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_copy_tools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 33 (orchestrator): copy round 32's tools, ``tmp/phase16-round32/o/r32_*.{py,bash}``, to
``tmp/phase16-round33/o/r33_*``, repointing only their paths and file names (``phase16-round32`` to
``phase16-round33``, ``r32_`` to ``r33_``), as round 32's were repointed from round 31's. Round words, labels and the
pass tools' round-specific constants are moved afterwards, by hand, where a tool needs them. Skips round 32's copy
tool, whose round-33 copy is this file, written by hand by the session that froze round 32 (6290230e), and the
``r32_rd_*.py`` that round 32's fork wrote to re-derive round 32's findings (round-32 probes, not tools), and refuses
to overwrite a file that already exists. Prints each copy with its substitution counts. Run from the juniper-ml
worktree root:
    python3 -B tmp/phase16-round33/o/r33_copy_tools.py
"""

import shutil
import sys
from pathlib import Path

SRC = Path("tmp/phase16-round32/o")
DST = Path("tmp/phase16-round33/o")
PAIRS = (("phase16-round32", "phase16-round33"), ("r32_", "r33_"))

names = sorted(p for p in SRC.iterdir() if p.name.startswith("r32_") and p.suffix in (".py", ".bash") and p.name != "r32_copy_tools.py" and not p.name.startswith("r32_rd_"))
if not names:
    sys.exit("no round-32 tools found")
for src in names:
    dst = DST / ("r33_" + src.name[len("r32_") :])
    if dst.exists():
        sys.exit(f"refusing to overwrite {dst}")
    text = src.read_text(encoding="utf-8")
    counts = []
    for old, new in PAIRS:
        counts.append(text.count(old))
        text = text.replace(old, new)
    dst.write_text(text, encoding="utf-8")
    shutil.copymode(src, dst)
    print(f"{src.name} -> {dst.name}  " + "  ".join(f"{o}:{c}" for (o, _), c in zip(PAIRS, counts)))
print(len(names), "copied")
