# Archived 2026-11-08: Phase 16 review, round 30, The orchestrator of round 30 (its report and lane archives with their excludes, the excluded files' byte comparison, its re-derivation of round 30's findings and of which round-29 tools ran, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on with the banner tool's fix, its citation sweep, its short-line check, its building of the round-30 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r30_copy_tools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 30 (orchestrator): copy round 29's tools, ``tmp/phase16-round29/o/r29_*.{py,bash}``, to
``tmp/phase16-round30/o/r30_*``, repointing only their paths and file names (``phase16-round29`` to
``phase16-round30``, ``r29_`` to ``r30_``), as round 29's were repointed from round 28's. Round words, labels and the
pass tools' round-specific constants are moved afterwards, by hand, where a tool needs them. Skips round 29's copy
tool, whose round-30 copy is written by hand, and refuses to overwrite a file that already exists. Prints each copy
with its substitution counts. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round30/o/r30_copy_tools.py
"""

import shutil
import sys
from pathlib import Path

SRC = Path("tmp/phase16-round29/o")
DST = Path("tmp/phase16-round30/o")
PAIRS = (("phase16-round29", "phase16-round30"), ("r29_", "r30_"))

names = sorted(p for p in SRC.iterdir() if p.name.startswith("r29_") and p.suffix in (".py", ".bash") and p.name != "r29_copy_tools.py")
if not names:
    sys.exit("no round-29 tools found")
for src in names:
    dst = DST / ("r30_" + src.name[len("r29_") :])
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
