# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_rd_tx_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 33 (fork of session 4d06bd18): for one transcript and a line range, print each record's line, type, timestamp
and, for message records, the part types it holds (``tool_use`` with its tool name, ``tool_result``, ``text``), never
any text, so that the order in which records were written can be read beside their timestamps: Lane 16P-R33B's MINOR 2
(why two ask-sweep runs missed a call made before them) and its NIT 1 (which record holds a command). Reads one
transcript as a file; writes nothing. Usage:
    python3 -B tmp/phase16-round33/orch/fork_rd/rd_tx_lines.py <transcript.jsonl> <first> <last>
"""

import json
import sys
from pathlib import Path


def main():
    path, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    with Path(path).open(encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            if n < a:
                continue
            if n > b:
                break
            try:
                j = json.loads(line)
            except ValueError:
                print(f"{n} (not JSON)")
                continue
            parts = []
            c = (j.get("message") or {}).get("content")
            if isinstance(c, list):
                for p in c:
                    if isinstance(p, dict):
                        parts.append(p.get("type") + (f":{p.get('name')}" if p.get("type") == "tool_use" else ""))
            elif isinstance(c, str):
                parts.append(f"string({len(c)})")
            extra = j.get("operation") or (j.get("attachment") or {}).get("type") or ""
            print(f"{n} {j.get('type')} {j.get('timestamp')} {extra} {parts}")


if __name__ == "__main__":
    main()
