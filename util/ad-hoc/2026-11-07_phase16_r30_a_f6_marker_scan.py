# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f6/marker_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Two steps, by subcommand:

  list <name-status file> <out list>   write '63129d40:<path>' for every path of round 29's diff (added or modified)
  scan <hook .py> <cat-file --batch output>   read the BLACKLIST markers from pre-commit-hooks' detect_private_key.py
                                              (cached copy, read-only) and report, per file, whether it holds one whole

The markers are read from the hook at run time, so this file never holds one whole. Prints counts and file names only,
never a marker or a matched line.
"""

import ast
import sys
from pathlib import Path


def cmd_list(src, out):
    paths = []
    for line in Path(src).read_text(encoding="utf-8").splitlines():
        status, _, path = line.partition("\t")
        if status and status[0] in "AM":
            paths.append(path)
    Path(out).write_text("".join(f"63129d40:{p}\n" for p in paths), encoding="utf-8")
    print(f"{len(paths)} paths listed")


def markers(hook):
    tree = ast.parse(Path(hook).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "BLACKLIST":
            return [ast.literal_eval(e) for e in node.value.elts]
    raise SystemExit("no BLACKLIST in the hook")


def batches(data):
    i = 0
    while i < len(data):
        nl = data.index(b"\n", i)
        head = data[i:nl].decode()
        parts = head.split()
        if len(parts) == 2 and parts[1] == "missing":
            yield parts[0], None
            i = nl + 1
            continue
        size = int(parts[2])
        yield parts[0], data[nl + 1:nl + 1 + size]
        i = nl + 1 + size + 1


def cmd_scan(hook, batch_out, names):
    ms = markers(hook)
    print(f"{len(ms)} markers read from the cached hook")
    data = Path(batch_out).read_bytes()
    paths = [ln.split(":", 1)[1] for ln in Path(names).read_text(encoding="utf-8").splitlines()]
    hits = 0
    n = 0
    for (sha, blob), path in zip(batches(data), paths):
        n += 1
        if blob is None:
            print("MISSING", path)
            continue
        found = [k for k, m in enumerate(ms) if m in blob]
        if found:
            hits += 1
            print(f"WHOLE MARKER in {path}: marker indices {found}")
    print(f"{n} files scanned; {hits} with a whole marker")


def main():
    if sys.argv[1] == "list":
        cmd_list(sys.argv[2], sys.argv[3])
    else:
        cmd_scan(sys.argv[2], sys.argv[3], sys.argv[4])


if __name__ == "__main__":
    main()
