#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11A (replay and re-derivation of round 10's pass, records, probes and docstring change) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p09_cited_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R11A probe 09: which lines of the reaper, the stack and the leg launcher each file of the artifact cites.

Heuristic attribution, read by hand afterwards: within a paragraph (lines up to a blank line or a new bullet), a bare
`:N` or `:N-M` belongs to the last of the three files named before it (by path, or by "the reaper's", "the stack's",
"the launcher's"); a path or role naming any other file ends the attribution. Prints, per artifact file, the set of
cited ranges per script, for Phase 16's part of the ledger (from its heading) and the handoffs and PR body draft whole.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WANT = HERE / "want"
NAMES = [
    ("reaper", re.compile(r"reap_pytest_orphans\.bash|the reaper's|its roots come from")),
    ("stack", re.compile(r"isolated_stack\.bash|the stack's")),
    ("launcher", re.compile(r"2026-09-04_canopy_verify_instance\.bash|the launcher's")),
]
OTHER = re.compile(r"`[\w./-]+\.(?:py|bash|md|yaml|yml|toml|json|js|txt)(?::\d|`)|the README's|canopy's `\.gitignore|this ledger's|the hook's|the checker's")
TOKEN = re.compile(r"(?P<name>reap_pytest_orphans\.bash|the reaper's|isolated_stack\.bash|the stack's|2026-09-04_canopy_verify_instance\.bash|the launcher's)|(?P<other>`[\w./-]+\.(?:py|bash|md|yaml|yml|toml|json|js|txt)(?=[:`])|the README's|canopy's `\.gitignore|this ledger's|the hook's|the checker's)|:(?P<rng>\d{1,4}(?:-\d{1,4})?)(?![\d])")


def which(name):
    for key, rx in NAMES:
        if rx.search(name):
            return key
    return None


def scan(text):
    out = {"reaper": set(), "stack": set(), "launcher": set()}
    cur = None
    for line in text.split("\n"):
        s = line.strip()
        if not s or re.match(r"^(?:[-*]|\d+\.)\s", s) or s.startswith("#"):
            cur = None
        for m in TOKEN.finditer(line):
            if m.group("name"):
                cur = which(m.group("name"))
            elif m.group("other"):
                cur = None
            elif m.group("rng") and cur:
                pre = line[: m.start()]
                if re.search(r"(?:127\.0\.0\.1|localhost|http://[\w.]*)$", pre) or pre.endswith("`") and line[m.end():m.end() + 1] == "`" and re.search(r"(?:port|on|stops the|listener|the) `$", pre[-12:]):
                    continue
                out[cur].add(m.group("rng"))
    return out


def main():
    for f in sorted(WANT.rglob("*.md")):
        text = f.read_text(encoding="utf-8")
        if f.name.startswith("JUNIPER_2026-08-09"):
            i = text.index("## Phase 16 — 2026-10-23")
            text = text[i:]
        res = scan(text)
        print(f"== {f.name[:70]}")
        for k, v in res.items():
            print(f"   {k:8s} {sorted(v, key=lambda r: int(r.split('-')[0]))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
