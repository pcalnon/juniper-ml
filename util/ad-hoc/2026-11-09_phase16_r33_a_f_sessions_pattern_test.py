# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_sessions/pattern_test.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Apply round 31's ``r31_tools_run.py`` pattern (no word boundary before ``bash``) and the fork's recount pattern
(``rd_tools_run_fixed.py``, with one) to the permitted tool_use commands of session 4f56e8ee's transcript and its
fork's, read from this fork's ``cmds_4f56*.txt`` (printed by ``tool_cmds_at.py``), and print each line's matches
(Lane 16P-R33A, sessions fork).

Usage: python3 -B pattern_test.py cmds_4f56.txt cmds_4f56_fork.txt
"""

import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


OLD = re.compile(r"(?:python3?(?: -B| -I)*|bash) +(?:\S*/)?tmp/phase16-round31/o/(r31_[A-Za-z0-9_]+\.(?:py|bash))")
NEW = re.compile(r"(?:^|[\s;&|(])(?:python3?(?: -B| -I)*|bash) +(?:\S*/)?tmp/phase16-round31/o/(r31_[A-Za-z0-9_]+\.(?:py|bash))")


def main():
    for path in sys.argv[1:]:
        line = None
        for raw in _p16_read(path, encoding="utf-8").split("\n"):
            m = re.match(r"^== line (\d+) (\S+)", raw)
            if m:
                line = f"{path.split('/')[-1]}:{m.group(1)} {m.group(2)}"
                continue
            if raw.startswith("   command="):
                cmd = raw[len("   command="):]
                old = OLD.findall(cmd)
                new = NEW.findall(cmd)
                print(f"{line}\n   r31 pattern : {old}\n   boundary    : {new}")


if __name__ == "__main__":
    main()
