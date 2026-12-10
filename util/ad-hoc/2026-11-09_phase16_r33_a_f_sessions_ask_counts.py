# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_sessions/ask_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Count the AskUserQuestion calls (``=== `` headers) and questions (``  Q[`` lines) in kept ask-sweep outputs, and list
each call's time, session prefix and line, with its question count and its answer's time; print no question or answer
text (Lane 16P-R33A, sessions fork).

Usage: python3 -B ask_counts.py [--calls] <sweep output> [...]
"""

import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def main():
    show = "--calls" in sys.argv
    for path in [a for a in sys.argv[1:] if a != "--calls"]:
        calls, cur = [], None
        for line in _p16_read(path, encoding="utf-8", errors="replace").split("\n"):
            m = re.match(r"^=== (\S+) session (\S+) .*line (\d+)", line)
            if m:
                cur = {"t": m.group(1), "s": m.group(2), "l": m.group(3), "q": 0, "a": []}
                calls.append(cur)
            elif cur is not None and line.startswith("  Q["):
                cur["q"] += 1
            elif cur is not None:
                ma = re.match(r"^  A \(line (\d+), (\S+)\)", line)
                if ma:
                    cur["a"].append(ma.group(2))
        nq = sum(c["q"] for c in calls)
        print(f"{path.split('/')[-1]}: {len(calls)} calls, {nq} questions")
        if show:
            for c in calls:
                print(f"   {c['t']} {c['s']} line {c['l']}: {c['q']} Q; answers at {','.join(c['a']) or '-'}")


if __name__ == "__main__":
    main()
