# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_rd_tx_cmds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 33 (fork of session 4d06bd18): print one transcript's tool calls in a time window whose command, file path or
description matches an optional pattern: line, time, tool name and the first N characters (default 300), never a whole
record, plus each matching call's result time when the result names an error or a refusal. So that Lane 16P-R33A's
MINOR 1 (which inline commands of session 6290230e made round 32's later kept files) and Lane 16P-R33B's NIT 1 (which
line holds a command's own record) are read at the commands' text. Reads one transcript as a file; writes nothing.
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round33/orch/fork_rd/rd_tx_cmds.py <transcript.jsonl> <start ISO> <end ISO> [regex] [width]
"""

import json
import re
import sys
from pathlib import Path


def main():
    path, start, end = sys.argv[1], sys.argv[2], sys.argv[3]
    rx = re.compile(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] else None
    width = int(sys.argv[5]) if len(sys.argv) > 5 else 300
    with Path(path).open(encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            if '"tool_use"' not in line:
                continue
            try:
                j = json.loads(line)
            except ValueError:
                continue
            ts = j.get("timestamp") or ""
            if not start <= ts <= end:
                continue
            for part in (j.get("message") or {}).get("content") or []:
                if not isinstance(part, dict) or part.get("type") != "tool_use":
                    continue
                inp = part.get("input") or {}
                text = str(inp.get("command") or inp.get("file_path") or inp.get("description") or "")
                if rx and not rx.search(text):
                    continue
                print(f"{n} {ts} {part.get('name')} | {text[:width]!r}")


if __name__ == "__main__":
    main()
