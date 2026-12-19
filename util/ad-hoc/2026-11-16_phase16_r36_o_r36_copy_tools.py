# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_copy_tools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36 (orchestrator): copy round 35's tools, ``tmp/phase16-round35/o/r35_*.{py,bash}``, to
``tmp/phase16-round36/o/r36_*``, repointing only their paths and file names (``phase16-round35`` to
``phase16-round36``, ``r35_`` to ``r36_``), as round 35's were repointed from round 34's by its
``r35_copy_tools.py``. Round words, labels and the pass tools' round-specific constants are moved afterwards, by
hand, where a tool needs them; the tools round 35's pass moved (``r35_move_tools.py``'s seven, the banner tool) are
left for round 36's own pass to move.

As round 35's form: ``phase16-round35`` is replaced only where a ``-`` does not follow it, so that a round handoff's
file name (``HANDOFF_…_canopy-phase16-round35-frozen-round36-next.md``) is carried unchanged; every such kept name is
printed, with its tool and line, for a check by eye.

One addition, for the trap the round-36 handoff records ("round 35's copy moved a fill tool's path to a round-35 file
that does not exist, which the tools fork's move caught"): every moved path literal (a run of path characters that
holds ``phase16-round36`` after the copy) is printed once per tool and line with ``NOW`` when it names a file or
directory that exists in round 36's tree at the copy, ``WAS`` when its round-35 counterpart exists, and ``NEITHER``
otherwise, for a check by eye of each one that a tool READS (an output the tool itself writes is expected to be absent).

Skips round 35's copy tool, whose round-36 copy is this file, written by hand by round 36's orchestrator; the
drafting fork's ``r35_rd_*.py`` (its re-derivation of round 35's findings: probes, not tools, as round 35 skipped
round 34's ``r34_rd_*``); the tools fork's ``r35_ft_*.py`` (four probes of round 35's pass); and the briefs' fork's
``r35_fb_cite_check_9645.py`` (a one-off of round 35's rebuild on ``9645cbbc``). Copies the briefs' fork's other
``r35_fb_*.py`` (its rebuild of the lane sources and its helpers, the form of round 36's briefs) and the pre-launch
pass fork's ``r35_fp_extract_tree.py`` (a builder helper). Refuses to overwrite a file that already exists. Prints
each copy with its substitution counts. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_copy_tools.py [--check]
``--check`` prints what would be copied, every kept handoff name and every moved path, and writes nothing.
"""

import re
import shutil
import sys
from pathlib import Path

SRC = Path("tmp/phase16-round35/o")
DST = Path("tmp/phase16-round36/o")
ROUND_PATH = re.compile(r"phase16-round35(?!-)")
KEPT_NAME = re.compile(r"phase16-round35-[A-Za-z0-9-]*")
MOVED_PATH = re.compile(r"[A-Za-z0-9_./{},*@-]*phase16-round36[A-Za-z0-9_./{},*@-]*")
SKIP = {"r35_copy_tools.py", "r35_fb_cite_check_9645.py"}
SKIP_PREFIXES = ("r35_rd_", "r35_ft_")


def state(literal: str) -> str:
    """Say whether a moved path literal names something that exists now, or whose round-35 counterpart exists."""
    path = literal.strip("./") if literal.startswith("./") else literal
    if any(ch in path for ch in "{}*@,"):
        return "PATTERN"
    start = path.find("tmp/phase16-round36")
    if start < 0:
        start = path.find("phase16-round36")
        path = "tmp/" + path[start:]
    else:
        path = path[start:]
    now = Path(path).exists()
    was = Path(path.replace("phase16-round36", "phase16-round35").replace("r36_", "r35_")).exists()
    return "NOW" if now else ("WAS" if was else "NEITHER")


check = "--check" in sys.argv[1:]
names = sorted(p for p in SRC.iterdir() if p.name.startswith("r35_") and p.suffix in (".py", ".bash") and p.name not in SKIP and not p.name.startswith(SKIP_PREFIXES))
if not names:
    sys.exit("no round-35 tools found")
for src in names:
    dst = DST / ("r36_" + src.name[len("r35_") :])
    if dst.exists():
        sys.exit(f"refusing to overwrite {dst}")
    text = src.read_text(encoding="utf-8")
    for n, line in enumerate(text.split("\n"), 1):
        for m in KEPT_NAME.finditer(line):
            print(f"  kept {src.name}:{n}: {m.group(0)}")
    n_path = len(ROUND_PATH.findall(text))
    text = ROUND_PATH.sub("phase16-round36", text)
    n_name = text.count("r35_")
    text = text.replace("r35_", "r36_")
    for n, line in enumerate(text.split("\n"), 1):
        for m in MOVED_PATH.finditer(line):
            print(f"  moved {dst.name}:{n}: {state(m.group(0))} {m.group(0)}")
    if not check:
        dst.write_text(text, encoding="utf-8")
        shutil.copymode(src, dst)
    print(f"{src.name} -> {dst.name}  phase16-round35:{n_path}  r35_:{n_name}")
print(len(names), "would be copied" if check else "copied")
