# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_copy_tools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 32 (orchestrator): copy round 31's tools, ``tmp/phase16-round31/o/r31_*.{py,bash}``, to
``tmp/phase16-round32/o/r32_*``, repointing only their paths and file names (``phase16-round31`` to
``phase16-round32``, ``r31_`` to ``r32_``), as round 31's were repointed from round 30's. Round words, labels and the
pass tools' round-specific constants are moved afterwards, by hand, where a tool needs them. Skips round 31's copy
tool, whose round-32 copy is written by hand, and the eleven ``r31_rd_*.py`` that round 31's fork wrote to re-derive
round 31's findings (round-31 probes, not tools; edit of 2026-11-08 23:36Z, the handed-over form kept as
``tmp/phase16-round32/orch/r32_copy_tools_as_handed_over.py.txt``), and refuses to overwrite a file that already
exists. Prints each copy with its substitution counts. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/o/r32_copy_tools.py
"""

import shutil
import sys
from pathlib import Path

SRC = Path("tmp/phase16-round31/o")
DST = Path("tmp/phase16-round32/o")
PAIRS = (("phase16-round31", "phase16-round32"), ("r31_", "r32_"))

names = sorted(p for p in SRC.iterdir() if p.name.startswith("r31_") and p.suffix in (".py", ".bash") and p.name != "r31_copy_tools.py" and not p.name.startswith("r31_rd_"))
if not names:
    sys.exit("no round-31 tools found")
for src in names:
    dst = DST / ("r32_" + src.name[len("r31_") :])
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
