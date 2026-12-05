# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27A (replay and re-derivation of round 26's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o, its two hand-archived gate scripts and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'transcripts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27A: the seven transcripts' names, sizes and times, their records' type and timestamp keys, and, for
each user record whose message content is a plain string, its line, timestamp, length, compaction flag and whether
it contains the approval phrase. Prints no prompt text.
Usage: python3 transcripts.py
"""
import collections
import datetime as dt
import json
from pathlib import Path

D = Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml"
IDS = [
    "9adbbd54-a80e-40e9-a5ad-6c6099efbf49",
    "e58a9d38-6e8a-4742-b9f3-160456daa869",
    "df17bdd3-5136-4645-be79-8e92e2e56dd6",
    "6134092a-8ace-4e77-937f-2f0b23c982ca",
    "efa7ae40-de20-403d-994a-314f60fc42b2",
    "e057d6d5-4bfd-46d6-a9e7-c2e68b8c08ed",
    "0b8fa86a-0820-4715-b3e5-d91721b055be",
]
PHRASE = "merge approval granted"


def main():
    for sid in IDS:
        p = D / f"{sid}.jsonl"
        st = p.stat()
        mtime = dt.datetime.fromtimestamp(st.st_mtime, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
        types = collections.Counter()
        first = last = None
        prompts = []
        n = 0
        with p.open(encoding="utf-8") as fh:
            for n, line in enumerate(fh, 1):
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    types["<bad json>"] += 1
                    continue
                types[rec.get("type")] += 1
                ts = rec.get("timestamp")
                if ts:
                    first = first or ts
                    last = ts
                if rec.get("type") == "user":
                    msg = rec.get("message") or {}
                    content = msg.get("content") if isinstance(msg, dict) else None
                    if isinstance(content, str):
                        prompts.append((n, ts, len(content), rec.get("isCompactSummary") is True, PHRASE in content))
        print(f"== {sid}: {st.st_size} bytes, mtime {mtime}, {n} lines; first ts {first}; last ts {last}")
        print(f"   types: {dict(types)}")
        for ln, ts, length, comp, appr in prompts:
            print(f"   prompt line {ln} {ts} len {length} compact={comp} approval={appr}")


if __name__ == "__main__":
    main()
