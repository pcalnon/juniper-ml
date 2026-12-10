#!/usr/bin/env python3
# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24B (adversarial on round 23's changes: the demo legs' copies and their keeping, the legs' control stream and its REST fallback, O13's citing files and seconds, round 22's corrected record, the outputs rule's report logs, #2360's third conflict, the banners, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p02_batch_split.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24B p02: build a `git cat-file --batch` request list, or split its output into files.

Usage:
  p02_batch_split.py make <rev> <paths.txt> <requests.txt>
  p02_batch_split.py split <requests.txt> <batch_output.bin> <outdir>

`make` writes one `<rev>:<path>` per line. `split` reads the batch output (header line
`<sha> <type> <size>` then <size> bytes then LF, or `<name> missing`) and writes each object's
bytes to <outdir>/<path with / replaced by __>.txt. Runs no git itself.
"""

import sys
from pathlib import Path


def make(rev, paths_file, req_file):
    paths = [p.strip() for p in Path(paths_file).read_text().splitlines() if p.strip()]
    Path(req_file).write_text("".join(f"{rev}:{p}\n" for p in paths))
    print(f"wrote {len(paths)} requests")


def split(req_file, batch_file, outdir):
    reqs = [r for r in Path(req_file).read_text().splitlines() if r.strip()]
    data = Path(batch_file).read_bytes()
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    pos = 0
    for req in reqs:
        nl = data.index(b"\n", pos)
        header = data[pos:nl].decode()
        pos = nl + 1
        if header.endswith(" missing"):
            print(f"MISSING {req}")
            continue
        _sha, _typ, size = header.split(" ")
        size = int(size)
        body = data[pos : pos + size]
        pos += size + 1
        path = req.split(":", 1)[1]
        (out / (path.replace("/", "__") + ".txt")).write_bytes(body)
    print(f"split {len(reqs)} objects into {out}")


if __name__ == "__main__":
    if sys.argv[1] == "make":
        make(*sys.argv[2:5])
    else:
        split(*sys.argv[2:5])
