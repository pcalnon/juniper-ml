# Archived 2026-10-28: Phase 16 review, round 14, The orchestrator of round 14 (its reads: the round-13 pass's substitutions by section, the excluded files no listing recognises by blob id, the CodeQL fixer's edits, G5 and G-TMP on named files, and the util/ad-hoc census of the E2E run directory's defaults) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r14_unrecognised_by_blob.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Classify the files the by-content split could not recognise: an exact copy, by git blob id, of a file at a head no
blob listing covers (c77b7be5, 96c54b9f, main), a copy of the lane's own probe, or neither.

Usage: python3 r14_unrecognised_by_blob.py <excluded_by_content.txt> <scratch dir> <listing> [<listing> ...]
"""

import hashlib
import sys
from collections import Counter
from pathlib import Path


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()


def main():
    report, scratch, listings = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
    known = {}
    for lst in listings:
        head = Path(lst).stem.split("_")[-1]
        for line in Path(lst).read_text(encoding="utf-8").splitlines():
            oid, _, path = line.partition(" ")
            known.setdefault(oid, (head, path))
    lanes = {"a": scratch / "lane16PR14A", "b": scratch / "lane16PR14B"}
    tally = Counter()
    after = False
    for line in report.read_text(encoding="utf-8").splitlines():
        if line.startswith("not recognised"):
            after = True
            continue
        if not after or not line.startswith("   "):
            continue
        lane, rel = line.strip().split(": ", 1)
        f = lanes[lane] / rel
        oid = blob_id(f.read_bytes())
        if oid in known:
            head, path = known[oid]
            kind = f"copy of {head}"
            same_path = rel.endswith(path)
        else:
            own = lanes[lane] / Path(rel).name
            if own.is_file() and own != f and own.read_bytes() == f.read_bytes():
                kind, same_path = "copy of the lane's own probe", True
            else:
                kind, same_path = "NOT A COPY", False
        tally[(lane, kind)] += 1
        if kind == "NOT A COPY" or not same_path:
            print(f"{lane}: {rel}: {kind}")
    for (lane, kind), n in sorted(tally.items()):
        print(f"TOTAL {lane} {kind}: {n}")


if __name__ == "__main__":
    main()
