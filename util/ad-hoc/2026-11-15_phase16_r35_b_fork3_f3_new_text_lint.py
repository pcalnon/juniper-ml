# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork3/f3_new_text_lint.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F3 of Lane 16P-R35B: lint each of round 34's pass's substitutions (dumped by f3_dump_subs.py) for slips a
correction can introduce: punctuation with no space after it outside code spans, doubled words, a space before a
comma or semicolon, and a change in the balance of parentheses or backticks between the old and the new text. Prints
the substitution, the slip and 60 characters around it; prints no text holding '@'.
Usage: python3 -B f3_new_text_lint.py <subs_dir>
"""

import re
import sys
from pathlib import Path


def split(p):
    t = p.read_text(encoding="utf-8")
    old = t.split("=== OLD\n", 1)[1].split("\n=== NEW\n", 1)[0]
    new = t.split("\n=== NEW\n", 1)[1].rstrip("\n")
    return old, new


def strip_code(s):
    return re.sub(r"`[^`]*`", "`X`", s)


def bal(s):
    s2 = strip_code(s)
    return s2.count("(") - s2.count(")"), s.count("`") % 2


for p in sorted(Path(sys.argv[1]).glob("sub*.txt")):
    old, new = split(p)
    ob, nb = bal(old), bal(new)
    if ob != nb:
        print(f"{p.stem}: balance old {ob} new {nb}")
    # only slips that are in the new text and not in the old
    flat = strip_code(new.replace("\n> ", " ").replace("\n", " "))
    flat_old = strip_code(old.replace("\n> ", " ").replace("\n", " "))
    for pat, label in ((r"[;,][A-Za-z(]", "no space after"), (r" [,;]", "space before"), (r"\b(\w+) \1\b", "doubled word"), (r"\(\s|\s\)", "space inside paren")):
        for m in re.finditer(pat, flat):
            frag = m.group(0)
            if frag in flat_old and flat_old.count(frag) >= flat.count(frag):
                continue
            ctx = flat[max(0, m.start() - 50): m.end() + 30]
            if "@" in ctx:
                ctx = "(context holds @)"
            if label == "doubled word" and m.group(1).isdigit():
                continue
            print(f"{p.stem}: {label} {frag!r}: ...{ctx}...")
