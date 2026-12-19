#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p05_linebreak_chars.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14A p05: which .py files under c5bb0300's util/ad-hoc/ hold a character ``str.splitlines()`` treats as a
line boundary but Python's tokenizer does not count as a new line (\\x0b, \\x0c, \\x1c, \\x1d, \\x1e, \\x85, \\u2028,
\\u2029), so that the G5 tool's line index ``i`` and ``ast``'s ``lineno`` disagree after it; and, of those, which hold
the G5 needle. Also: does any of them have the two counts disagree at all (len(splitlines) vs the newline count)."""

from pathlib import Path

HERE = Path(__file__).resolve().parent
ADHOC = HERE / "ext" / "c5bb0300" / "util" / "ad-hoc"
EXTRA = ["\x0b", "\x0c", "\x1c", "\x1d", "\x1e", "\x85", " ", " "]
NEEDLE = "/home/" + "pcalnon"


def main():
    files = sorted(ADHOC.glob("*.py"))
    hits = []
    for p in files:
        t = p.read_text(encoding="utf-8", errors="replace")
        found = [repr(c) for c in EXTRA if c in t]
        if found:
            hits.append((p.name, found, NEEDLE in t))
    print(f"{len(files)} .py files; {len(hits)} hold an extra line-boundary character")
    for name, found, needle in hits:
        print(f"  {name}: {found} needle={needle}")


if __name__ == "__main__":
    main()
