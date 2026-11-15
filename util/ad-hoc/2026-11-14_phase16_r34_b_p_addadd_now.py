#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p_addadd_now.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: at_base -> _at_base.
"""Lane 16P-R34B probe: the relaunch handoff as an add/add, against `main` as it stands (bannered since juniper-ml#2553).

Usage (from the lane's scratch directory): python3 p_addadd_now.py <objects dir of the juniper-ml repository> <work dir>

In the scratch bare repository of p_mergetree_real.py (objects borrowed read-only through `alternates`; trees built with
a private index; no ref made; nothing written in juniper-ml), builds the branch's tree (`1e5ac104`) plus the handoff as
(a) `main`'s bannered blob, the same bytes, and (b) `main`'s earlier unbannered blob (`fd6102c3`'s), and merges each with
`origin/main`'s tree over `f694a450`, as `update-branch` would after the landing's push.
"""
from __future__ import annotations

import os
import subprocess  # nosec B404 - git plumbing in a scratch repository
import sys
from pathlib import Path

PATH = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-12_canopy-phase16-round33-frozen-round34-relaunch-next.md"
MAIN = "f9582a749d190a3242aae9cb16c521199bd53013"


def main() -> int:
    objects, work = sys.argv[1:3]
    work = Path(work).resolve()
    gitdir = work / "mt.git"
    if not gitdir.exists():
        work.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "init", "--bare", "--quiet", str(gitdir)], check=True)  # nosec B603 B607
        (gitdir / "objects" / "info").mkdir(parents=True, exist_ok=True)
        (gitdir / "objects" / "info" / "alternates").write_text(str(Path(objects).resolve()) + "\n", encoding="utf-8")
    env = dict(os.environ)
    index = work / "private_index_addadd"
    env["GIT_INDEX_FILE"] = str(index)

    def git(*args: str) -> tuple[int, str]:
        r = subprocess.run(["git", f"--git-dir={gitdir}", *args], capture_output=True, text=True, check=False, env=env)  # nosec B603 B607
        return r.returncode, r.stdout.strip()

    _c, bannered = git("rev-parse", f"{MAIN}:{PATH}")
    _c, plain = git("rev-parse", f"fd6102c3:{PATH}")
    _c, _at_base = git("cat-file", "-e", f"f694a450:{PATH}")
    print(f"main's blob now {bannered[:8]}; at fd6102c3 {plain[:8]}; the base holds the path: {_c == 0}")
    for label, blob in (("the same bytes as main's (bannered)", bannered), ("the unbannered bytes", plain)):
        if index.exists():
            index.unlink()
        git("read-tree", "1e5ac104")
        git("update-index", "--add", "--cacheinfo", f"100644,{blob},{PATH}")
        _c, tree = git("write-tree")
        code, out = git("merge-tree", "--write-tree", "--name-only", "--merge-base=f694a450", tree, f"{MAIN}^{{tree}}")
        lines = out.splitlines()
        print(f"branch + handoff as {label}: merge-tree exit {code}; {[ln for ln in lines[1:] if ln.startswith('CONFLICT')]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
