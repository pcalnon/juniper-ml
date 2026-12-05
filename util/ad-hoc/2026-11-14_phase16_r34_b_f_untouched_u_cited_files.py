# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_untouched/u_cited_files.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: tok_rx -> _tok_rx.
"""Lane 16P-R34B, fork "untouched": which juniper-ml files does the artifact's living text name (in backticks), and
which of them has ``main`` changed since the branch's base ``f694a450``?

Reads the extracted living texts (art_1e5a/ and f_untouched/art/), the base tree's path list, main's changed paths
since the base, #2360's squash's paths and the branch's own paths (all written by plain git commands into
f_untouched/out/). For each backticked token that names a path of the base tree (by full path, by a path suffix, or by
basename with an extension), it prints the path, whether main changed it, whether #2360's squash did, whether the
branch itself changes it, and the living-text places (file:line) that name it, with any ``:NNN`` line cites that follow
the token on the same line.

Usage: python3 -B u_cited_files.py > out/cited_files.txt
"""

import re
from pathlib import Path

LANE = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round34/lane16PR34B"
ART = LANE / "art_1e5a"
MY = LANE / "f_untouched" / "art"
OUT = LANE / "f_untouched" / "out"
LEDGER_RANGES = [(335, 347), (4640, 4648), (4856, 4865), (8571, 8584), (9488, 9505), (10613, 10615), (11105, 11112), (11639, 11647), (13369, 14343), (17847, 18289)]
FILES = [("h1025", ART / "h1025.md", None), ("parent", ART / "parent.md", None), ("ledger", ART / "ledger.md", LEDGER_RANGES), ("prbody", ART / "prbody.md", None), ("INDEX", MY / "INDEX.md", None), ("h1021", MY / "h1021.md", None)]


def read_list(name):
    return [ln for ln in (OUT / name).read_text(encoding="utf-8").split("\n") if ln]


def main():
    tree = read_list("tree_f694.txt")
    main_changed = set(read_list("main_changed_since_f694.txt"))
    squash = set(read_list("pr2360_squash_paths.txt"))
    branch = set(read_list("branch_paths.txt"))
    by_base = {}
    for p in tree:
        by_base.setdefault(p.rsplit("/", 1)[-1], []).append(p)
    hits = {}
    _tok_rx = re.compile(r"`([^`\s]+)`((?:[^`\n]{0,3}`?:[0-9][0-9,\-–]*`?)*)")
    for label, path, ranges in FILES:
        lines = path.read_text(encoding="utf-8").split("\n")
        for i, ln in enumerate(lines, 1):
            if ranges and not any(a <= i <= b for a, b in ranges):
                continue
            for m in re.finditer(r"`([^`\n]+)`", ln):
                tok = m.group(1).strip()
                cite = ""
                mm = re.match(r"^(.*?)(:[0-9][0-9\-–,:]*)$", tok)
                if mm:
                    tok, cite = mm.group(1), mm.group(2)
                tok = tok[2:] if tok.startswith("./") else tok
                if not tok or " " in tok:
                    continue
                cands = []
                if tok in tree:
                    cands = [tok]
                elif "/" in tok:
                    cands = [p for p in tree if p.endswith("/" + tok)]
                elif "." in tok and tok in by_base:
                    cands = by_base[tok]
                if not cands or len(cands) > 3:
                    continue
                for p in cands:
                    hits.setdefault(p, []).append(f"{label}:{i}{(' ' + cite) if cite else ''}")
    print(f"named juniper-ml files (base tree paths): {len(hits)}")
    changed = [p for p in sorted(hits) if p in main_changed]
    print(f"of them changed on main since f694a450: {len(changed)}")
    for p in changed:
        flags = ("#2360-squash " if p in squash else "") + ("BRANCH-TOO " if p in branch else "")
        places = hits[p]
        print(f"\n{p}  [{flags.strip()}]  named {len(places)} time(s)")
        print("   " + "; ".join(places[:40]) + (" ..." if len(places) > 40 else ""))
    print("\n-- named and unchanged on main: " + str(len(hits) - len(changed)))


if __name__ == "__main__":
    main()
