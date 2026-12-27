#!/usr/bin/env python3
"""Inventory one repo's tmp/: size, age, who cites each entry, and which live process holds it.

Project:     juniper-ml
Sub-Project: ad-hoc tooling
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-27
Status:      ad-hoc, investigation
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-26_backup-excludes-followups-tmp-hygiene.md (items 1, 2);
             notes/JUNIPER_2026-10-26_JUNIPER-ECOSYSTEM_REPO-TMP-DIRECTORY-CONVENTION.md (the retention rule)

Since juniper-ml#3155 no backup archives a repo's tmp/, and juniper-ml's had reached about 40 GB. The retention rule
keeps a tmp/ file until no work arc needs it, so nothing is deleted on size alone. This script gathers what a person
needs to decide: it reads and never deletes.

Scope (the counting-script ruling of 2026-10-26): sizes and ages cover the named tmp/ ALONE. Citations are searched
in the roots given with --cite-root, each with its own tmp/ excluded.

For every top-level entry of tmp/ it records:
- disk usage (du -sxk), with a per-call timeout: a recursive du over all of juniper-ml's tmp/ took over ten minutes;
- the entry's own mtime, and its type;
- the files under the citation roots that name it;
- the live processes whose cwd, command line or open files are under it (/proc; this user's processes only).

Entries that tempfile or mktemp made are folded into families (cascor-test-snapshots-<random>, tmp<random>, uv-setuptools-<n>.lock, ...), one row
per family of --family-min members or more. A family row's `newest` is its youngest member's mtime.

Output: a TSV sorted by size, largest first. Columns: kib, count, newest, oldest, type, name, live, cited_by.

Usage: python3 util/ad-hoc/2026-12-27_tmp_inventory.py --tmp-dir REPO/tmp --out OUT.tsv [--cite-root DIR ...]
"""

import argparse
import collections
import concurrent.futures
import csv
import os
import pathlib
import re
import stat
import subprocess
import sys
import time

MKDTEMP_BARE = re.compile(r"^tmp[a-z0-9_]{8}$")
MKDTEMP_SUFFIX = re.compile(r"^(?P<prefix>.+?[-_.])(?P<random>[A-Za-z0-9_]{6,10})(?P<ext>(\.[A-Za-z0-9]+)?)$")
NUMBERED = re.compile(r"[0-9a-f]{12,}|\d{4,}")
BATCH = 200
MIN_BARE_PATTERN = 10
CITED_SHOWN = 6


def family_key(name: str) -> str:
    """The name with its random or numbered part replaced, so siblings from one maker share a key."""
    if MKDTEMP_BARE.match(name):
        return "tmp<random>"
    match = MKDTEMP_SUFFIX.match(name)
    if match and not match.group("random").isdigit():  # all digits are a date or a pid, not a random suffix
        return f"{match.group('prefix')}<random>{match.group('ext')}"
    return NUMBERED.sub("<n>", name)


def du_kib(tmp_dir: pathlib.Path, names: list[str], timeout: float) -> dict[str, int | None]:
    """Disk usage of each name in KiB; None for the names of a call that timed out or failed."""
    try:
        done = subprocess.run(["du", "-sxk", "--", *names], cwd=tmp_dir, capture_output=True, text=True, timeout=timeout, check=False)
    except subprocess.TimeoutExpired:
        return dict.fromkeys(names)
    sizes: dict[str, int | None] = dict.fromkeys(names)
    for line in done.stdout.splitlines():
        kib, _, name = line.partition("\t")
        if name in sizes and kib.isdigit():
            sizes[name] = int(kib)
    return sizes


def live_holders(tmp_dir: pathlib.Path) -> dict[str, set[str]]:
    """Top-level entry -> the "pid:comm" of each live process with a cwd, argument or open file under it."""
    root = str(tmp_dir.resolve()) + os.sep
    holders: dict[str, set[str]] = collections.defaultdict(set)
    for proc in pathlib.Path("/proc").iterdir():
        if not proc.name.isdigit() or int(proc.name) == os.getpid():
            continue
        paths: list[str] = []
        comm = "?"
        try:
            paths.extend(arg for arg in (proc / "cmdline").read_bytes().decode(errors="replace").split("\0") if arg)
            comm = (proc / "comm").read_text().strip()
            paths.append(os.readlink(proc / "cwd"))
            paths.extend(os.readlink(fd) for fd in (proc / "fd").iterdir())
        except OSError:  # gone, or another user's: keep what was readable
            pass
        for path in paths:
            for hit in re.finditer(re.escape(root) + r"([^/\s:=,]+)", path):
                holders[hit.group(1)].add(f"{proc.name}:{comm}")
    return holders


