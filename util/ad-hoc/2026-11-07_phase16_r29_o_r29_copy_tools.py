# Archived 2026-11-07: Phase 16 review, round 29, The orchestrator of round 29 (its report and lane archives with their excludes, the excluded files' byte comparison, its re-derivation of round 29's findings, of the primaries' reflogs and pulls, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its short-line check, its building of the round-29 pass, and its hand archives of round 28's one-off and of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r29_copy_tools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 29 (orchestrator): copy round 28's tools, ``tmp/phase16-round28/o/r28_*.{py,bash}``, to
``tmp/phase16-round29/o/r29_*``, repointing only their paths and file names (``phase16-round28`` to
``phase16-round29``, ``r28_`` to ``r29_``), as round 28's were repointed from round 27's. Round words, labels and the
pass tools' round-specific constants are moved afterwards, by hand, where a tool needs them. Skips round 28's copy
tool, whose round-29 copy is written by hand, and refuses to overwrite a file that already exists. Prints each copy with its substitution counts. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round29/o/r29_copy_tools.py
"""

import shutil
import sys
from pathlib import Path

SRC = Path("tmp/phase16-round28/o")
DST = Path("tmp/phase16-round29/o")
PAIRS = (("phase16-round28", "phase16-round29"), ("r28_", "r29_"))

names = sorted(p for p in SRC.iterdir() if p.name.startswith("r28_") and p.suffix in (".py", ".bash") and p.name != "r28_copy_tools.py")
if not names:
    sys.exit("no round-27 tools found")
for src in names:
    dst = DST / ("r29_" + src.name[len("r28_") :])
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
