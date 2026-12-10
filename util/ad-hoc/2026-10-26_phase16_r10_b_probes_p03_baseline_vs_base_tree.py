# Archived 2026-10-26: Phase 16 review, round 10, Lane 16P-R10B (adversarial on round 9's changes: the leg restart, what ends the /tmp writes, the reaper check, the G-TMP landing step and O13) (lane 'b').
# Its own probe, copied from the lane's scratch path 'probes/p03_baseline_vs_base_tree.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Which of #2360's baseline entries name a file absent from a given tree (a `git archive` tar)?

A baseline regenerated with --update-baseline on that tree would drop such entries, so the file would fail the
whole-scope check on a tree that has it. Also prints entries whose count differs from the tree's own count.

Usage: python3 -I p03_baseline_vs_base_tree.py <baseline.json> <tar>
Lane 16P-R10B, round 10 of Phase 16's review.
"""

import json
import re
import sys
import tarfile


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


PATTERN = re.compile(r"(?<![\w.~$})\]/])/(?:var/|private/)?tmp(?![\w-])")
PRAGMA = "tmp-path-literal: allow"


def literal_count(data):
    n = 0
    for raw in data.split(b"\n"):
        if b"tmp" not in raw:
            continue
        text = raw.decode("utf-8", "replace")
        if PATTERN.search(text) and PRAGMA not in text:
            n += 1
    return n


def main():
    baseline = json.loads(_p16_read(sys.argv[1], encoding="utf-8"))["files"]
    present = {}
    with tarfile.open(sys.argv[2]) as tf:
        for m in tf.getmembers():
            if m.isreg():
                present[m.name] = literal_count(tf.extractfile(m).read())
            elif m.issym():
                present.setdefault(m.name, None)
    absent = sorted(rel for rel in baseline if rel not in present)
    print(f"baseline entries: {len(baseline)}; absent from the tree: {len(absent)}")
    for rel in absent:
        print(f"  absent: {rel} (baseline {baseline[rel]})")
    differ = sorted(rel for rel in baseline if rel in present and present[rel] is not None and present[rel] != baseline[rel])
    print(f"entries whose count differs from the tree's: {len(differ)}")
    for rel in differ:
        print(f"  differs: {rel} tree {present[rel]} baseline {baseline[rel]}")


if __name__ == "__main__":
    main()
