# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_ask_options.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Round 26 (orchestrator): print one AskUserQuestion's question text and every option's label and description, by
transcript, line and question header, so that a brief can quote the owner's chosen option as asked. Reads one
transcript as a file; writes nothing.
    python3 -B tmp/phase16-round32/o/r32_ask_options.py <transcript.jsonl> <line> <header>
"""

import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


path, want, header = sys.argv[1], int(sys.argv[2]), sys.argv[3]
for n, line in enumerate(_p16_lines(path, encoding="utf-8"), 1):
    if n != want:
        continue
    rec = json.loads(line)
    for part in rec["message"]["content"]:
        if part.get("type") == "tool_use" and part.get("name") == "AskUserQuestion":
            for q in part["input"]["questions"]:
                if q.get("header") != header:
                    continue
                print("QUESTION:", q["question"])
                for o in q["options"]:
                    print("-", repr(o["label"]), "::", o.get("description", ""))
