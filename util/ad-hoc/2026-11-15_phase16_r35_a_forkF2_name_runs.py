# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/name_runs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""For lane o's 93 names, scan the Bash commands of the transcripts the common brief allows, within their windows, and
report where each is invoked by name ('python3' or 'bash', options allowed, before a tmp/phase16-round34/o/<name>
path) and where it is only mentioned.  Prints session, line and time only, never a command's text.
Usage: python3 -B name_runs.py <names file> [names to detail ...]"""
import json
import re
import sys
from pathlib import Path


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


P = Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml"
WINDOWS = [
    ("65eabfc3", P / "65eabfc3-50d8-4a10-a3b1-0b23e835308c.jsonl", "2026-11-15T02:32:08"),
    ("65ea-f1", P / "65eabfc3-50d8-4a10-a3b1-0b23e835308c/subagents/agent-a8e33b5d8219c0eae.jsonl", "2026-11-15T02:32:08"),
    ("65ea-f2", P / "65eabfc3-50d8-4a10-a3b1-0b23e835308c/subagents/agent-a567ba92ecba21443.jsonl", "2026-11-15T02:32:08"),
    ("0fe90bb3", P / "0fe90bb3-5635-4b42-81fb-6ee70b9a9ea8.jsonl", "9999"),
    ("07e7105d", P / "07e7105d-dd51-48d8-b29f-17aee98863a8.jsonl", "2026-11-13T00:20:12"),
    ("07e7-f", P / "07e7105d-dd51-48d8-b29f-17aee98863a8/subagents/agent-a0542deeb703fd9ea.jsonl", "2026-11-13T00:20:12"),
    ("4d06bd18", P / "4d06bd18-73ce-4aff-8a7b-01d7ba62b3a8.jsonl", "2026-11-09T15:19:43"),
    ("4d06-f1", P / "4d06bd18-73ce-4aff-8a7b-01d7ba62b3a8/subagents/agent-af5831fbbfc447512.jsonl", "2026-11-09T15:19:43"),
]


def commands(path, cutoff):
    with open(path, encoding="utf-8") as fh:
        for n, raw in enumerate(fh, 1):
            try:
                rec = json.loads(raw)
            except json.JSONDecodeError:
                continue
            ts = str(rec.get("timestamp") or "")
            if ts and ts.replace("Z", "") > cutoff:
                break
            if rec.get("type") != "assistant":
                # api-request-blob and similar records echo earlier tool_use parts; only assistant records call tools
                continue
            msg = rec.get("message")
            if not isinstance(msg, dict) or not isinstance(msg.get("content"), list):
                continue
            for part in msg["content"]:
                if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
                    yield n, ts, str((part.get("input") or {}).get("command", ""))


def main():
    names = [x.strip() for x in _p16_lines(sys.argv[1], encoding="utf-8") if x.strip()]
    detail = set(sys.argv[2:])
    inv = {k: [] for k in names}
    men = {k: [] for k in names}
    for tag, path, cut in WINDOWS:
        if not path.exists():
            print("missing", tag)
            continue
        for n, ts, cmd in commands(path, cut):
            for k in names:
                if k not in cmd:
                    continue
                pat = r"(?:python3|bash)(?:\s+-\S+)*\s+(?:\S*/)?tmp/phase16-round34/o/" + re.escape(k) + r"(?![\w.])"
                if re.search(pat, cmd):
                    inv[k].append((tag, n, ts))
                else:
                    men[k].append((tag, n, ts))
    for k in names:
        inv[k].sort(key=lambda r: r[2] or "~")
        men[k].sort(key=lambda r: r[2] or "~")
    ran = [k for k in names if inv[k]]
    print(f"invoked by name in the allowed windows: {len(ran)} of {len(names)}")
    for k in names:
        if not inv[k] or k in detail:
            first = inv[k][0] if inv[k] else None
            print(f"  {'RAN  ' if inv[k] else 'NOT  '} {k}: first {first}; invocations {len(inv[k])}; mentions {len(men[k])} {men[k][:3] if k in detail or not inv[k] else ''}")


if __name__ == "__main__":
    main()
