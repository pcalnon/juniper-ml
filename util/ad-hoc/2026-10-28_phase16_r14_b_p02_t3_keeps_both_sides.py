#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14B (adversarial on round 13's changes: the G-TMP step's signed path through a DIRTY #2360, the log copies, the trio's run directory per command and 8211, canopy#776) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p02_t3_keeps_both_sides.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14B probe p02: does commit 3's text keep every change of both sides?

For each of the five files both sides changed since ``ff6cc37d``, take the difflib opcodes of base->side for
#2360 (``pr_``) and ``main`` (``main_``), and check that every inserted or replacing line block of each side
occurs in the final text (``t3_`` for the three conflicted files; for CHANGELOG.md and the cheat sheet the
auto-merged text extracted from merge-tree's result tree, ``mtres_``), in order, as a contiguous block. The
one expected exception is AGENTS.md's suite-count line (227 on #2360's side, 226 on main's, 228 merged).
Also lists every line ``main`` changed in ``ci.yml`` (the Dependabot bumps among them).
"""

import difflib
import sys
from pathlib import Path

MT = Path(__file__).resolve().parent / "mt"


def blocks(a, b):
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    out = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ("insert", "replace"):
            out.append((tag, i1, i2, b[j1:j2]))
        elif tag == "delete":
            out.append((tag, i1, i2, []))
    return out


def contains_block(hay, blk):
    n = len(blk)
    if n == 0:
        return True
    for k in range(len(hay) - n + 1):
        if hay[k : k + n] == blk:
            return True
    return False


def deleted_still_present(base, i1, i2, final, context=2):
    """A deletion is kept if the deleted lines, with their surrounding base context, do not reappear."""
    seq = base[max(0, i1 - context) : min(len(base), i2 + context)]
    return contains_block(final, seq)


def main():
    pairs = {
        "ci.yml": "t3_ci.yml",
        "AGENTS.md": "t3_AGENTS.md",
        "REFERENCE.md": "t3_REFERENCE.md",
        "CHANGELOG.md": "mtres_CHANGELOG.md",
        "DEVELOPER_CHEATSHEET_JUNIPER-ML.md": "mtres_DEVELOPER_CHEATSHEET_JUNIPER-ML.md",
    }
    for name, final_name in pairs.items():
        base = (MT / f"base_{name}").read_text(encoding="utf-8").splitlines()
        final = (MT / final_name).read_text(encoding="utf-8").splitlines()
        for side in ("pr", "main"):
            side_lines = (MT / f"{side}_{name}").read_text(encoding="utf-8").splitlines()
            missing = []
            undeleted = []
            nb = 0
            for tag, i1, i2, blk in blocks(base, side_lines):
                nb += 1
                if tag == "delete":
                    if deleted_still_present(base, i1, i2, final):
                        undeleted.append((i1 + 1, i2))
                    continue
                if not contains_block(final, blk):
                    missing.append((tag, i1 + 1, [x[:90] for x in blk[:3]]))
            print(f"{name} [{side}]: {nb} change blocks; missing in final: {len(missing)}; deletions undone: {len(undeleted)}")
            for m in missing:
                print("   MISSING", m)
            for u in undeleted:
                print("   UNDELETED base lines", u)
    base = (MT / "base_ci.yml").read_text(encoding="utf-8").splitlines()
    main_ = (MT / "main_ci.yml").read_text(encoding="utf-8").splitlines()
    print("main's ci.yml changes since ff6cc37d:")
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=base, b=main_, autojunk=False).get_opcodes():
        if tag != "equal":
            print("  ", tag, f"base {i1 + 1}-{i2}", "->", [x.strip()[:110] for x in main_[j1:j2]][:7])
    return 0


if __name__ == "__main__":
    sys.exit(main())
