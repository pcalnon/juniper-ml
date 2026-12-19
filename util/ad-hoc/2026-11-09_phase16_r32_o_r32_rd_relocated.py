# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_rd_relocated.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; 1 empty except commented.
"""Round 32 (fork of session 6290230e): for each given transcript, count the records whose ``type`` is ``relocated``
and print the first and last such line, the transcript's line count and its ctime (UTC), so that "its last
``relocated`` record" (Lane 16P-R32A's NIT 6) and a session's move to the primary's project directory are read from
the file. Reads transcripts as files; prints no record content. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/orch/fork_rd/rd_relocated.py <transcript.jsonl> [...]
"""

import datetime
import json
import os
import sys


def main():
    for path in sys.argv[1:]:
        lines = []
        total = 0
        with open(path, encoding="utf-8", errors="replace") as fh:
            for n, line in enumerate(fh, 1):
                total = n
                if '"relocated"' not in line:
                    continue
                try:
                    if json.loads(line).get("type") == "relocated":
                        lines.append(n)
                except ValueError:
                    pass  # deliberately ignored
        ctime = datetime.datetime.fromtimestamp(os.stat(path).st_ctime, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        first, last = (lines[0], lines[-1]) if lines else ("-", "-")
        print(f"{os.path.basename(path)[:8]}: relocated {len(lines)} (first {first}, last {last}) of {total} lines; ctime {ctime}")


if __name__ == "__main__":
    main()
