# Archived 2026-11-04: Phase 16 review, round 26, The orchestrator of round 26 (its round-26 common brief and lane launches, its report and lane archives with their excludes, its re-derivation of round 26's findings, of the owner's answers in other sessions, of the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, its building of the round-26 pass, and its hand archive of the gate scripts) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r26_copy_tools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 26 (orchestrator): copy round 25's tools, ``tmp/phase16-round25/o/r25_*.{py,bash}``, to
``tmp/phase16-round26/o/r26_*``, repointing only their paths and file names (``phase16-round25`` to
``phase16-round26``, ``r25_`` to ``r26_``), as round 25's were repointed from round 24's. Round words, labels and the
pass tools' round-specific constants are moved afterwards, by hand, where a tool needs them. Refuses to overwrite a
file that already exists. Prints each copy with its substitution counts. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round26/o/r26_copy_tools.py
"""

import shutil
import sys
from pathlib import Path

SRC = Path("tmp/phase16-round25/o")
DST = Path("tmp/phase16-round26/o")
PAIRS = (("phase16-round25", "phase16-round26"), ("r25_", "r26_"))

names = sorted(p for p in SRC.iterdir() if p.name.startswith("r25_") and p.suffix in (".py", ".bash"))
if not names:
    sys.exit("no round-25 tools found")
for src in names:
    dst = DST / ("r26_" + src.name[len("r25_") :])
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
