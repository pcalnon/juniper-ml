#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-24
# Status      : ad-hoc — provenance copy of Phase 16's review lanes' probes; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Copy Phase 16's review lanes' own Python probes out of their scratch into ``util/ad-hoc/``, one round at a time.

Phase 16 of ``notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`` rests in part on what its review
lanes executed. To round 7 their scratch directories were tmpfs, which a reboot deletes; from round 8 they are the
worktree's gitignored ``tmp/`` (the owner's 2026-10-26 directive), which ``git worktree remove`` deletes. So each
lane's own ``.py`` files are copied here with a provenance header, their content otherwise unchanged. This is
``2026-10-10_archive_phase12_lane_probes.py``'s procedure with one change: the lanes' copies of repository files are
left out by content, not by a hand-kept list.

- **Copies are left out.** A file is a copy when its git blob id (``sha1(b"blob <len>\\0" + content)``) appears in
  any listing passed with ``--blobs``. Each listing is the output of a plain
  ``git ls-tree -r <commit> --format='%(objectname) %(path)'``, of juniper-ml or of canopy, made beforehand. A lane's
  modified copy of a repository file is its own, and is copied.
- **Only ``.py`` files are copied.** A shell helper would fall under this repository's shellcheck hook.
- **``--exclude NAME=GLOB``** (repeatable) leaves out a lane's files whose path relative to its directory matches the
  glob. It is for copies the blob listings cannot see: a lane's reconstruction of another file, or its extraction of
  a commit no listing covers. Round 2 was the first to need it.
- **Refusals.** A candidate holding a secret shape, or an e-mail address other than a ``noreply`` one, is refused,
  and the run stops before writing anything.
- **No overwrites.** A target that already exists is refused.

Targets are ``util/ad-hoc/<date>_phase16_r<round>_<lane>_<path with / as _>``.

    python3 util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py --round 1 \\
        --lane a=<scratch>/lane16PA="Lane 16P-A (replay and re-derivation)" \\
        --blobs <listing> [--blobs <listing> ...] [--date 2026-10-24] [--dry-run]
"""
import argparse
import fnmatch
import hashlib
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
SECRET = re.compile(r"(ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|xox[abprs]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16}|pypi-[A-Za-z0-9_-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
EMAIL = re.compile(r"\b([A-Za-z0-9._%+-]+)@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,})\b")
HEXISH = re.compile(r"^[0-9a-f]{16,}")


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def load_blobs(paths):
    ids = set()
    for p in paths:
        for line in Path(p).read_text(encoding="utf-8").splitlines():
            if line.strip():
                ids.add(line.split(" ", 1)[0])
    return ids


def emails(text):
    """E-mail-shaped tokens, minus ``noreply`` ones and dash's ``output@<sha256>`` callback ids."""
    out = []
    for m in EMAIL.finditer(text):
        local, domain = m.group(1), m.group(2)
        if local.lower().endswith("noreply") or HEXISH.match(domain):
            continue
        out.append(m.group(0))
    return out


def header(date, round_no, lane, label, rel):
    return (
        f"# Archived {date}: Phase 16 review, round {round_no}, {label} (lane '{lane}').\n"
        # Rounds 1 to 7's lanes worked in a tmpfs scratchpad; from round 8 they work in the worktree's gitignored tmp/
        # (the owner's 2026-10-26 directive), so the word is kept only where it was true and old headers still rebuild.
        f"# Its own probe, copied from the lane's {'tmpfs ' if int(str(round_no).lstrip('r')) <= 7 else ''}scratch path '{rel}'; content unchanged below this header.\n"
        f"# Paths and ports inside are the lane's own. Archived by util/ad-hoc/{Path(__file__).name}.\n"
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--round", type=int, required=True)
    ap.add_argument("--lane", action="append", required=True, help="NAME=DIR=LABEL")
    ap.add_argument("--blobs", action="append", required=True)
    ap.add_argument("--exclude", action="append", default=[], help="NAME=GLOB, relative to the lane's directory")
    ap.add_argument("--date", default="2026-10-24")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    known = load_blobs(args.blobs)
    excludes = {}
    for spec in args.exclude:
        lane, _, glob = spec.partition("=")
        excludes.setdefault(lane, []).append(glob)
    plan, refused, copies, excluded = [], [], [], []
    for spec in args.lane:
        name, d, label = spec.split("=", 2)
        root = Path(d)
        if not root.is_dir():
            print(f"REFUSE: lane '{name}' directory missing: {root}", file=sys.stderr)
            return 2
        for f in sorted(root.rglob("*.py")):
            if "__pycache__" in f.parts:
                continue
            data = f.read_bytes()
            rel = f.relative_to(root).as_posix()
            if any(fnmatch.fnmatch(rel, g) for g in excludes.get(name, [])):
                excluded.append((name, rel))
                continue
            if blob_id(data) in known:
                copies.append((name, rel))
                continue
            text = data.decode("utf-8", errors="replace")
            bad = []
            if SECRET.search(text):
                bad.append("secret-shape")
            if emails(text):
                bad.append(f"email-shape x{len(emails(text))}")
            if bad:
                refused.append((name, rel, bad))
                continue
            target = OUT / f"{args.date}_phase16_r{args.round}_{name}_{rel.replace('/', '_')}"
            if target.exists():
                refused.append((name, rel, [f"target exists: {target.name}"]))
                continue
            plan.append((name, label, rel, text, target))

    for name, rel in copies:
        print(f"COPY (left out)  {name}: {rel}")
    for name, rel in excluded:
        print(f"EXCLUDED         {name}: {rel}")
    for name, rel, why in refused:
        print(f"REFUSED          {name}: {rel}: {', '.join(why)}")
    for name, _label, rel, _text, target in plan:
        print(f"ARCHIVE          {name}: {rel} -> {target.name}")
    print(f"TOTAL archive={len(plan)} left-out-copies={len(copies)} excluded={len(excluded)} refused={len(refused)}")
    if refused:
        print("Nothing written: resolve the refusals first.", file=sys.stderr)
        return 1
    if args.dry_run:
        return 0
    for name, label, rel, text, target in plan:
        body = text
        shebang = ""
        if body.startswith("#!"):
            first, _, body = body.partition("\n")
            shebang = first + "\n"
        target.write_text(shebang + header(args.date, args.round, name, label, rel) + body, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
