#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25A (replay and re-derivation of round 24's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p08_probe_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25A probe 08: count util/ad-hoc/'s archived probes at a commit from `git ls-tree -r` output and the
matching `git cat-file --batch` dump: 2026-10-10's (header '# ARCHIVED VERBATIM, 2026-10-10') and Phase 16's
(header '# Archived <date>: Phase 16 review, round N, ... (lane 'x').'), by round and lane, as round 24's lane-A
p09 counts them.  Also writes each blob of a given name pattern to an output directory when asked.
Usage: python3 p08_probe_counts.py <ls-tree.txt> <batch.bin> [<outdir> <glob>]"""
import fnmatch
import re
import sys
from collections import Counter
from pathlib import Path

P16 = re.compile(r"^# Archived (\d{4}-\d\d-\d\d): Phase 16 review, round (\d+), .*\(lane '([a-z])'\)\.?\s*$")


def blobs(lstree, batch):
    entries = []
    for line in Path(lstree).read_text(encoding="utf-8").splitlines():
        meta, path = line.split("\t", 1)
        entries.append((meta.split()[2], path))
    data = Path(batch).read_bytes()
    pos = 0
    out = {}
    for sha, path in entries:
        nl = data.index(b"\n", pos)
        head = data[pos:nl].decode().split()
        assert head[0] == sha, (head, sha)
        size = int(head[2])
        out[path] = data[nl + 1 : nl + 1 + size]
        pos = nl + 1 + size + 1
    return out


def main():
    files = blobs(sys.argv[1], sys.argv[2])
    v1010 = 0
    p16 = Counter()
    other = []
    for path, body in sorted(files.items()):
        head = body.decode("utf-8", errors="replace").split("\n")[:6]
        if any(x.startswith("# ARCHIVED VERBATIM, 2026-10-10") for x in head):
            v1010 += 1
            continue
        hit = [P16.match(x) for x in head if x.startswith("# Archived ")]
        hit = [h for h in hit if h]
        if hit:
            p16[(int(hit[0].group(2)), hit[0].group(3))] += 1
        elif any(x.startswith("# Archived ") for x in head):
            other.append(path)
    total16 = sum(p16.values())
    print(f"files {len(files)}; 2026-10-10 verbatim {v1010}; Phase 16 {total16}; total {v1010 + total16}; other Archived headers {len(other)}")
    by_round = Counter()
    for (r, _l), n in p16.items():
        by_round[r] += n
    print("by round:", dict(sorted(by_round.items())))
    print("round 24:", {k: v for k, v in sorted(p16.items()) if k[0] == 24})
    for o in other[:10]:
        print("other:", o)
    if len(sys.argv) > 4:
        outdir, pat = Path(sys.argv[3]), sys.argv[4]
        outdir.mkdir(parents=True, exist_ok=True)
        n = 0
        for path, body in files.items():
            if fnmatch.fnmatch(Path(path).name, pat):
                (outdir / Path(path).name).write_bytes(body)
                n += 1
        print(f"wrote {n} files matching {pat!r} to {outdir}")


if __name__ == "__main__":
    main()
