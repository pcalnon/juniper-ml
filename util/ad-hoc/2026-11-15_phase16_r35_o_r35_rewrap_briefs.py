# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_rewrap_briefs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rewrap round 35's two lane briefs at 118 by the spec builder's rule: each brief's entry-point paragraph
(continuation indent 0), every numbered item (continuation indent 3, or 4 for item 10) and every sub-bullet of Lane
A's item 2 (indent 3, continuation 5), through ``r35_rewrap_item.py``. Lane A's item 2 itself cannot go through the
item tool, which would take its sub-bullets into its paragraph (it stops only at a list marker no deeper than the
item's own), so its lines up to its first sub-bullet are wrapped here by the builder's own ``wrap()``
(continuation indent 3). Each lane has ten items in one part; an item is found by its number. Each brief's title and
first paragraph, with its two long paths, are left as written. Written whole by the fork of session 71f42d9f that
built round 35's briefs, after round 34's form (the copy tool's copy of it is kept as
``tmp/phase16-round35/orch/pre_hand/r35_rewrap_briefs.py.copied.txt``). Run from the juniper-ml worktree root, after
``r35_build_lanes.py``:
    python3 -B tmp/phase16-round35/o/r35_rewrap_briefs.py
"""

import importlib.util
import subprocess  # nosec B404 - runs the round's own tool with fixed argv
import sys
from pathlib import Path

D = "reports/e2e-canopy-2026-09-02/drafts"
TOOL = "tmp/phase16-round35/o/r35_rewrap_item.py"
A = f"{D}/lane16PR" + "35A_phase16_port_brief.md"
B = f"{D}/lane16PR" + "35B_phase16_port_brief.md"
# Rebuilt on 9645cbbc in round 34's two-part form (the first build's form of this tool is kept in
# tmp/phase16-round35/orch/brief_build1/): Lane A has 18 items, its item 10 (the first build's item 2) holding the
# sub-bullets, now indented 4 under a two-digit item; Lane B has 16; each Part 2 opens with a preface paragraph.
A_HEADS = [("10. **The build, the fill and the template.**", "    - **The fill now reaching the spec's templates.**")]
A_SUBS = [
    "    - **The fill now reaching the spec's templates.**",
    "    - **The move tool's two runs.**",
    "    - **The builder and its test.**",
]
JOBS = [
    (A, "Your entry point is **the two passes no lane has reviewed, each against its sources**", "0"),
    (B, "Your entry point is **what round 35's pre-launch pass and round 34's pass now state", "0"),
    (A, "Round 34's pass, its tools, its probes and its lane `o` are archived", "0"),
    (B, "Judge each change as round 34 made it", "0"),
]
JOBS += [(A, f"{n}. **", "3" if n < 10 else "4") for n in range(1, 19) if n != 10]
JOBS += [(A, p, None) for p in A_SUBS]
JOBS += [(B, f"{n}. **", "3" if n < 10 else "4") for n in range(1, 17)]

for path, prefix, rest in JOBS:
    argv = [sys.executable, "-B", TOOL, path, prefix, "118"] + ([rest] if rest else [])
    r = subprocess.run(argv, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    print(f"{path.rsplit('/', 1)[1][:11]} {prefix[:48]!r}: {(r.stdout or r.stderr).strip()}")
    if r.returncode:
        sys.exit(1)

spec = importlib.util.spec_from_file_location("b35", Path(TOOL).with_name("r35_spec_build.py"))
b35 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b35)
p = Path(A)
for head, first_sub in A_HEADS:
    lines = p.read_text(encoding="utf-8").split("\n")
    starts = [i for i, ln in enumerate(lines) if ln.startswith(head)]
    ends = [i for i, ln in enumerate(lines) if ln.startswith(first_sub)]
    if len(starts) != 1 or len(ends) != 1 or ends[0] <= starts[0]:
        sys.exit(f"Lane A's item or its first sub-bullet not found once: {head[:30]!r}")
    i, j = starts[0], ends[0]
    new = b35.wrap(" ".join(ln.strip() for ln in lines[i:j]), 118, b35.prefix("0"), b35.prefix("4"))
    lines[i:j] = new
    p.write_text("\n".join(lines), encoding="utf-8")
    print(f"lane16PR35A {head[:30]!r}: {j - i} -> {len(new)} lines, widest {max(map(len, new))}")
