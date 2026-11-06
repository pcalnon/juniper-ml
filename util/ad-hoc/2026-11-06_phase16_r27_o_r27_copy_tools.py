# Archived 2026-11-06: Phase 16 review, round 27, The orchestrator of round 27 (its round-27 common brief and lane launches, its report and lane archives with their excludes, its re-derivation of round 27's findings, of the owner's answers in other sessions, of the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, its building of the round-27 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r27_copy_tools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 27 (orchestrator): copy round 26's tools, ``tmp/phase16-round26/o/r26_*.{py,bash}``, to
``tmp/phase16-round27/o/r27_*``, repointing only their paths and file names (``phase16-round26`` to
``phase16-round27``, ``r26_`` to ``r27_``), as round 26's were repointed from round 25's. Round words, labels and the
pass tools' round-specific constants are moved afterwards, by hand, where a tool needs them. Skips round 26's copy
tool, whose round-27 copy is written by hand, and refuses to overwrite a file that already exists. Prints each copy with its substitution counts. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round27/o/r27_copy_tools.py
"""

import shutil
import sys
from pathlib import Path

SRC = Path("tmp/phase16-round26/o")
DST = Path("tmp/phase16-round27/o")
PAIRS = (("phase16-round26", "phase16-round27"), ("r26_", "r27_"))

names = sorted(p for p in SRC.iterdir() if p.name.startswith("r26_") and p.suffix in (".py", ".bash") and p.name != "r26_copy_tools.py")
if not names:
    sys.exit("no round-26 tools found")
for src in names:
    dst = DST / ("r27_" + src.name[len("r26_") :])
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
