#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p15_three_commit_sim.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14A p15: simulate h1025's three-commit path for #2360 on its three conflicted files, with GNU diff3
(no git objects written): commit 1 puts the merge base ff6cc37d's text back in each region where #2360's head
96c54b9f, the base and main all differ (diff3's '====' regions); then a 3-way merge of that with main (base ff6cc37d)
must be clean, which is what ``update-branch`` needs. Run for main at c77b7be5 and at 9b1f4db7. Also reports which of
#2360's two new suites the intermediate head's ci.yml still invokes, and AGENTS.md's suite count there.
Inputs are gitobj/{ci_*.yml,agents_*.md,ref_*.md} (git show outputs)."""

import re
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
G = HERE / "gitobj"
FILES = {"ci.yml": "ci_{}.yml", "AGENTS.md": "agents_{}.md", "REFERENCE.md": "ref_{}.md"}
REGION = re.compile(r"^(\d):(\d+)(?:,(\d+))?([acd])$")


def regions(ours, base, theirs):
    out = subprocess.run(["diff3", str(ours), str(base), str(theirs)], capture_output=True, text=True).stdout.splitlines()
    res, cur = [], None
    for ln in out:
        if ln.startswith("===="):
            cur = {"kind": ln[4:] or "all"}
            res.append(cur)
            continue
        m = REGION.match(ln)
        if m and cur is not None:
            f, a, b, op = int(m.group(1)), int(m.group(2)), m.group(3), m.group(4)
            b = int(b) if b else a
            cur[f] = (a, b, op)
    return res


def lines_of(path):
    return path.read_text(encoding="utf-8").splitlines(keepends=True)


def span(a, b, op):
    # diff3 gives "a" (append after line a) with no lines, else the range a..b inclusive.
    return (a, a - 1) if op == "a" else (a, b)


def main():
    tmp = Path(tempfile.mkdtemp(prefix="p15_", dir=HERE))
    for main_rev in ("c77b", "9b1f"):
        print(f"== main at {main_rev}")
        for name, pat in FILES.items():
            ours, base, theirs = (G / pat.format(k) for k in ("96c5", "ff6c", main_rev))
            regs = [r for r in regions(ours, base, theirs) if r["kind"] == "all"]
            o, bs = lines_of(ours), lines_of(base)
            # Replace from the bottom so earlier line numbers stay valid.
            for r in sorted(regs, key=lambda r: -r[1][0]):
                oa, ob = span(*r[1])
                ba, bb = span(*r[2])
                o[oa - 1:ob] = bs[ba - 1:bb]
            x = tmp / f"x_{main_rev}_{name}"
            x.write_text("".join(o), encoding="utf-8")
            merged = subprocess.run(["diff3", "-m", str(x), str(base), str(theirs)], capture_output=True, text=True)
            print(f"  {name}: conflict regions {len(regs)}; after commit 1, merge with main: {'clean' if merged.returncode == 0 else 'CONFLICTS'} (diff3 rc {merged.returncode})")
            text = x.read_text(encoding="utf-8")
            if name == "ci.yml":
                for s in ("tests/test_juniper_repo_tmp.py", "tests/test_tmp_path_literal_check.py"):
                    print(f"    intermediate head's ci.yml invokes {s}: {('-m unittest -v ' + s) in text}")
            if name == "AGENTS.md":
                m = re.search(r"full ordered list of (\d+)", text)
                print(f"    intermediate head's AGENTS.md count: {m.group(1) if m else None}")
    print("scratch:", tmp)


if __name__ == "__main__":
    main()
