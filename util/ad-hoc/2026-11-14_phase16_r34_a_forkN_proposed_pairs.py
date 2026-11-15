#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkN/proposed_pairs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork N (Lane 16P-R34A): check the proposed phrase pairs for round 33's banners against the frozen text.

For each (handoff, old phrase, new phrase): the old phrase must occur exactly once in the banner's joined text at
1e5ac104 (the lane's ref_1e5a/). All pairs of a handoff are then applied, the result wrapped by the archived
round-33 builder's wrap() at 117 with "> " (retried narrower while a continuation line would open a block), and the
line count, widest line, last line and the width used are printed, with the new banner lines written to
forkN/proposed_<key>_banner.txt for reading. Nothing outside forkN/ is written.

usage: proposed_pairs.py <ref root>
"""
import importlib.util
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("b33", here / "tools" / "r33_spec_build.py")
b33 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b33)

D = "prompts/thread-handoff_automated-prompts"
R33RP = "HANDOFF_2026-11-09_canopy-phase16-round33-reports-in-pass-next.md"
R30F = "HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md"
R31F = "HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md"

PAIRS = {
    "r33rp": (R33RP, [
        # F2: the inline-commands list, out of "wrong when written"
        ("(round 33, the class of Lane 16P-R33B's NIT 7, the orchestrator's); and the list of its session's inline commands it names, `tmp/phase16-round33/orch/r33_inline_cmds_6290.md`, last written at 11:15:10Z, names neither that session's command of 11:17:05Z that wrote `r33_new_files_with_handoff.txt` and `r33_marker_paths_handoff.txt` and scanned the 112 new files and this file, nor its memory append of 11:17:14Z (round 33, the class of Lane 16P-R33A's MINOR 1, the orchestrator's). Since then: its one open call",
         "(round 33, the class of Lane 16P-R33B's NIT 7, the orchestrator's). Since then: the list of its session's inline commands it names, `tmp/phase16-round33/orch/r33_inline_cmds_6290.md`, last written at 11:15:10Z, was overtaken by that session's own command of 11:17:05Z, which wrote `r33_new_files_with_handoff.txt` and `r33_marker_paths_handoff.txt` and scanned the 112 new files and this file, and by its memory append of 11:17:14Z, both later than this file and neither in the list (round 33, the class of Lane 16P-R33A's MINOR 1, the orchestrator's; out of what it got wrong when written, round 34); its one open call"),
        # F1 (and F5): main's fifth move, and the bound
        ("and `1710ea90` (juniper-ml#2529, 14:58:55Z), `origin/main` fetched at 11:38:04Z, 11:50:08Z and 14:59:18Z, their actors not read, none sharing a path with the branch and `AGENTS.md`'s count staying 232, so #2360 still owes the 234 it gives;",
         "and `1710ea90` (juniper-ml#2529, 14:58:55Z) by the pass's final re-read, and after it, before the freeze (15:19:43Z), to `f85fbc8b` (juniper-ml#2534, 15:13:37Z), `origin/main` fetched at 11:38:04Z, 11:50:08Z, 14:59:18Z and 15:14:32Z, their actors not read, none of the five sharing a path with the branch and `AGENTS.md`'s count staying 232, so #2360 still owed the 234 it gives (the fifth move, round 34's pre-launch pass's record; round 34);"),
        # F3: the handoff's 42 at about 11:15Z
        ("and its 42 open PRs were 42 at that re-read,",
         "and its 42 open PRs, 43 at its file's time with juniper-ml#2531 (opened at 11:10:24Z, merged at 11:22:25Z), were 42 at that re-read,"),
    ]),
    "r30f": (R30F, [
        ("pulls that O13 keeps open (round 33, Lane 16P-R33B's NIT 7);",
         "pulls that O13 keeps open (round 33, the class of Lane 16P-R33B's NIT 7, the orchestrator's);"),
    ]),
    "r31f": (R31F, [
        ("so #2360 still owes the 234 it gives;", "so #2360 still owed the 234 it gives;"),
    ]),
}


def wrap(text):
    for w in range(117, 106, -1):
        out = b33.wrap(text, w, "> ", "> ")
        if not any(b33.opens(ln[2:], "> ") for ln in out[1:]):
            return w, out
    raise SystemExit("no width")


root = Path(sys.argv[1])
for key, (name, pairs) in PAIRS.items():
    rows = (root / D / name).read_text(encoding="utf-8").split("\n")
    end = 2
    while end < len(rows) and rows[end].startswith(">"):
        end += 1
    text = " ".join(ln[2:].strip() for ln in rows[2:end])
    for old, new in pairs:
        n = text.count(old)
        print(f"{key}: old phrase occurs {n} time(s): {old[:70]!r}…")
        if n == 1:
            text = text.replace(old, new, 1)
    w, out = wrap(text)
    (here / f"proposed_{key}_banner.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"   -> {end - 2} lines now, {len(out)} lines proposed at width {w}, widest {max(map(len, out))}, last {len(out[-1])}")
