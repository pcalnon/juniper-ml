# Archived 2026-11-01: Phase 16 review, round 21, The orchestrator of round 21 (its assembly of the round-21 common brief, its runs of the report and lane archives with their excludes, its re-derivation of round 21's findings at source, of #2360's conflicts with main, the branch's overlap with main and the stopping session's notice, its diff controls, its width gate, and its building of the round-21 pass from a span-safe spec with the builder's q wrap, # test and window ends fixed) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r21_notice_search.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Find, in this session's pre-/clear transcript, the inbound notice from the session that stopped the trio, and print
only short snippets around '--up', 'restart' or 'relaunch' in it (no other content), to settle where round 20's
"that session will not `--up` the trio" came from (Lane 16P-R21B's NIT 2 and MINOR 4). Usage:
    python3 tmp/phase16-round21/o/r21_notice_search.py <transcript.jsonl>
"""

import json
import re
import sys

PAT = re.compile(r"(--up|restart|relaunch|will not|won't)", re.I)


def texts(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from texts(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from texts(v)


def main():
    with open(sys.argv[1], encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if rec.get("type") != "user":
                continue
            ts = rec.get("timestamp", "")
            if not ts.startswith("2026-10-30T08:"):
                continue
            content = rec.get("message", {}).get("content", [])
            if isinstance(content, str):
                content = [{"type": "text", "text": content}]
            # Inbound messages arrive as text parts; tool output arrives as tool_result parts, which are skipped.
            for t in [c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text"]:
                if "isolated_stack" not in t and "trio" not in t:
                    continue
                for m in PAT.finditer(t):
                    a, b = max(0, m.start() - 160), min(len(t), m.end() + 160)
                    print(f"{n} {ts}: …{t[a:b]!r}…")


if __name__ == "__main__":
    main()
