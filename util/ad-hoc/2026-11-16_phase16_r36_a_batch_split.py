# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'batch_split.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36A probe: split `git cat-file --batch` output into files, and compare archived scripts with sources.

Usage:
  python3 -B batch_split.py split <list> <batch.bin> <outdir>
      write each object of the batch (in the list's order) to <outdir>/<basename of its path>.
  python3 -B batch_split.py cmp <archived dir> <source dir> <archived prefix> [<pre-fix dir>]
      for each archived file <prefix><name>, compare its lines after the first three (the archiver's header) with
      <source dir>/<name>; print same / DIFF, the three header lines' first 100 characters, and, for a DIFF, whether
      the pre-fix copy (if given) has a body equal to the source and a unified diff of the archived body against it.
Writes only under <outdir>.
"""

import difflib
import hashlib
import sys
from pathlib import Path


def split(listing, batch, outdir):
    names = [ln.split(":", 1)[1] for ln in Path(listing).read_text(encoding="utf-8").splitlines() if ln.strip()]
    data = Path(batch).read_bytes()
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    pos = 0
    for name in names:
        nl = data.index(b"\n", pos)
        sha, kind, size = data[pos:nl].decode().split()
        size = int(size)
        body = data[nl + 1 : nl + 1 + size]
        pos = nl + 1 + size + 1
        (out / Path(name).name).write_bytes(body)
        print(f"{sha[:8]} {kind} {size} {Path(name).name}")


def cmp(arch_dir, src_dir, prefix, prefix_dir=None):
    same = 0
    files = sorted(Path(arch_dir).glob(prefix + "*"))
    for f in files:
        name = f.name[len(prefix):]
        src = Path(src_dir) / name
        alines = f.read_text(encoding="utf-8").split("\n")
        body = "\n".join(alines[3:])
        stext = src.read_text(encoding="utf-8") if src.is_file() else None
        ok = stext == body
        same += ok
        print(f"{'same' if ok else 'DIFF'} {name} body sha256 {hashlib.sha256(body.encode()).hexdigest()[:12]} src {hashlib.sha256(stext.encode()).hexdigest()[:12] if stext is not None else 'MISSING'}")
        for h in alines[:3]:
            print(f"    header: {h[:100]}")
        if not ok and stext is not None:
            if prefix_dir:
                p = Path(prefix_dir) / f.name
                if p.is_file():
                    pbody = "\n".join(p.read_text(encoding="utf-8").split("\n")[3:])
                    print(f"    pre-fix copy body equals source: {pbody == stext}")
            for d in difflib.unified_diff(stext.split("\n"), body.split("\n"), "source", "archived", n=0, lineterm=""):
                print("    " + d[:160])
    print(f"{same} of {len(files)} bodies equal their sources")


if __name__ == "__main__":
    if sys.argv[1] == "split":
        split(*sys.argv[2:5])
    else:
        cmp(*sys.argv[2:])
