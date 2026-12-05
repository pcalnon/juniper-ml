#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_record/fc_baseline_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Item 6(c): count a G-TMP baseline JSON (files, lines, under util/ad-hoc/, dated).

usage: fc_baseline_count.py <baseline.json> [<baseline.json> ...]
"""
import json
import re
import sys

DATED = re.compile(r"^util/ad-hoc/\d{4}-\d{2}-\d{2}_")


def walk(obj):
    """Return {path: count} from whatever shape the baseline has."""
    if isinstance(obj, dict):
        if all(isinstance(v, int) for v in obj.values()) and obj:
            return dict(obj)
        for key in ("files", "baseline", "entries", "counts"):
            if key in obj:
                return walk(obj[key])
        out = {}
        for v in obj.values():
            if isinstance(v, (dict, list)):
                out.update(walk(v))
        return out
    if isinstance(obj, list):
        out = {}
        for item in obj:
            if isinstance(item, dict) and "path" in item:
                out[item["path"]] = int(item.get("count", item.get("lines", 0)))
        return out
    return {}


def main():
    for p in sys.argv[1:]:
        with open(p, encoding="utf-8") as fh:
            data = json.load(fh)
        top = list(data.keys()) if isinstance(data, dict) else type(data).__name__
        counts = walk(data)
        adhoc = [k for k in counts if k.startswith("util/ad-hoc/")]
        dated = [k for k in adhoc if DATED.match(k)]
        print(f"{p}")
        print(f"  top-level keys: {top if not isinstance(top, list) or len(top) < 12 else top[:12]}")
        print(f"  files {len(counts)}; lines {sum(counts.values())}; under util/ad-hoc/ {len(adhoc)}; dated {len(dated)}; undated ad-hoc {len(adhoc) - len(dated)}")
        e2e = [k for k in adhoc if re.match(r"^util/ad-hoc/e2e_", k)]
        print(f"  undated e2e_* entries: {len(e2e)}")
        for k in ("tests/test_claude_agent_guard.py",):
            print(f"  {k}: {counts.get(k)}")


if __name__ == "__main__":
    main()
