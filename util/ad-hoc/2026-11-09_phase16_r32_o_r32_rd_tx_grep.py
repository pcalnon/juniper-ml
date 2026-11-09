# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_rd_tx_grep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 32 (fork of session 6290230e): list the tool_use records of one transcript whose input (a Bash command, or a
Write/Edit file_path) contains a given substring, each with its line, its timestamp (or the next record's, marked
``~``), the tool's name and the first N characters of the command or path, so that a run or a file's writing can be
dated by its own tool call. Reads the transcript as a file; writes nothing. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/orch/fork_rd/rd_tx_grep.py <transcript.jsonl> <substring> <N>
"""

import json
import sys


def main():
    path, sub, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
    rows = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for no, line in enumerate(fh, 1):
            try:
                rows.append((no, json.loads(line)))
            except ValueError:
                rows.append((no, {}))
    for i, (no, rec) in enumerate(rows):
        msg = rec.get("message")
        content = msg.get("content") if isinstance(msg, dict) else None
        if not isinstance(content, list):
            continue
        for c in content:
            if not isinstance(c, dict) or c.get("type") != "tool_use":
                continue
            inp = c.get("input") or {}
            text = inp.get("command") or inp.get("file_path") or ""
            if sub not in str(text):
                continue
            ts = rec.get("timestamp")
            if not ts:
                for _, nxt in rows[i + 1:i + 6]:
                    if nxt.get("timestamp"):
                        ts = "~" + nxt["timestamp"]
                        break
            print(f"{no} {ts} {c.get('name')}: {str(text)[:n]}")


if __name__ == "__main__":
    main()
