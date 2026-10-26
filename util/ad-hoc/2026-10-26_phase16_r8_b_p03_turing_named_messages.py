#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8B (adversarial on round 7's changes: the guard rule, O13, the canopy removal and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03_turing_named_messages.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8B probe p03: print ONLY the messages the turing record archives or names, with their timestamps.

Source (read-only): the Linux-host session transcript 537acbf9-3e35-4f0c-987e-c0012459ad15.jsonl.
The record (reports/e2e-canopy-2026-09-02/phase16-port/turing_messages_2026-10-25.md at 33d3605e) names five:
  received 2026-10-25T22:08:22Z (turing's status check), sent 2026-10-25T22:08:44Z (archived),
  received 2026-10-25T22:11:37Z (archived), received 2026-10-26T06:37:36Z (turing's later check),
  sent 2026-10-26T06:41:08Z (the Linux host's answer).
For each transcript entry whose timestamp falls in one of those seconds, it prints the timestamp, the entry type, for a
SendMessage tool call its `to` field, for any text its first 160 characters, and whether the text holds "~06:55Z",
"~22:15Z" or a string "canopy". Any e-mail-shaped token is replaced by "<an email address>". Nothing else is printed.
"""
import json
import re
import sys
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

SRC = str(Path.home()) + "/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15.jsonl"
SECONDS = ("2026-10-25T22:08:22", "2026-10-25T22:08:44", "2026-10-25T22:11:37", "2026-10-26T06:37:36", "2026-10-26T06:41:08")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")


def texts_of(content):
    """Yield (kind, text, to) from a message content field."""
    if isinstance(content, str):
        yield ("text", content, None)
        return
    if not isinstance(content, list):
        return
    for part in content:
        if not isinstance(part, dict):
            continue
        t = part.get("type")
        if t == "text":
            yield ("text", part.get("text", ""), None)
        elif t == "tool_use" and part.get("name") == "SendMessage":
            inp = part.get("input", {}) or {}
            body = inp.get("message") or inp.get("content") or inp.get("text") or ""
            if not isinstance(body, str):
                body = json.dumps(body)
            yield ("SendMessage", body, inp.get("to"))


def main():
    n = 0
    with open(SRC, encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, 1):
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            ts = str(d.get("timestamp", ""))
            if not ts.startswith(SECONDS):
                continue
            msg = d.get("message") or {}
            content = msg.get("content") if isinstance(msg, dict) else None
            for kind, text, to in texts_of(content):
                if kind == "text" and not text.strip():
                    continue
                n += 1
                safe = EMAIL.sub("<an email address>", text)
                flags = {k: (k in text) for k in ("~06:55Z", "~22:15Z", "canopy")}
                print(f"line {lineno} ts={ts} type={d.get('type')} kind={kind} to={to!r} flags={flags}")
                print(f"   opening: {safe[:160]!r}")
    print(f"entries printed: {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
