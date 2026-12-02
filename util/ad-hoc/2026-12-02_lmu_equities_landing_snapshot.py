#!/usr/bin/env python3
"""
Build the landing snapshot of the LMU x equities study for the secret scans, and plan its signed-commit batches.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-02
Status: ad-hoc -- landing (LMU equities skill study)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md; util/open_signed_pr.py;
         util/push_signed_commit.py; util/ad-hoc/2026-10-04_gitleaks_zero_rule_probe.py (the pre-push gate)

Input: a list of ``LOCAL_PATH:REPO_PATH`` pairs (one per line; ``#`` comments allowed), the files the PR will hold.

``snapshot OUT_DIR``: write a scannable text copy of every file under ``OUT_DIR/<repo path>``:
  * a text file is copied as is (its long lines folded, see below);
  * ``*.gz`` is decompressed to ``<repo path>.decompressed``;
  * ``*.tar.gz`` members are extracted (regular files only) under ``<repo path>.members/``;
  * ``*.png`` is skipped and listed (an image; it lands as a Git LFS pointer).
  Lines over 20,000 bytes (the gate refuses them) are folded after ``, `` and ``; `` -- separators no token contains --
  into lines of at most 4,000 bytes. A NUL byte or a non-UTF-8 file is reported and not copied.

``plan``: print the batches as JSON: files in list order, each batch at most ``--max-bytes`` (default 300,000) of
raw file bytes, a file larger than that alone in its own batch, PNGs in a final LFS batch.

Standard library only. Usage:
    python3 util/ad-hoc/2026-12-02_lmu_equities_landing_snapshot.py --list FILES.txt snapshot tmp/land/scan
    python3 util/ad-hoc/2026-12-02_lmu_equities_landing_snapshot.py --list FILES.txt plan --max-bytes 300000
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
import sys
import tarfile

FOLD_AT = 4000
LIMIT = 20000


def read_pairs(path: str) -> list[tuple[str, str]]:
    pairs = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            local, repo = line.split(":", 1)
            pairs.append((local, repo))
    return pairs


def fold(text: str) -> str:
    out = []
    for line in text.split("\n"):
        while len(line.encode()) > LIMIT:
            cut = -1
            for sep in (", ", "; "):
                pos = line.rfind(sep, 0, FOLD_AT)
                cut = max(cut, pos)
            if cut <= 0:
                cut = FOLD_AT
            else:
                cut += 2
            out.append(line[:cut])
            line = line[cut:]
        out.append(line)
    return "\n".join(out)


def write_text(dest: str, data: bytes, problems: list[str], label: str) -> None:
    if b"\0" in data:
        problems.append(f"NUL byte: {label}")
        return
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        problems.append(f"not UTF-8: {label}")
        return
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w") as fh:
        fh.write(fold(text))


def cmd_snapshot(pairs: list[tuple[str, str]], out: str) -> int:
    problems: list[str] = []
    skipped: list[str] = []
    n = 0
    for local, repo in pairs:
        dest = os.path.join(out, repo)
        if repo.endswith(".png"):
            skipped.append(repo)
            continue
        if repo.endswith(".tar.gz"):
            with tarfile.open(local, "r:gz") as tf:
                for m in tf.getmembers():
                    if not m.isfile():
                        continue
                    fh = tf.extractfile(m)
                    if fh is None:
                        continue
                    write_text(os.path.join(dest + ".members", m.name), fh.read(), problems, f"{repo}!{m.name}")
                    n += 1
            continue
        if repo.endswith(".gz"):
            with gzip.open(local, "rb") as fh:
                write_text(dest + ".decompressed", fh.read(), problems, repo)
            n += 1
            continue
        with open(local, "rb") as fh:
            write_text(dest, fh.read(), problems, repo)
        n += 1
    print(f"snapshot: {n} text file(s) under {out}; skipped (images, land as LFS pointers): {len(skipped)}")
    for s in skipped:
        print(f"  skipped {s}")
    for p in problems:
        print(f"  PROBLEM {p}")
    return 1 if problems else 0


def cmd_plan(pairs: list[tuple[str, str]], max_bytes: int) -> int:
    batches: list[list[dict]] = []
    cur: list[dict] = []
    size = 0
    lfs = []
    for local, repo in pairs:
        b = os.path.getsize(local)
        entry = {"local": local, "repo": repo, "bytes": b}
        if repo.endswith(".png"):
            lfs.append(entry)
            continue
        if b > max_bytes:
            batches.append([entry])
            continue
        if cur and size + b > max_bytes:
            batches.append(cur)
            cur, size = [], 0
        cur.append(entry)
        size += b
    if cur:
        batches.append(cur)
    plan = {"batches": [{"n": i + 1, "bytes": sum(e["bytes"] for e in bt), "files": bt} for i, bt in enumerate(batches)], "lfs": lfs}
    json.dump(plan, sys.stdout, indent=1)
    print()
    return 0


ORDER = ("notes/", "prompts/", "util/experiments/", "util/ad-hoc/", "reports/")
BIG_LAST = ("s1_ofat", "g02_prototypes", "g03_volatility_control_trends", "g04_std_guard_abstain", "g05_clamp")


def cmd_order(status: str, overrides: list[str], out: str) -> int:
    """Write the LOCAL:REPO list from `git status --porcelain --untracked-files=all` output: the note, prompts, suites
    and scripts first (the PR's opening commit), then the evidence, the five large results files, then the PNGs."""
    over = dict(o.split("=", 1) for o in overrides)
    paths = []
    with open(status) as fh:
        for line in fh:
            if line.startswith("?? "):
                paths.append(line[3:].rstrip("\n"))
            elif line.strip():
                print(f"REFUSED: a tracked change is in the status list: {line.rstrip()}", file=sys.stderr)
                return 1

    def key(p: str):
        group = next((i for i, pre in enumerate(ORDER) if p.startswith(pre)), len(ORDER))
        readme = 0 if p.endswith("skill-study/README.md") else 1
        big = 1 if any(p.endswith(f"results/{b}.jsonl.gz") for b in BIG_LAST) else 0
        png = 1 if p.endswith(".png") else 0
        return (png, big, group, readme, p)

    with open(out, "w") as fh:
        for p in sorted(paths, key=key):
            fh.write(f"{over.get(p, p)}:{p}\n")
    print(f"{len(paths)} path(s) -> {out}; overridden: {sorted(over)}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", required=True, help="the LOCAL:REPO list (written by `order`, read by the others)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("order")
    o.add_argument("--status", required=True)
    o.add_argument("--override", action="append", default=[], metavar="REPO_PATH=LOCAL_PATH")
    s = sub.add_parser("snapshot")
    s.add_argument("out")
    p = sub.add_parser("plan")
    p.add_argument("--max-bytes", type=int, default=300000)
    args = ap.parse_args()
    if args.cmd == "order":
        return cmd_order(args.status, args.override, args.list)
    pairs = read_pairs(args.list)
    if args.cmd == "snapshot":
        return cmd_snapshot(pairs, args.out)
    return cmd_plan(pairs, args.max_bytes)


if __name__ == "__main__":
    raise SystemExit(main())
