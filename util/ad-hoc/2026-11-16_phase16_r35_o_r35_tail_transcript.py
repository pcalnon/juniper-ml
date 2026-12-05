# Archived 2026-11-16: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_tail_transcript.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 36 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 35's lane-o archive had run.
"""Print the last N user/assistant text entries (with timestamps and line numbers) of a session transcript.

Usage: python3 -B r35_tail_transcript.py <transcript.jsonl> [N] [--from LINE]
"""
import json
import sys

path = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else 12
start = 0
if "--from" in sys.argv:
    start = int(sys.argv[sys.argv.index("--from") + 1])
rows = []
with open(path, encoding="utf-8") as fh:
    for lineno, line in enumerate(fh, 1):
        if lineno < start:
            continue
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        typ = rec.get("type")
        if typ not in ("user", "assistant"):
            continue
        msg = rec.get("message") or {}
        content = msg.get("content")
        texts = []
        if isinstance(content, str):
            texts.append(content)
        elif isinstance(content, list):
            for part in content:
                if isinstance(part, dict) and part.get("type") == "text":
                    texts.append(part.get("text", ""))
                elif isinstance(part, dict) and part.get("type") == "tool_use":
                    inp = part.get("input") or {}
                    texts.append("[tool_use " + str(part.get("name")) + "] " + str(inp.get("description") or inp.get("command") or inp.get("file_path") or "")[:200])
        if not texts:
            continue
        rows.append((lineno, rec.get("timestamp"), typ, " | ".join(t.strip()[:600] for t in texts)))
for row in rows[-n:]:
    print(row[0], row[1], row[2], ":", row[3].replace("\n", " ")[:900])
    print("-")
