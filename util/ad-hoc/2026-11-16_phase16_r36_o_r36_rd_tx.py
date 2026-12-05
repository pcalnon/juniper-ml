# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_rd_tx.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36's drafting fork (session 5c37c94e): read one session or agent transcript as a file and print, per record,
its line, timestamp and type, and for an assistant record each tool_use's name with, for Bash, the head of its
command (cut to 220 characters), for Write/Edit/Read its file path, for Agent its subagent_type and description, and
for SendMessage its recipient; for a user record whether it is a tool_result, a plain string (its length only) or
meta (isMeta, isCompactSummary). It prints no user text, no tool output and no assistant prose. Modes:
    python3 -B tmp/phase16-round36/orch/fork_rd/rd_tx.py lines <transcript.jsonl> <n> [<n> ...]
    python3 -B tmp/phase16-round36/orch/fork_rd/rd_tx.py grep <transcript.jsonl> <substring>   (tool_use inputs only)
    python3 -B tmp/phase16-round36/orch/fork_rd/rd_tx.py span <transcript.jsonl> <first> <last>
    python3 -B tmp/phase16-round36/orch/fork_rd/rd_tx.py meta <transcript.jsonl>   (compact summaries, meta records)
"""

import json
import sys


def describe(rec):
    t = rec.get("type")
    ts = rec.get("timestamp")
    msg = rec.get("message") if isinstance(rec.get("message"), dict) else {}
    parts = []
    content = msg.get("content")
    if t == "assistant" and isinstance(content, list):
        for c in content:
            if not isinstance(c, dict):
                continue
            if c.get("type") == "tool_use":
                name = c.get("name")
                inp = c.get("input") or {}
                if name == "Bash":
                    parts.append(f"Bash: {str(inp.get('command', ''))[:220]!r}")
                elif name in ("Write", "Edit", "Read"):
                    parts.append(f"{name}: {inp.get('file_path')}")
                elif name == "Agent":
                    parts.append(f"Agent: {inp.get('subagent_type')} / {inp.get('description')}")
                elif name == "SendMessage":
                    parts.append(f"SendMessage: to={inp.get('to')}")
                else:
                    parts.append(f"{name}")
            elif c.get("type") == "text":
                parts.append(f"text({len(c.get('text') or '')})")
    elif t == "user":
        if isinstance(content, str):
            parts.append(f"plain({len(content)})")
        elif isinstance(content, list):
            kinds = sorted({c.get("type") for c in content if isinstance(c, dict)})
            parts.append("+".join(str(k) for k in kinds))
        if rec.get("isMeta"):
            parts.append("isMeta")
        if rec.get("isCompactSummary"):
            parts.append("isCompactSummary")
    elif t == "system":
        parts.append(f"subtype={rec.get('subtype')}")
    return f"{ts} {t} " + " | ".join(parts)


def records(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            try:
                yield n, json.loads(line)
            except json.JSONDecodeError:
                yield n, {}


def main():
    mode, path = sys.argv[1], sys.argv[2]
    if mode == "lines":
        want = {int(a) for a in sys.argv[3:]}
        for n, rec in records(path):
            if n in want:
                print(n, describe(rec))
    elif mode == "span":
        lo, hi = int(sys.argv[3]), int(sys.argv[4])
        for n, rec in records(path):
            if lo <= n <= hi:
                print(n, describe(rec))
    elif mode == "grep":
        needle = sys.argv[3]
        for n, rec in records(path):
            msg = rec.get("message") if isinstance(rec.get("message"), dict) else {}
            content = msg.get("content")
            if rec.get("type") != "assistant" or not isinstance(content, list):
                continue
            for c in content:
                if isinstance(c, dict) and c.get("type") == "tool_use" and needle in json.dumps(c.get("input") or {}):
                    print(n, describe(rec))
                    break
    elif mode == "meta":
        for n, rec in records(path):
            if rec.get("isCompactSummary") or rec.get("type") == "system" and rec.get("subtype") in ("compact_boundary",):
                print(n, describe(rec))
    n_last = 0
    for n_last, _ in records(path):
        pass
    print(f"records: {n_last}")


if __name__ == "__main__":
    main()
