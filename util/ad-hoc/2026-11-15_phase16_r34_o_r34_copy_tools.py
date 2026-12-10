# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_copy_tools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34 (orchestrator): copy round 33's tools, ``tmp/phase16-round33/o/r33_*.{py,bash}``, to
``tmp/phase16-round34/o/r34_*``, repointing only their paths and file names (``phase16-round33`` to
``phase16-round34``, ``r33_`` to ``r34_``), as round 33's were repointed from round 32's. Round words, labels and the
pass tools' round-specific constants are moved afterwards, by hand, where a tool needs them. Skips round 33's copy
tool, whose round-34 copy is this file, written by hand by the session that froze round 33 (4d06bd18), and the
``r33_rd_*.py`` that round 33's fork wrote to re-derive round 33's findings (round-33 probes, not tools), and refuses
to overwrite a file that already exists. Prints each copy with its substitution counts. Run from the juniper-ml
worktree root:
    python3 -B tmp/phase16-round34/o/r34_copy_tools.py
"""

import shutil
import sys
from pathlib import Path

SRC = Path("tmp/phase16-round33/o")
DST = Path("tmp/phase16-round34/o")
PAIRS = (("phase16-round33", "phase16-round34"), ("r33_", "r34_"))

names = sorted(p for p in SRC.iterdir() if p.name.startswith("r33_") and p.suffix in (".py", ".bash") and p.name != "r33_copy_tools.py" and not p.name.startswith("r33_rd_"))
if not names:
    sys.exit("no round-33 tools found")
for src in names:
    dst = DST / ("r34_" + src.name[len("r33_") :])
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
