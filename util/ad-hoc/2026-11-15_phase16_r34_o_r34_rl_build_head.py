# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_rl_build_head.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34's relaunch (fork of session 07e7105d, phase 3): write the common brief's head source for the relaunch,
``tmp/phase16-round34/orch/r34_common_head.md``, from this directory's ``rl_head_new.md`` and the first launch's head
as kept in ``tmp/phase16-round34/launch1_ratelimited/brief_sources/r34_common_head.md``.

``rl_head_new.md`` holds the new head, each list item on one line, with a line ``%%KEEP n%%`` wherever line ``n`` of
the first launch's head is carried over. Lines 13, 14 and 17 are carried byte for byte ("What rounds 1 to 33 found",
the "What round 33 changed" line, and where round 33's sources are). Lines 15 and 16 (round 33's pass, and what lies
outside it) are carried with one exact replacement each, which must match once: in 15, the words that made session
``4d06bd18`` "this round's session"; in 16, the command for the freeze message, which printed a commit header. Nothing
else of those two lines is changed, so that round 33's block is the first launch's but for these. Refuses to write
if a replacement does not match once or a ``%%`` is left. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/orch/fork_relaunch/rl_build_head.py
"""

import sys
from pathlib import Path

R = Path("tmp/phase16-round34")
OLD = (R / "launch1_ratelimited/brief_sources/r34_common_head.md").read_text(encoding="utf-8").split("\n")
NEW = (R / "orch/fork_relaunch/rl_head_new.md").read_text(encoding="utf-8").split("\n")
OUT = R / "orch/r34_common_head.md"
REPL = {
    15: (
        "line 418 of this round's session's transcript",
        "line 418 of session `4d06bd18`'s transcript",
    ),
    16: (
        "The freeze message (`git log -1 4963cb52`) lists the gates.",
        "The freeze message lists the gates (`git log -1 --format=%B 4963cb52`, redirected to a scratch file and printed without the lines that hold `@`: it ends in attribution trailers).",
    ),
}
KEPT = {13, 14, 15, 16, 17}
seen = set()
out = []
for ln in NEW:
    if ln.startswith("%%KEEP ") and ln.endswith("%%"):
        n = int(ln[7:-2])
        if n not in KEPT or n in seen:
            sys.exit(f"unexpected or repeated KEEP {n}")
        seen.add(n)
        text = OLD[n - 1]
        if n in REPL:
            old, new = REPL[n]
            if text.count(old) != 1:
                sys.exit(f"line {n}: the old phrase occurs {text.count(old)} times")
            text = text.replace(old, new)
        out.append(text)
    else:
        out.append(ln)
if seen != KEPT:
    sys.exit(f"KEEP lines missing: {sorted(KEPT - seen)}")
text = "\n".join(out)
if "%%" in text.replace("--format=%B", ""):
    sys.exit("a %% marker is left")
if "this round's session" in text:
    sys.exit("the head still calls a session 'this round's session'")
OUT.write_text(text, encoding="utf-8")
print(f"wrote {OUT}: {len(out) - 1} lines, {len(text.encode('utf-8'))} bytes; kept lines {sorted(seen)}; replaced in {sorted(REPL)}")
