# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_fbpre_debug_guard.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-11-16 by hand for CodeQL's unused-import, which util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py refuses in a from-import: the archived file's line 10, `from pathlib import Path`, never read, was deleted; nothing else changed.
"""Round 36's brief fork: find which stale phrase the common brief builder's guard trips on, by running the builder's
own steps (imported, not copied) up to its guard and printing each phrase's count in the assembled text. Writes nothing.
Usage, from the worktree root: python3 -B tmp/phase16-round36/orch/fork_briefs/fb_debug_guard.py
"""

import importlib.util

spec = importlib.util.spec_from_file_location("bcb", "tmp/phase16-round36/o/r36_build_common_brief.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
text = m.R34.read_text(encoding="utf-8")
tail = text[text.index("## Sources you may read") :]
for kind, label, sec in m.parse(m.ORCH / "r36_common_tail_src.md"):
    if kind == "RAW":
        tail = tail.replace(sec["old"] + "\n", sec["new"] + "\n")
        continue
    lines = tail.split("\n")
    if kind == "INSERT":
        i = m.find_one(lines, sec["before"], label)
        lines[i:i] = sec["new"].split("\n")
    else:
        i = m.find_one(lines, sec["start"], label)
        j = m.span(lines, i)
        if kind == "ITEM":
            lines[i:j] = sec["new"].split("\n")
        else:
            joined = lines[i] + "".join(" " + ln.strip() for ln in lines[i + 1 : j])
            lines[i:j] = [joined.replace(sec["old"], sec["new"])]
    tail = "\n".join(lines)
for phrase in ("phase16-round35/<your lane>", "worktrees-distributed-giggling-clarke/71f42d9f", "Of this round's session's transcript"):
    n = tail.count(phrase)
    print(n, phrase)
    k = tail.find(phrase)
    if k >= 0:
        print("   ...", tail[max(0, k - 150) : k + 60].replace("\n", " / "))
