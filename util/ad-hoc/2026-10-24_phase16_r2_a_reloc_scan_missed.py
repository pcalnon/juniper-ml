#!/usr/bin/env python
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'reloc/scan_missed.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A (reloc fork): look for canopy line references in the port source that the relocator's scan cannot see
or parses short: en-dash ranges, references outside backticks, colon-number tokens the BARE pattern rejects."""
import re
import sys
from pathlib import Path

text = Path(sys.argv[1]).read_text(encoding="utf-8")
SPAN = re.compile(r"`([^`]+)`")
NAMED = re.compile(r"([\w./-]+\.(?:py|md|js|yaml|yml|toml|txt|lock|cfg|ini)):(\d+)(?:-(\d+))?")
BARE = re.compile(r"(?<![\w.]):(\d+)(?:-(\d+))?")

print("== backticked spans with a colon-number the relocator patterns do not fully consume ==")
for m in SPAN.finditer(text):
    body = m.group(1)
    if not re.search(r":\d", body):
        continue
    consumed = [(x.start(), x.end()) for x in re.finditer(r"%s|%s" % (NAMED.pattern, BARE.pattern), body)]
    # every ':<digit>' position must lie inside a consumed match; and a range dash variant must not follow
    for c in re.finditer(r":\d+", body):
        inside = any(s <= c.start() < e for s, e in consumed)
        tail = body[c.end():c.end() + 2]
        if not inside or tail[:1] in ("–", "—"):
            line = text.count("\n", 0, m.start()) + 1
            print(f"  line {line}: `{body}` (token {c.group(0)!r}, inside={inside}, tail={tail!r})")

print("== file:line references OUTSIDE backticks ==")
# blank out backticked spans, then search
blanked = SPAN.sub(lambda m: " " * len(m.group(0)), text)
for m in re.finditer(r"[\w./-]+\.(?:py|md|js):\d+(?:[-–]\d+)?", blanked):
    line = text.count("\n", 0, m.start()) + 1
    print(f"  line {line}: {m.group(0)}")
print("== bare :NNN outside backticks (3+ digits) ==")
for m in re.finditer(r"(?<![\w./`]):\d{3,}(?:[-–]\d+)?", blanked):
    line = text.count("\n", 0, m.start()) + 1
    print(f"  line {line}: {m.group(0)}  ...{blanked[max(0, m.start() - 50):m.end() + 20].replace(chr(10), ' ')}")
print("== 'line N' / 'lines N' phrasing ==")
for m in re.finditer(r"\blines? \d{2,}", text):
    line = text.count("\n", 0, m.start()) + 1
    print(f"  line {line}: ...{text[max(0, m.start() - 60):m.end() + 30].replace(chr(10), ' ')}")
