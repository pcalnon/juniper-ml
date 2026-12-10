# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_rd_tools_run_fixed.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 32 (fork of session 6290230e): re-count, for round 31's lane-``o`` tools, which a Bash command INVOKED by
name, with the word boundary that ``r31_tools_run.py``'s pattern lacks (Lane 16P-R32A's MAJOR 1): ``python3`` (with
``-B``/``-I``) or ``bash`` must start the command or follow a space, ``;``, ``&``, ``|`` or ``(``, so a ``.bash`` path
followed by another ``o/`` path no longer counts as an invocation. For every tool it prints each transcript line whose
command invokes it (session prefix, line, the record's timestamp or, for a record without one, the next record's), and
it lists apart the commands that only NAME a tool without invoking it (``cp``, ``cmp``, ``diff``, an argument after
another script, an inline ``python3 -c``), so each run class can be read from the command text. Reads transcripts as
files; prints no command text. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/orch/fork_rd/rd_tools_run_fixed.py <round> <o dir> <transcript.jsonl> [...]
"""

import json
import re
import sys
from pathlib import Path


def records(path):
    rows = []
    with Path(path).open(encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            try:
                rows.append((n, json.loads(line)))
            except ValueError:
                rows.append((n, {}))
    return rows


def main():
    rnd, odir = sys.argv[1], Path(sys.argv[2])
    tools = sorted(p.name for p in odir.iterdir() if re.fullmatch(r"r%s_[A-Za-z0-9_]+\.(?:py|bash)" % rnd, p.name))
    inv = re.compile(r"(?:^|[\s;&|(])(?:python3?(?: -B| -I)*|bash) +(?:\S*/)?tmp/phase16-round%s/o/(r%s_[A-Za-z0-9_]+\.(?:py|bash))" % (rnd, rnd))
    named = re.compile(r"tmp/phase16-round%s/o/(r%s_[A-Za-z0-9_]+\.(?:py|bash))" % (rnd, rnd))
    runs = {t: [] for t in tools}
    names = {t: [] for t in tools}
    for path in sys.argv[3:]:
        rows = records(path)
        sid = Path(path).name[:8] if not Path(path).name.startswith("agent-") else Path(path).name[6:14]
        for i, (n, rec) in enumerate(rows):
            content = (rec.get("message") or {}).get("content") if isinstance(rec.get("message"), dict) else None
            if not isinstance(content, list):
                continue
            ts = rec.get("timestamp")
            if not ts:
                for _, nxt in rows[i + 1:i + 6]:
                    if nxt.get("timestamp"):
                        ts = "~" + nxt["timestamp"]
                        break
            for c in content:
                if not isinstance(c, dict) or c.get("type") != "tool_use" or c.get("name") != "Bash":
                    continue
                cmd = (c.get("input") or {}).get("command") or ""
                ran = set(inv.findall(cmd))
                for t in ran:
                    if t in runs:
                        runs[t].append(f"{sid}:{n} {ts}")
                for t in set(named.findall(cmd)) - ran:
                    if t in names:
                        names[t].append(f"{sid}:{n} {ts}")
    for t in tools:
        print(f"{'RAN  ' if runs[t] else 'NEVER'} {t}")
        for r in runs[t]:
            print(f"    invoked {r}")
        for r in names[t][:6]:
            print(f"    named   {r}")
        if len(names[t]) > 6:
            print(f"    named   ... {len(names[t]) - 6} more")
    print(f"{sum(1 for t in tools if runs[t])} of {len(tools)} invoked by name")


if __name__ == "__main__":
    main()
