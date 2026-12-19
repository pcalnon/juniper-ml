# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_rd_tx_result.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 33 (fork of session 4d06bd18): for one transcript and the line of a tool call, print that call's result: the
line and time of the ``tool_result`` record that answers its id, whether it is an error, and the first N characters
(default 300) of its text, never a whole record. So that a command's effect (did a fill run, did the guard refuse it)
is read from its result. Reads one transcript as a file; writes nothing. Usage:
    python3 -B tmp/phase16-round33/orch/fork_rd/rd_tx_result.py <transcript.jsonl> <tool_use line> [width]
"""

import json
import sys
from pathlib import Path


def main():
    path, want = sys.argv[1], int(sys.argv[2])
    width = int(sys.argv[3]) if len(sys.argv) > 3 else 300
    ids = set()
    with Path(path).open(encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            if n == want:
                j = json.loads(line)
                for part in (j.get("message") or {}).get("content") or []:
                    if isinstance(part, dict) and part.get("type") == "tool_use":
                        ids.add(part.get("id"))
                continue
            if n < want or not ids or '"tool_result"' not in line:
                continue
            j = json.loads(line)
            for part in (j.get("message") or {}).get("content") or []:
                if isinstance(part, dict) and part.get("type") == "tool_result" and part.get("tool_use_id") in ids:
                    content = part.get("content")
                    if isinstance(content, list):
                        content = " ".join(str(c.get("text", "")) for c in content if isinstance(c, dict))
                    print(f"result line {n} {j.get('timestamp')} is_error={part.get('is_error')} | {str(content)[:width]!r}")
                    return
    print("no result found")


if __name__ == "__main__":
    main()
