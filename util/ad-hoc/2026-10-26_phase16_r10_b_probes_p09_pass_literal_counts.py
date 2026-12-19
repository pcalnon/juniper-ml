# Archived 2026-10-26: Phase 16 review, round 10, Lane 16P-R10B (adversarial on round 9's changes: the leg restart, what ends the /tmp writes, the reaper check, the G-TMP landing step and O13) (lane 'b').
# Its own probe, copied from the lane's scratch path 'probes/p09_pass_literal_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-10-26 by hand for CodeQL's empty-except, which util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py has no rule for: line 32's `pass` gained its trailing comment; nothing else changed.
"""Per-file G-TMP literal-line counts for every round pass (Phase 16's and the 2026-10-10 review's) in a `git archive`
tar, with how many of those lines sit inside a triple-quoted string (Lane 16P-R10B, round 10 of Phase 16's review).

Usage: python3 -I p09_pass_literal_counts.py <tar>
The pattern and pragma are re-typed from juniper-ml#2360's util/tmp_path_literal_check.py:98-99 at e331326e.
"""

import io
import re
import sys
import tarfile
import tokenize

PATTERN = re.compile(r"(?<![\w.~$})\]/])/(?:var/|private/)?tmp(?![\w-])")
PRAGMA = "tmp-path-literal: allow"
PASS = re.compile(r"util/ad-hoc/2026-10-\d\d_phase1[26]_ledger_round\d+_corrections\.py$|util/ad-hoc/2026-10-10_.*corrections.*\.py$")


def string_lines(src):
    inside = set()
    try:
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            if tok.type == tokenize.STRING and tok.start[0] != tok.end[0]:
                inside.update(range(tok.start[0], tok.end[0] + 1))
            elif tok.type == tokenize.STRING:
                inside.add(tok.start[0])
    except (tokenize.TokenError, SyntaxError):
        pass  # tokenize stops at a malformed source: keep the string lines found before it
    return inside


def main():
    tot = tot_in = 0
    with tarfile.open(sys.argv[1]) as tf:
        for m in sorted(tf.getmembers(), key=lambda x: x.name):
            if not m.isreg() or not PASS.search(m.name):
                continue
            src = tf.extractfile(m).read().decode("utf-8", "replace")
            lit = [i for i, ln in enumerate(src.split("\n"), 1) if "tmp" in ln and PATTERN.search(ln) and PRAGMA not in ln]
            if not lit:
                continue
            ins = string_lines(src)
            n_in = sum(1 for i in lit if i in ins)
            tot += len(lit)
            tot_in += n_in
            print(f"{len(lit):4d} literal lines ({n_in} inside strings)  {m.name}")
    print(f"total {tot} literal lines in passes, {tot_in} inside strings")


if __name__ == "__main__":
    main()
