#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p04b_turing_named_msgs_narrow.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8A probe 04b (narrow; replaces p04, which printed openings of unrelated entries).

For the five seconds the turing record names, prints ONLY:
- assistant entries holding a SendMessage tool_use: timestamp, whether `to` equals the recorded address, and for the
  2026-10-26 send the first 160 characters of `input.message` and whether it holds "~06:55Z";
- user entries whose content is a cross-session message: timestamp, the `from-name` attribute, whether `from`
  equals the recorded address, and for the 2026-10-26 one its first 120 characters after the opening tag.
Nothing else from the transcript is printed.

usage: p04b_turing_named_msgs_narrow.py <transcript.jsonl>
"""

import json
import re
import sys

NAMED = ["2026-10-25T22:08:22", "2026-10-25T22:08:44", "2026-10-25T22:11:37", "2026-10-26T06:37:36", "2026-10-26T06:41:08"]
ADDRESS = "bridge:" + "session_011j1znxy4Jepp12tWeSU5VT"
MARK = "~06:" + "55Z"
TAG = "<cross-session" + "-message"


def main():
    with open(sys.argv[1], encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            if not any(t in line for t in NAMED):
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            ts = entry.get("timestamp", "")
            sec = next((t for t in NAMED if ts.startswith(t)), None)
            if sec is None or entry.get("type") not in ("user", "assistant"):
                continue
            msg = entry.get("message") or {}
            content = msg.get("content")
            if entry["type"] == "assistant" and isinstance(content, list):
                for part in content:
                    if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "SendMessage":
                        inp = part.get("input") or {}
                        body = inp.get("message") or ""
                        print(f"line {n} ts={ts} SendMessage to_equals_address={inp.get('to') == ADDRESS} len={len(body)}")
                        if sec.startswith("2026-10-26"):
                            print(f"    opening: {body[:160]!r}")
                            print(f"    holds {MARK!r}: {MARK in body} at index {body.find(MARK)}")
            elif entry["type"] == "user" and isinstance(content, str) and TAG in content:
                m = re.search(r'<cross-session-message from="([^"]*)" from-name="([^"]*)"[^>]*>\n?', content)
                if not m:
                    print(f"line {n} ts={ts} cross-session message, tag unparsed")
                    continue
                print(f"line {n} ts={ts} cross-session from_equals_address={m.group(1) == ADDRESS} from-name={m.group(2)!r} len={len(content)}")
                if sec.startswith("2026-10-26"):
                    print(f"    after tag: {content[m.end():m.end() + 120]!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