def citations(singles: list[str], families: list[str], roots: list[pathlib.Path]) -> dict[str, set[str]]:
    """Entry or family -> the files under the citation roots that name it. One rg pass per root.

    A long single name is searched bare; a short one, and a family's fixed prefix, only after "tmp/".
    """
    patterns = {(name if len(name) >= MIN_BARE_PATTERN else f"tmp/{name}"): name for name in singles}
    patterns.update({"tmp/" + key.split("<", 1)[0]: key for key in families})
    cited: dict[str, set[str]] = collections.defaultdict(set)
    if not patterns:
        return cited
    automaton = re.compile("|".join(re.escape(pattern) for pattern in sorted(patterns, key=len, reverse=True)))
    for root in roots:
        done = subprocess.run(["rg", "--no-messages", "-F", "-l", "-f", "-", "--glob", "!tmp/", "--", str(root)], input="\n".join(patterns), capture_output=True, text=True, check=False)
        for file_name in done.stdout.splitlines():
            try:
                text = pathlib.Path(file_name).read_text(errors="replace")
            except OSError:
                continue
            for hit in set(automaton.findall(text)):
                cited[patterns[hit]].add(file_name)
    return cited


def stamp(epoch: float) -> str:
    return time.strftime("%Y-%m-%d", time.localtime(epoch))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tmp-dir", type=pathlib.Path, required=True)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--cite-root", type=pathlib.Path, action="append", default=[], help="a directory or file to search for citations; repeatable")
    parser.add_argument("--timeout", type=float, default=300.0, help="seconds allowed to each du call")
    parser.add_argument("--family-min", type=int, default=5)
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()

    tmp_dir: pathlib.Path = args.tmp_dir.resolve()
    if tmp_dir.name != "tmp" or not tmp_dir.is_dir():
        parser.error(f"--tmp-dir must be a directory named tmp: {tmp_dir}")

    entries: dict[str, os.stat_result] = {}
    for entry in os.scandir(tmp_dir):
        entries[entry.name] = entry.stat(follow_symlinks=False)

    by_key: dict[str, list[str]] = collections.defaultdict(list)
    for name in entries:
        by_key[family_key(name)].append(name)
    families = {key: sorted(members) for key, members in by_key.items() if len(members) >= args.family_min}
    singles = sorted(name for key, members in by_key.items() if key not in families for name in members)

    calls: list[list[str]] = [[name] for name in singles]
    for members in families.values():
        calls.extend(members[start : start + BATCH] for start in range(0, len(members), BATCH))
    sizes: dict[str, int | None] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for result in pool.map(lambda names: du_kib(tmp_dir, names, args.timeout), calls):
            sizes.update(result)

    holders = live_holders(tmp_dir)
    cited = citations(singles, list(families), args.cite_root) if args.cite_root else {}

    rows: list[dict[str, object]] = []
    for name in singles:
        mode = entries[name].st_mode
        kind = "dir" if stat.S_ISDIR(mode) else "link" if stat.S_ISLNK(mode) else "file"
        rows.append({"kib": sizes[name], "count": 1, "newest": stamp(entries[name].st_mtime), "oldest": stamp(entries[name].st_mtime), "type": kind, "name": name, "live": sorted(holders.get(name, ())), "cited_by": sorted(cited.get(name, ()))})
    for key, members in families.items():
        known = [sizes[name] for name in members if sizes[name] is not None]
        mtimes = [entries[name].st_mtime for name in members]
        live = sorted({f"{name}<-{holder}" for name in members for holder in holders.get(name, ())})
        rows.append({"kib": sum(known) if len(known) == len(members) else None, "count": len(members), "newest": stamp(max(mtimes)), "oldest": stamp(min(mtimes)), "type": "family", "name": key, "live": live, "cited_by": sorted(cited.get(key, ()))})

    rows.sort(key=lambda row: (-(row["kib"] if row["kib"] is not None else 1 << 62), row["name"]))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["kib", "count", "newest", "oldest", "type", "name", "live", "cited_by"])
        for row in rows:
            cited_by = row["cited_by"][:CITED_SHOWN] + ([f"(+{len(row['cited_by']) - CITED_SHOWN} more)"] if len(row["cited_by"]) > CITED_SHOWN else [])
            writer.writerow(["TIMEOUT" if row["kib"] is None else row["kib"], row["count"], row["newest"], row["oldest"], row["type"], row["name"], " ".join(row["live"]), " ".join(cited_by)])

    total = sum(row["kib"] for row in rows if row["kib"] is not None)
    unsized = sum(1 for row in rows if row["kib"] is None)
    print(f"{tmp_dir}: {len(entries)} entries in {len(rows)} rows, {total / 1048576:.1f} GiB sized, {unsized} rows timed out, {sum(1 for row in rows if row['live'])} rows held by a live process")
    return 0


if __name__ == "__main__":
    sys.exit(main())
