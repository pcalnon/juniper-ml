#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5A (replay and re-derivation of round 4's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p07_archive_replay.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Replay the Phase 16 lane-probe archiver's classification (read-only), and classify the excluded files by content.

Rules, in the archiver's order (util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py at 11966d19): every `*.py` under a
lane root (rglob, `__pycache__` skipped); an `--exclude` fnmatch on the lane-relative path first; then a blob id found
in any listing (a copy); then the secret / e-mail screens (refused); else archived. The target-exists refusal is not
replayed (every target now exists in the tree).

Usage: p07_archive_replay.py --lane NAME=DIR [...] --blobs LISTING [...] [--exclude NAME=GLOB ...]
                             [--broad LISTING ...] [--show-unrecognised N] [--list-archive]
"""
import argparse
import collections
import fnmatch
import hashlib
import re
import sys
from pathlib import Path

SECRET = re.compile(r"(ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|xox[abprs]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16}|pypi-[A-Za-z0-9_-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
EMAIL = re.compile(r"\b([A-Za-z0-9._%+-]+)@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,})\b")
HEXISH = re.compile(r"^[0-9a-f]{16,}")


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def load(paths):
    ids = set()
    for p in paths:
        for line in Path(p).read_text(encoding="utf-8").splitlines():
            if line.strip():
                ids.add(line.split(" ", 1)[0])
    return ids


def emails(text):
    return [m.group(0) for m in EMAIL.finditer(text) if not (m.group(1).lower().endswith("noreply") or HEXISH.match(m.group(2)))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lane", action="append", required=True)
    ap.add_argument("--blobs", action="append", default=[])
    ap.add_argument("--blobs-dir", help="every blobs_*.txt in this directory, minus --skip names")
    ap.add_argument("--skip", action="append", default=[], help="listing file names to leave out of --blobs-dir")
    ap.add_argument("--exclude", action="append", default=[])
    ap.add_argument("--broad", action="append", default=[], help="extra listings for the by-content check only")
    ap.add_argument("--show-unrecognised", type=int, default=0)
    ap.add_argument("--list-archive", action="store_true")
    a = ap.parse_args()
    if a.blobs_dir:
        a.blobs += [str(p) for p in sorted(Path(a.blobs_dir).glob("blobs_*.txt")) if p.name not in a.skip]
    print("listings used: " + " ".join(Path(p).name.removeprefix("blobs_").removesuffix(".txt") for p in a.blobs))
    known = load(a.blobs)
    broad = known | load(a.broad)
    ex = collections.defaultdict(list)
    for s in a.exclude:
        n, _, g = s.partition("=")
        ex[n].append(g)
    tot = collections.Counter()
    unrec = collections.defaultdict(list)
    archive = []
    for spec in a.lane:
        name, d = spec.split("=", 1)
        root = Path(d)
        files = [f for f in sorted(root.rglob("*.py")) if "__pycache__" not in f.parts]
        tot[f"{name}:files"] += len(files)
        for f in files:
            data = f.read_bytes()
            rel = f.relative_to(root).as_posix()
            bid = blob_id(data)
            if any(fnmatch.fnmatch(rel, g) for g in ex.get(name, [])):
                tot["excluded"] += 1
                if bid in known:
                    tot["excluded_recognised_own"] += 1
                elif bid in broad:
                    tot["excluded_recognised_broad_only"] += 1
                else:
                    tot["excluded_unrecognised"] += 1
                    unrec[(name, rel.split("/", 1)[0])].append(rel)
                continue
            if bid in known:
                tot["copies"] += 1
                continue
            text = data.decode("utf-8", errors="replace")
            if SECRET.search(text) or emails(text):
                tot["refused"] += 1
                print(f"REFUSED {name}: {rel}")
                continue
            tot["archive"] += 1
            archive.append((name, rel, bid))
    files = sum(v for k, v in tot.items() if k.endswith(":files"))
    print(f"listings={len(a.blobs)} ids={len(known)} broad_extra={len(broad) - len(known)}")
    print(f"TOTAL archive={tot['archive']} left-out-copies={tot['copies']} excluded={tot['excluded']} refused={tot['refused']} of {files} files "
          f"({', '.join(f'{k}={v}' for k, v in tot.items() if k.endswith(':files'))})")
    print(f"excluded by content: recognised(own listings)={tot['excluded_recognised_own']} recognised(broad only)={tot['excluded_recognised_broad_only']} unrecognised={tot['excluded_unrecognised']}")
    for (name, top), rels in sorted(unrec.items()):
        print(f"   unrecognised {name}:{top}/  {len(rels)}")
        for r in rels[: a.show_unrecognised]:
            print(f"      {r}")
    if a.list_archive:
        for name, rel, bid in archive:
            print(f"ARCHIVE {name}: {rel} {bid[:12]}")


if __name__ == "__main__":
    sys.exit(main())
