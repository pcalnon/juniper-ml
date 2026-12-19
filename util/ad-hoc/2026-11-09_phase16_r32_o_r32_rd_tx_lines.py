# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_rd_tx_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 32 (fork of session 6290230e): print, for chosen line numbers of one session transcript, each record's
type, timestamp and, for an assistant record, the name and the first N characters of each tool_use's command (or its
input's file_path / description), and for a user record the first M characters of each tool_result's text, so that
the run-class dispute of round 32 (Lane 16P-R32A's MAJOR 1 against Lane 16P-R32B's NIT 6) can be settled by the
command text itself. Reads the transcript as a file; writes nothing; prints only what the given lines carry.
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/orch/fork_rd/rd_tx_lines.py <transcript.jsonl> <N> <M> <line> [<line> ...]
A line given as A-B prints every line from A to B.
"""

import json
import sys


def main():
    path, n, m = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    want = set()
    for a in sys.argv[4:]:
        if "-" in a:
            lo, hi = a.split("-")
            want.update(range(int(lo), int(hi) + 1))
        else:
            want.add(int(a))
    with open(path, encoding="utf-8", errors="replace") as fh:
        for no, line in enumerate(fh, 1):
            if no not in want:
                continue
            try:
                j = json.loads(line)
            except ValueError:
                print(f"{no}: (not JSON)")
                continue
            ts = j.get("timestamp", "")
            typ = j.get("type", "")
            msg = j.get("message") or {}
            content = msg.get("content") if isinstance(msg, dict) else None
            print(f"--- line {no} type={typ} ts={ts}")
            if isinstance(content, list):
                for c in content:
                    if not isinstance(c, dict):
                        continue
                    if c.get("type") == "tool_use":
                        inp = c.get("input") or {}
                        cmd = inp.get("command") or inp.get("file_path") or inp.get("description") or ""
                        print(f"  tool_use {c.get('name')}: {str(cmd)[:n]}")
                    elif c.get("type") == "tool_result":
                        cc = c.get("content")
                        if isinstance(cc, list):
                            cc = " ".join(x.get("text", "") for x in cc if isinstance(x, dict))
                        print(f"  tool_result: {str(cc)[:m]}")
                    elif c.get("type") == "text":
                        print(f"  text: {c.get('text', '')[:m]}")
            elif isinstance(content, str):
                print(f"  content: {content[:m]}")


if __name__ == "__main__":
    main()
