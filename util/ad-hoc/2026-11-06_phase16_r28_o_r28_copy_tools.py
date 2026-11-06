# Archived 2026-11-06: Phase 16 review, round 28, The orchestrator of round 28 (its round-28 common brief and lane launches, its report and lane archives with their excludes, its re-derivation of round 28's findings, of other sessions' transcripts, of the primaries' reflogs and pulls, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, its building of the round-28 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r28_copy_tools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 28 (orchestrator): copy round 27's tools, ``tmp/phase16-round27/o/r27_*.{py,bash}``, to
``tmp/phase16-round28/o/r28_*``, repointing only their paths and file names (``phase16-round27`` to
``phase16-round28``, ``r27_`` to ``r28_``), as round 27's were repointed from round 26's. Round words, labels and the
pass tools' round-specific constants are moved afterwards, by hand, where a tool needs them. Skips round 27's copy
tool, whose round-28 copy is written by hand, and refuses to overwrite a file that already exists. Prints each copy with its substitution counts. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round28/o/r28_copy_tools.py
"""

import shutil
import sys
from pathlib import Path

SRC = Path("tmp/phase16-round27/o")
DST = Path("tmp/phase16-round28/o")
PAIRS = (("phase16-round27", "phase16-round28"), ("r27_", "r28_"))

names = sorted(p for p in SRC.iterdir() if p.name.startswith("r27_") and p.suffix in (".py", ".bash") and p.name != "r27_copy_tools.py")
if not names:
    sys.exit("no round-27 tools found")
for src in names:
    dst = DST / ("r28_" + src.name[len("r27_") :])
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
