# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_rewrap_briefs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rewrap round 34's two lane briefs, as rebuilt for the relaunch, at 118 by the spec builder's rule: each brief's
entry-point paragraph and its Part 2's opening paragraph (continuation indent 0), every numbered item (continuation
indent 3, or 4 from item 10 on) and every sub-bullet of Lane A's items 2 and 8 (indent 3, continuation 5), through
``r34_rewrap_item.py``. Lane A's items 2 and 8 themselves cannot go through the item tool, which would take their
sub-bullets into their paragraphs (it stops only at a list marker no deeper than the item's own), so each one's lines
up to its first sub-bullet are wrapped here by the builder's own ``wrap()`` (continuation indent 3). Lane A has
fourteen items in two parts and Lane B fifteen; an item is found by its number, so no two open alike. Each brief's
title and first paragraph, with its two long paths, are left as written. The relaunch's form, by the fork of session
07e7105d that built the relaunch's briefs: the first launch's is kept as
``tmp/phase16-round34/orch/pre_hand/r34_rewrap_briefs.py.launch1.txt`` (round 33's copied form as
``r34_rewrap_briefs.py.txt`` there). Run from the juniper-ml worktree root, after
``tmp/phase16-round34/orch/fork_relaunch/rl_build_lanes.py``:
    python3 -B tmp/phase16-round34/o/r34_rewrap_briefs.py
"""

import importlib.util
import subprocess  # nosec B404 - runs the round's own tool with fixed argv
import sys
from pathlib import Path

D = "reports/e2e-canopy-2026-09-02/drafts"
TOOL = "tmp/phase16-round34/o/r34_rewrap_item.py"
A = f"{D}/lane16PR34A_phase16_port_brief.md"
B = f"{D}/lane16PR34B_phase16_port_brief.md"
A_HEADS = [
    ("2. **The build, the builder's check, the fill and the template.**", "   - **The builder and its check.**"),
    ("8. **Round 33's spec builder, its test, the fill, the template and the generator.**", "   - **Round 33's fork's drafts and the orchestrator's edits.**"),
]
A_SUBS = [
    "   - **The builder and its check.**",
    "   - **The fork's drafts and the orchestrator's four edits.**",
    "   - **The old texts.**",
    "   - **The fill.**",
    "   - **The windows**",
    "   - **The append and the in-place changes.**",
    "   - **Round 33's fork's drafts and the orchestrator's edits.**",
    "   - **Round 33's fill.**",
    "   - **Round 33's builder and its test.**",
    "   - **Round 33's windows**",
    "   - **Round 33's appends.**",
    "   - **Round 33's in-place changes**",
]
JOBS = [
    (A, "Your entry point is **the two passes no lane has reviewed", "0"),
    (A, "Round 33's pass, its builder, test, fill and build tools", "0"),
    (B, "Your entry point is **what round 34's pre-launch pass now states", "0"),
    (B, "Round 34's first launch was to review these and did not.", "0"),
]
JOBS += [(A, f"{n}. **", "3" if n < 10 else "4") for n in (1, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14)]
JOBS += [(A, p, None) for p in A_SUBS]
JOBS += [(B, f"{n}. **", "3" if n < 10 else "4") for n in range(1, 16)]

for path, prefix, rest in JOBS:
    argv = [sys.executable, "-B", TOOL, path, prefix, "118"] + ([rest] if rest else [])
    r = subprocess.run(argv, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    print(f"{path.rsplit('/', 1)[1][:10]} {prefix[:48]!r}: {(r.stdout or r.stderr).strip()}")
    if r.returncode:
        sys.exit(1)

spec = importlib.util.spec_from_file_location("b34", Path(TOOL).with_name("r34_spec_build.py"))
b34 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b34)
p = Path(A)
for head, first_sub in A_HEADS:
    lines = p.read_text(encoding="utf-8").split("\n")
    starts = [i for i, ln in enumerate(lines) if ln.startswith(head)]
    ends = [i for i, ln in enumerate(lines) if ln.startswith(first_sub)]
    if len(starts) != 1 or len(ends) != 1 or ends[0] <= starts[0]:
        sys.exit(f"Lane A's item or its first sub-bullet not found once: {head[:30]!r}")
    i, j = starts[0], ends[0]
    new = b34.wrap(" ".join(ln.strip() for ln in lines[i:j]), 118, b34.prefix("0"), b34.prefix("3"))
    lines[i:j] = new
    p.write_text("\n".join(lines), encoding="utf-8")
    print(f"lane16PR34 {head[:30]!r}: {j - i} -> {len(new)} lines, widest {max(map(len, new))}")
