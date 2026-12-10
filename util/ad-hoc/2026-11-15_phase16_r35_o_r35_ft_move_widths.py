# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_ft_move_widths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Tools fork of session 74ae8526 (round 35's pass): apply ``o/r35_move_tools.py``'s MOVES in memory to the six tools
as they stand in ``tmp/phase16-round35/o/`` (or, with ``--from-pre-move``, to their copies in ``orch/pre_move/``), and
print, for each tool, every line of the moved text that the original does not hold (a new or changed line) and that
is wider than 118 characters, then each tool's count of new lines and the widest. Writes nothing. Usage, from the
juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_tools/ft_move_widths.py [--from-pre-move]
"""

import importlib.util
import sys
from pathlib import Path

O = Path("tmp/phase16-round35/o")
PRE = Path("tmp/phase16-round35/orch/pre_move")
spec = importlib.util.spec_from_file_location("mv35", O / "r35_move_tools.py")
mv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mv)

src = PRE if "--from-pre-move" in sys.argv[1:] else O
texts = {}
for name, _old, _new in mv.MOVES:
    texts.setdefault(name, (src / name).read_text(encoding="utf-8"))
orig = dict(texts)
for k, (name, old, new) in enumerate(mv.MOVES):
    n = texts[name].count(old)
    if n != 1:
        sys.exit(f"move {k} ({name}): old text occurs {n} times")
    texts[name] = texts[name].replace(old, new, 1)
for name, text in texts.items():
    before = set(orig[name].splitlines())
    new = [(i + 1, ln) for i, ln in enumerate(text.splitlines()) if ln not in before]
    wide = [(i, len(ln)) for i, ln in new if len(ln) > 118]
    for i, w in wide:
        print(f"WIDE  {name}:{i}: {w}")
    print(f"{name}: {len(new)} new lines, widest {max((len(ln) for _i, ln in new), default=0)}, over 118: {len(wide)}")
