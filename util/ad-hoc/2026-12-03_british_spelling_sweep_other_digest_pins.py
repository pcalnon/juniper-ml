#!/usr/bin/env python3
"""
Look for pins of a sweep's changed files by digests the sweep tool's hash_pins does not compute.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc — investigation (read-only over the tree)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-28_british_spelling_sweep.py (hash_pins, pin_digests: four sha256 text forms);
         util/ad-hoc/2026-11-30_british_spelling_sweep_build_pinned.py (the pinned list); part 4 of the sweep
         (prompts/, juniper-ml#2762), whose 210 changed files this found recorded nowhere

hash_pins finds a document whose sha256 (in full, or 8+ hex digits of one of four text forms) another tracked file
records. A record could instead hold the file's git blob id, or its SHA-1, MD5 or SHA-512. For each file a sweep
manifest lists, this computes those four digests of the file as it stands and without its trailing newlines, and
looks for any run of 8+ hex digits that starts one of them in every tracked text file (tmp/ excluded by name, as the
Overtoad's ruling on counting scripts requires). Run it on the UNCONVERTED tree, as the pin census is.

Usage:
    python3 util/ad-hoc/2026-12-03_british_spelling_sweep_other_digest_pins.py MANIFEST_TSV
MANIFEST_TSV is a sweep apply's manifest.tsv (first column: path). Exit 0 when no file is pinned so, 1 otherwise.
"""

from __future__ import annotations

import hashlib
import re
import subprocess  # nosec B404 - git ls-files only
import sys
from pathlib import Path

MAX_HOLDER_BYTES = 50_000_000
HEX_RUN = re.compile(rb"(?<![0-9A-Fa-f])[0-9A-Fa-f]{8,128}(?![0-9A-Fa-f])")


def digests(data: bytes) -> list[tuple[str, str]]:
    """(kind, hex digest) for each form of the file a record might pin: as it stands, and without trailing newlines."""
    out = []
    for form in {data, data.rstrip(b"\n")}:
        blob = hashlib.sha1(b"blob %d\0" % len(form) + form, usedforsecurity=False).hexdigest()
        out += [
            ("git-blob", blob),
            ("sha1", hashlib.sha1(form, usedforsecurity=False).hexdigest()),
            ("md5", hashlib.md5(form, usedforsecurity=False).hexdigest()),
            ("sha512", hashlib.sha512(form).hexdigest()),
        ]
    return out


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__.split("Usage:")[1].strip(), file=sys.stderr)
        return 2
    repo = Path.cwd()
    rows = [line.split("\t") for line in Path(argv[0]).read_text(encoding="utf-8").splitlines()[1:] if line]
    by_prefix: dict[str, list[tuple[str, str, str]]] = {}
    for row in rows:
        for kind, digest in digests((repo / row[0]).read_bytes()):
            by_prefix.setdefault(digest[:8], []).append((row[0], kind, digest))
    listing = subprocess.run(["git", "ls-files", "-z"], cwd=repo, check=True, capture_output=True).stdout  # nosec B603 B607
    hits = 0
    for name in listing.decode("utf-8").split("\0"):
        path = repo / name
        if not name or "tmp" in name.split("/")[:-1] or path.is_symlink() or not path.is_file():
            continue
        if path.stat().st_size > MAX_HOLDER_BYTES:
            continue
        for match in HEX_RUN.finditer(path.read_bytes()):
            run = match.group().decode("ascii").lower()
            for pinned, kind, digest in by_prefix.get(run[:8], ()):
                if digest.startswith(run):
                    hits += 1
                    print(f"PINNED? {pinned} [{kind}] recorded in {name}: {run}")
    print(f"files {len(rows)}; pins by other digests: {hits}")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
