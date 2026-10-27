#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11A (replay and re-derivation of round 10's pass, records, probes and docstring change) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p12_r10_archive_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R11A probe 12: round 10's archive, re-derived from the lane directories (read-only).

Walks ``lane16PR10A/`` and ``lane16PR10B/`` as the archiver does (``rglob('*.py')``, ``__pycache__`` skipped), applies
the excludes exactly as ``probe_archive_runs.md``'s round-10 section lists them (parsed from 6a098df8's copy), and
tests each file's git blob id against every listing in round 10's ``blobs/``. Then: the archive set against the 21
round-10 files at 6a098df8, the printed totals, and the by-content split of the excluded files.
"""

import fnmatch
import hashlib
import re
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
R10 = HERE.parent.parent / "phase16-round10"
LANES = {"a": R10 / "lane16PR10A", "b": R10 / "lane16PR10B"}
RUNS = HERE / "want" / "reports" / "e2e-canopy-2026-09-02" / "phase16-port" / "probe_archive_runs.md"


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def parse_excludes():
    text = RUNS.read_text(encoding="utf-8")
    sec = text[text.index("## Round 10 (archived 2026-10-26)"):]
    exc = sec[sec.index("- **Excludes:**"):sec.index("- **Printed:**")]
    out = {}
    for lane in ("a", "b"):
        m = re.search(rf"  - lane `{lane}`: (.*?)(?=\n  - lane `|\Z)", exc, re.S)
        body = m.group(1)
        out[lane] = [g for g in re.findall(r"`([^`]+)`", body)]
    return out


def main():
    excludes = parse_excludes()
    print("excludes parsed:", {k: len(v) for k, v in excludes.items()})
    known = set()
    for f in sorted((R10 / "blobs").glob("*.txt")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                known.add(line.split(" ", 1)[0])
    print(f"blob listings: {len(list((R10 / 'blobs').glob('*.txt')))} files, {len(known)} distinct ids")
    with tarfile.open(HERE / "tars" / "scope_6a098df8.tar") as tf:
        archived = {m.name.rsplit("/", 1)[-1] for m in tf.getmembers() if re.match(r"^util/ad-hoc/2026-10-2\d_phase16_r10_", m.name)}
    total = 0
    cats = {"archive": [], "copy": [], "excluded": []}
    excl_copy, excl_not = [], []
    unmatched_globs = {k: set(v) for k, v in excludes.items()}
    for lane, root in LANES.items():
        for f in sorted(root.rglob("*.py")):
            if "__pycache__" in f.parts:
                continue
            total += 1
            rel = f.relative_to(root).as_posix()
            data = f.read_bytes()
            hit = [g for g in excludes[lane] if fnmatch.fnmatch(rel, g)]
            if hit:
                cats["excluded"].append((lane, rel))
                for g in hit:
                    unmatched_globs[lane].discard(g)
                (excl_copy if blob_id(data) in known else excl_not).append((lane, rel))
                continue
            if blob_id(data) in known:
                cats["copy"].append((lane, rel))
                continue
            cats["archive"].append((lane, rel))
    print(f"TOTAL files={total} archive={len(cats['archive'])} left-out-copies={len(cats['copy'])} excluded={len(cats['excluded'])}")
    print(f"excluded by content: copies {len(excl_copy)}, not recognised {len(excl_not)}")
    for x in excl_not:
        print("   not recognised:", x)
    names = {f"2026-10-26_phase16_r10_{lane}_{rel.replace('/', '_')}" for lane, rel in cats["archive"]}
    print("archive set == the 21 at 6a098df8:", names == archived, "| only planned:", sorted(names - archived), "| only archived:", sorted(archived - names))
    print("exclude globs that matched nothing:", {k: sorted(v) for k, v in unmatched_globs.items() if v})
    # Excluded files outside every directory glob: the named single files, and what each is.
    singles = [(lane, rel) for lane, rel in cats["excluded"] if "/" not in rel]
    print("excluded top-level files:", singles)
    # Top-level non-excluded .py files that are not archived (should be none) and lane-own .py files under excluded dirs that are NOT copies.
    by_dir = {}
    for lane, rel in excl_copy:
        d = rel.split("/", 1)[0] if "/" in rel else "(top)"
        by_dir[(lane, d)] = by_dir.get((lane, d), 0) + 1
    print("excluded copies by top directory:", dict(sorted(by_dir.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
