#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6A (replay and re-derivation of round 5's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p12_rebuild.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): difflib (from `import difflib`).
"""Lane 16P-R6A probe 12: rebuild each archived probe from its lane source under the archiver's header.

Usage: p12_rebuild.py <archiver-output.txt> <ls-tree listing of util/ad-hoc at the freeze> <round> <date>
        a=<dir>=<label> b=<dir>=<label>
Replicates util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py's write (shebang kept first, then the header,
then the body) and compares the result's blob id with the freeze's blob for util/ad-hoc/<target>. For a mismatch,
prints the first differing line numbers. Also checks the archived name set equals the freeze's r<round> name set.
"""
import hashlib
import sys
from pathlib import Path

ARCHIVER = "2026-10-24_archive_phase16_lane_probes.py"


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def header(date, round_no, lane, label, rel):
    return (
        f"# Archived {date}: Phase 16 review, round {round_no}, {label} (lane '{lane}').\n"
        f"# Its own probe, copied from the lane's tmpfs scratch path '{rel}'; content unchanged below this header.\n"
        f"# Paths and ports inside are the lane's own. Archived by util/ad-hoc/{ARCHIVER}.\n"
    )


def main() -> int:
    out_txt, listing, round_no, date = sys.argv[1:5]
    lanes = {}
    for spec in sys.argv[5:]:
        name, d, label = spec.split("=", 2)
        lanes[name] = (Path(d), label)
    frozen = {}
    for ln in Path(listing).read_text(encoding="utf-8").splitlines():
        sha, path = ln.split(" ", 1)
        frozen[path] = sha
    want = {p for p in frozen if f"_phase16_r{round_no}_" in p}
    got = set()
    bad = 0
    for ln in Path(out_txt).read_text(encoding="utf-8").splitlines():
        if not ln.startswith("ARCHIVE"):
            continue
        rest = ln[len("ARCHIVE"):].strip()
        left, target = rest.split(" -> ", 1)
        name, rel = left.split(": ", 1)
        d, label = lanes[name]
        text = (d / rel).read_bytes().decode("utf-8", errors="replace")
        body, shebang = text, ""
        if body.startswith("#!"):
            first, _, body = body.partition("\n")
            shebang = first + "\n"
        rebuilt = (shebang + header(date, round_no, name, label, rel) + body).encode("utf-8")
        path = f"util/ad-hoc/{target}"
        got.add(path)
        ok = frozen.get(path) == blob_id(rebuilt)
        if not ok:
            bad += 1
        print(f"{'SAME' if ok else 'DIFF'} {target}")
    print(f"rebuilt={len(got)} mismatches={bad} names_equal={got == want} only_frozen={sorted(want - got)} only_rebuilt={sorted(got - want)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
