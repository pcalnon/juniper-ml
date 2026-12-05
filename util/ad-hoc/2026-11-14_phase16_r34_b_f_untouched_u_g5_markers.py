# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_untouched/u_g5_markers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B, fork "untouched": the probes that carry a G5 marker at 4963cb52 and at 1e5ac104, by round.

Reads ``git grep -n -e 'for gate G5' <commit> -- util/ad-hoc/`` outputs kept in out/ (g5_marker_lines_<c>.txt). A
file counts as REWRITTEN when its line 1 or 2 is a marker line ("# Rewritten ... for gate G5" by the tool, or a hand
edit's marker); any other hit (a pass's substitution string, a tool's own source, a docstring) is listed apart. Prints
the count by round label (the file name's date and ``_rNN_`` part) and by tool/hand, and the round-33 names, to set
against the ledger's Instruments, h1025's G5 paragraph and the PR body draft (123 = the tool's 115 + 8 by hand).

Usage: python3 -B u_g5_markers.py
"""

import re
from collections import Counter, defaultdict
from pathlib import Path

OUT = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round34/lane16PR34B/f_untouched/out"
TOOL = "# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py:"


def label(path):
    name = path.rsplit("/", 1)[-1]
    m = re.match(r"(\d{4}-\d{2}-\d{2})_phase16_r(\d+)_([a-z])_", name)
    if m:
        return f"r{int(m.group(2)):02d} lane {m.group(3)}"
    m = re.match(r"(\d{4}-\d{2}-\d{2})_phase12_", name)
    if m:
        return "2026-10-10 (phase12_*)"
    return "other: " + name[:60]


def read(commit):
    rows = []
    for ln in (OUT / f"g5_marker_lines_{commit}.txt").read_text(encoding="utf-8").split("\n"):
        if not ln:
            continue
        _, path, lineno, text = ln.split(":", 3)
        rows.append((path, int(lineno), text))
    return rows


def main():
    res = {}
    for commit in ("4963", "1e5a"):
        rows = read(commit)
        top = {}
        other = defaultdict(list)
        for path, n, text in rows:
            if n <= 2 and text.lstrip().startswith("#"):
                top[path] = "tool" if text.strip() == TOOL.strip() or text.strip().startswith(TOOL) else "hand"
            else:
                other[path].append(n)
        res[commit] = top
        by = Counter()
        kind = Counter(top.values())
        for p, k in top.items():
            by[(label(p), k)] += 1
        print(f"== {commit}: files with a marker at line 1 or 2: {len(top)}  (tool {kind['tool']}, hand {kind['hand']})")
        for (lab, k), c in sorted(by.items()):
            print(f"   {lab:28s} {k:5s} {c}")
        nontop = sorted(p for p in other if p not in top)
        print(f"   files with the phrase only elsewhere (not rewritten probes): {len(nontop)}")
        for p in nontop:
            print(f"      {p.rsplit('/', 1)[-1]}  lines {other[p][:6]}")
        r33 = sorted(p.rsplit("/", 1)[-1] for p in top if "_r33_" in p)
        print(f"   round 33's marked files ({len(r33)}):")
        for nme in r33:
            print(f"      {top[[p for p in top if p.endswith(nme)][0]]:5s} {nme}")
    print("same set at both commits:", set(res["4963"]) == set(res["1e5a"]), " same kinds:", res["4963"] == res["1e5a"])


if __name__ == "__main__":
    main()
