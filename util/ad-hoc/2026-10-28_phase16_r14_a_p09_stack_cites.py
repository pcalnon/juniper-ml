#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p09_stack_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14A p09: which lines of util/isolated_stack.bash below :361 does each of round 13's seven files cite at
c5bb0300 (ext/c5bb0300), and which of those does the ledger's line pin (its "juniper-ml's own lines" bullet) name?

A citation is attributed to the stack when it is ``util/isolated_stack.bash:N[-M]``, or a bare backticked ``:N[-M]``
in the same paragraph (a run of non-blank lines) after a mention of ``isolated_stack.bash`` or of the stack's
``--down``/``--up``, and before any other file is named with a line suffix. Heuristic, so every hit is printed with its
line for reading; the pin's own bullet is left out of the census."""

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE / "ext" / "c5bb0300"
FILES = {
    "ledger": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "h1025": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "parent": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md",
}
CITE = re.compile(r"`(?:util/isolated_stack\.bash)?:(\d+)(?:-(\d+))?`")
OTHER = re.compile(r"`[\w./-]+\.(?:bash|py|md|yml|toml|json)(?::\d+(?:-\d+)?)?`")
STACK = re.compile(r"isolated_stack\.bash|stack's `--down`|`--down`|`--up`")
PIN_OPEN = "**juniper-ml's own lines** are `f694a450`'s"


def paragraphs(text):
    para, start = [], 0
    for i, line in enumerate(text.splitlines(), 1):
        if line.strip():
            if not para:
                start = i
            para.append(line)
        elif para:
            yield start, para
            para = []
    if para:
        yield start, para


def main():
    for key, rel in FILES.items():
        text = (ROOT / rel).read_text(encoding="utf-8")
        found = {}
        for start, para in paragraphs(text):
            joined = "\n".join(para)
            if "isolated_stack.bash" not in joined or PIN_OPEN in joined:
                continue
            active = False
            for off, line in enumerate(para):
                # Walk tokens in order: a stack mention switches attribution on, another file's name switches it off.
                for m in re.finditer(r"isolated_stack\.bash(?::\d+(?:-\d+)?)?|`[\w./-]+\.(?:bash|py|md|yml|toml|json)(?::\d+(?:-\d+)?)?`|`:\d+(?:-\d+)?`", line):
                    tok = m.group(0)
                    if tok.startswith("isolated_stack.bash"):
                        active = True
                        mm = re.search(r":(\d+)(?:-(\d+))?", tok)
                        if mm:
                            lo = int(mm.group(1))
                            found.setdefault((lo, int(mm.group(2) or lo)), []).append(start + off)
                        continue
                    if tok.startswith("`:"):
                        if active:
                            mm = re.match(r"`:(\d+)(?:-(\d+))?`", tok)
                            lo = int(mm.group(1))
                            found.setdefault((lo, int(mm.group(2) or lo)), []).append(start + off)
                        continue
                    active = "isolated_stack" in tok
        below = sorted(k for k in found if k[0] < 361)
        print(f"== {key}: {len(found)} distinct stack ranges cited; below :361: " + ", ".join(f":{a}" + (f"-{b}" if b != a else "") + f" (lines {sorted(set(found[(a, b)]))[:6]})" for a, b in below))


if __name__ == "__main__":
    main()
