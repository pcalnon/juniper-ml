# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_sessions/ask_topics.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""For each AskUserQuestion call block in a kept sweep output, print its time, session prefix and whether its text
contains each of the given keywords (case-insensitive), as booleans only; no question or answer text is printed
(Lane 16P-R33A, sessions fork).

Usage: python3 -B ask_topics.py <sweep output> <keyword> [<keyword> ...]
"""

import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def main():
    path, keys = sys.argv[1], sys.argv[2:]
    blocks, cur = [], None
    for line in _p16_read(path, encoding="utf-8", errors="replace").split("\n"):
        m = re.match(r"^=== (\S+) session (\S+) ", line)
        if m:
            cur = [m.group(1), m.group(2), []]
            blocks.append(cur)
        elif cur is not None:
            cur[2].append(line)
    for t, s, body in blocks:
        text = "\n".join(body).lower()
        flags = " ".join(f"{k}={k.lower() in text}" for k in keys)
        print(f"{t} {s}: {flags}")


if __name__ == "__main__":
    main()
