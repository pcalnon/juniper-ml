# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_copy_tools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35 (orchestrator): copy round 34's tools, ``tmp/phase16-round34/o/r34_*.{py,bash}``, to
``tmp/phase16-round35/o/r35_*``, repointing only their paths and file names (``phase16-round34`` to
``phase16-round35``, ``r34_`` to ``r35_``), as round 34's were repointed from round 33's by its
``r34_copy_tools.py``. Round words, labels and the pass tools' round-specific constants are moved afterwards, by
hand, where a tool needs them; the tools round 34's pass moved (``r34_move_tools.py``'s six, the banner tool) are left
for round 35's own pass to move.

One change from round 34's form, for the trap h1115's successor records ("the copy tool mangled a handoff name last
time"): ``phase16-round34`` is replaced only where a ``-`` does not follow it, so that a round handoff's file name
(``HANDOFF_…_canopy-phase16-round34-reports-in-pass-next.md``, ``…-round34-prelaunch-frozen-…``) is carried
unchanged; every such kept name is printed, with its tool and line, for a check by eye. Skips round 34's copy tool,
whose round-35 copy is this file, written by hand by session ``71f42d9f`` (round 35's orchestrator), the
``r34_rd_*.py`` that round 34's fork wrote to re-derive round 34's findings and the relaunch fork's
``r34_rl_{mask_email_lines,record_kind,rename_relaunch0}.py`` (round-34 probes, not tools), and copies the relaunch
fork's two builders ``r34_rl_build_{head,lanes}.py``, the form of round 35's briefs. Refuses to overwrite a file that
already exists. Prints each copy with its substitution counts. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/o/r35_copy_tools.py [--check]
``--check`` prints what would be copied, and every kept handoff name, and writes nothing.
"""

import re
import shutil
import sys
from pathlib import Path

SRC = Path("tmp/phase16-round34/o")
DST = Path("tmp/phase16-round35/o")
ROUND_PATH = re.compile(r"phase16-round34(?!-)")
KEPT_NAME = re.compile(r"phase16-round34-[A-Za-z0-9-]*")
SKIP = {"r34_copy_tools.py", "r34_rl_mask_email_lines.py", "r34_rl_record_kind.py", "r34_rl_rename_relaunch0.py"}

check = "--check" in sys.argv[1:]
names = sorted(p for p in SRC.iterdir() if p.name.startswith("r34_") and p.suffix in (".py", ".bash") and p.name not in SKIP and not p.name.startswith("r34_rd_"))
if not names:
    sys.exit("no round-34 tools found")
for src in names:
    dst = DST / ("r35_" + src.name[len("r34_") :])
    if dst.exists():
        sys.exit(f"refusing to overwrite {dst}")
    text = src.read_text(encoding="utf-8")
    for n, line in enumerate(text.split("\n"), 1):
        for m in KEPT_NAME.finditer(line):
            print(f"  kept {src.name}:{n}: {m.group(0)}")
    n_path = len(ROUND_PATH.findall(text))
    text = ROUND_PATH.sub("phase16-round35", text)
    n_name = text.count("r34_")
    text = text.replace("r34_", "r35_")
    if not check:
        dst.write_text(text, encoding="utf-8")
        shutil.copymode(src, dst)
    print(f"{src.name} -> {dst.name}  phase16-round34:{n_path}  r34_:{n_name}")
print(len(names), "would be copied" if check else "copied")
