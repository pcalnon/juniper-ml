#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF1/value_vs_file.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 3 open() closed.
"""Compare one key's value in a JSON values file with a text file (e.g. a fork's draft of that value).

Usage: value_vs_file.py <values.json> <KEY> <draft.txt> [<other values.json>]
Prints whether the value equals the draft exactly or after whitespace normalisation, and a word diff otherwise.
With a second values file, also word-diffs the KEY's value in it against the first's. Masks email shapes.
"""
import difflib
import json
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")


def wdiff(a, b):
    wa, wb = a.split(), b.split()
    out = []
    for o, a1, a2, b1, b2 in difflib.SequenceMatcher(None, wa, wb, autojunk=False).get_opcodes():
        if o != "equal":
            out.append(f"…{' '.join(wa[max(0, a1 - 4):a1])} [-{' '.join(wa[a1:a2])}-]{{+{' '.join(wb[b1:b2])}+}} {' '.join(wa[a2:a2 + 3])}…")
    return EMAIL.sub("<email>", " | ".join(out)) or "(no word change)"


def main():
    v = json.loads(_p16_read(sys.argv[1], encoding="utf-8"))[sys.argv[2]]
    d = _p16_read(sys.argv[3], encoding="utf-8")
    print(f"value {len(v)} chars, draft {len(d)} chars; exact {v == d}; normalised {' '.join(v.split()) == ' '.join(d.split())}")
    if " ".join(v.split()) != " ".join(d.split()):
        print("draft -> value: " + wdiff(d, v))
    if len(sys.argv) > 4:
        w = json.loads(_p16_read(sys.argv[4], encoding="utf-8"))[sys.argv[2]]
        print(f"{sys.argv[4].rsplit('/', 1)[-1]} -> {sys.argv[1].rsplit('/', 1)[-1]}: " + wdiff(w, v))


if __name__ == "__main__":
    main()
