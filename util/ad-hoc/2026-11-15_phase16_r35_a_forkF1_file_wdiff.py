#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF1/file_wdiff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Diff two text files fast: a line diff first, then a word diff inside each changed hunk.

Usage: file_wdiff.py <a> <b> [N=300]
Prints the number of changed hunks, then per hunk its line range in a and each changed word run as [-old-]{+new+}
with 4 words of context (joined with spaces, so a rewrap shows only as moved words), cut to N chars. Masks email
shapes.
"""
import difflib
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")


def main():
    la = _p16_read(sys.argv[1], encoding="utf-8").splitlines()
    lb = _p16_read(sys.argv[2], encoding="utf-8").splitlines()
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 300
    sm = difflib.SequenceMatcher(None, la, lb, autojunk=False)
    hunks = [o for o in sm.get_opcodes() if o[0] != "equal"]
    print(f"{len(hunks)} changed hunks; a {len(la)} lines, b {len(lb)} lines")
    for op, i1, i2, j1, j2 in hunks:
        wa = " ".join(la[i1:i2]).split()
        wb = " ".join(lb[j1:j2]).split()
        ws = difflib.SequenceMatcher(None, wa, wb, autojunk=False)
        runs = []
        for o, a1, a2, b1, b2 in ws.get_opcodes():
            if o == "equal":
                continue
            pre = " ".join(wa[max(0, a1 - 4):a1])
            post = " ".join(wa[a2:a2 + 4])
            runs.append(f"…{pre} [-{' '.join(wa[a1:a2])}-]{{+{' '.join(wb[b1:b2])}+}} {post}…")
        body = " | ".join(runs) if runs else "(whitespace or line breaks only)"
        s = EMAIL.sub("<email>", f"a:{i1 + 1}-{i2} b:{j1 + 1}-{j2}: {body}")
        print(s if len(s) <= n else s[: n - 30] + " … " + s[-27:])


if __name__ == "__main__":
    main()
