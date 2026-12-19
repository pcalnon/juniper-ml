# Archived 2026-10-29: Phase 16 review, round 16, Lane 16P-R16A (replay and re-derivation of round 15's generated pass, records, probes, the CodeQL fixer's empty-except rule and the G5 tool's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p01_sub_word_diff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R16A p01: per-substitution word diff and shape check of round 15's pass.

For each of the pass's 23 (path, old, new): the word-level diff of old -> new; per-line indentation of new vs
old; odd-backtick lines; continuation lines that would open a block; widest line. Usage:
    python3 p01_sub_word_diff.py <pass.py>
"""

import difflib
import importlib.util
import re
import sys

spec = importlib.util.spec_from_file_location("passmod", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

for k, (path, old, new) in enumerate(mod.SUBS):
    short = path.rsplit("/", 1)[-1][:40]
    ow, nw = old.split(), new.split()
    sm = difflib.SequenceMatcher(None, ow, nw, autojunk=False)
    print(f"=== sub {k:2d} {short}  old {old.count(chr(10)) + 1} lines -> new {new.count(chr(10)) + 1} lines")
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        a, b = " ".join(ow[i1:i2]), " ".join(nw[j1:j2])
        if len(b) > 600:
            b = b[:300] + f" ...[{len(b)} chars]... " + b[-200:]
        print(f"   {tag}: [{a}] -> [{b}]")
    oind = sorted({len(l) - len(l.lstrip(" ")) for l in old.split("\n") if l.strip()})
    nind = sorted({len(l) - len(l.lstrip(" ")) for l in new.split("\n") if l.strip()})
    if oind != nind:
        print(f"   INDENT old {oind} new {nind}")
    for n, l in enumerate(new.split("\n")):
        if l.count("`") % 2:
            print(f"   ODD-BACKTICK new line {n}: {l[:100]!r}")
    ol = old.split("\n")
    nl = new.split("\n")
    # list-item openers in old vs new
    pat = re.compile(r"^\s*(?:[-*+] |\d+[.)] |#|\|)")
    print(f"   openers old {sum(bool(pat.match(l)) for l in ol)} new {sum(bool(pat.match(l)) for l in nl)}; widest old {max(map(len, ol))} new {max(map(len, nl))}")
