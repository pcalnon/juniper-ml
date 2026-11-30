#!/usr/bin/env python3
"""
Re-cut ruling 50's two shared docs over a newer main: re-apply its edits to main's copies, renumbering its version.

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 19)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- rebuilt juniper-ml#2715's CHANGELOG.md and docs/REFERENCE.md after main moved under it
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-30_flood4_s19_build_small_prs.py (the same renumbering, for ruling 52's PRs)

Why
---
juniper-ml#2715 went DIRTY: two pull requests from other arcs moved ``docs/REFERENCE.md`` from 0.6.89 to 0.6.91, so its
own 0.6.90 stamps and Version History row collided. The validated content is unchanged; only its version and position
must follow main. This re-applies each block the change edited, as an exact block that must occur once in main's copy,
stamps the next patch version, and puts the change's history row after main's newest.

What it does
------------
For each of ``CHANGELOG.md`` and ``docs/REFERENCE.md``: compares ``--old-base`` (the main the change was built on) with
``--change`` (the validated files) line by line. Each replaced block must occur exactly once, contiguously, in
``--new-base`` (main now) and is replaced there. Inserted blocks are inserted after the line that preceded them in the
old base, which must also occur exactly once. REFERENCE.md's header and footer stamps are not copied: they become the
next patch after new main's, with ``--date``, and the change's history row is renumbered to it and placed after new
main's newest row. Every ``(OLD_VERSION)`` mention in the change's CHANGELOG entry is renumbered too. Writes the two files
to ``--out`` and prints what it did; exit 1 (writing nothing) if any block does not match exactly once.

Usage
-----
    python3 util/ad-hoc/2026-11-30_flood4_s19_r50_recut.py --old-base DIR --change DIR --new-base DIR --out DIR --date YYYY-MM-DD
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

STAMP_HEAD = re.compile(r"^\*\*(Version|Last Updated):\*\* ")


def find_block(lines: list[str], block: list[str]) -> list[int]:
    n = len(block)
    return [i for i in range(len(lines) - n + 1) if lines[i : i + n] == block]


def rebuild(old: list[str], change: list[str], new: list[str], skip_line) -> tuple[list[str], list[str], list[tuple[str, int]]]:
    out = list(new)
    inserts: list[tuple[str, int]] = []
    notes: list[str] = []
    ops = difflib.SequenceMatcher(a=old, b=change, autojunk=False).get_opcodes()
    for tag, i1, i2, j1, j2 in ops:
        if tag == "equal":
            continue
        old_block, new_block = old[i1:i2], change[j1:j2]
        if old_block and all(skip_line(line) for line in old_block):
            notes.append(f"skipped stamp block at old line {i1 + 1}")
            continue
        if tag == "replace":
            hits = find_block(out, old_block)
            if len(hits) != 1:
                raise SystemExit(f"replace block at old line {i1 + 1} found {len(hits)} times in new base")
            out[hits[0] : hits[0] + len(old_block)] = new_block
            notes.append(f"replaced {len(old_block)} line(s) at old line {i1 + 1}")
        elif tag == "insert":
            # Anchor on the shortest run of preceding lines (up to 6) that occurs exactly once in the new base.
            for k in range(1, 7):
                context = old[max(0, i1 - k) : i1]
                hits = find_block(out, context)
                if len(hits) == 1:
                    break
            else:
                raise SystemExit(f"insert anchor before old line {i1 + 1} is not unique in the new base with up to 6 lines of context")
            at = hits[0] + len(context)
            inserts.append(("\n".join(new_block), at))
            out[at:at] = new_block
            notes.append(f"inserted {len(new_block)} line(s) after old line {i1} ({k}-line anchor)")
        else:
            raise SystemExit(f"unexpected {tag} block at old line {i1 + 1}")
    return out, notes, inserts


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    for name in ("--old-base", "--change", "--new-base", "--out"):
        ap.add_argument(name, required=True, type=Path)
    ap.add_argument("--date", required=True)
    args = ap.parse_args()
    rd = lambda base, rel: (base / rel).read_text(encoding="utf-8").split("\n")  # noqa: E731

    ref = "docs/REFERENCE.md"
    old_ver = re.search(r"\*\*Version:\*\* (\d+\.\d+\.\d+)", (args.change / ref).read_text(encoding="utf-8")).group(1)
    new_main_ver = re.search(r"\*\*Version:\*\* (\d+)\.(\d+)\.(\d+)", (args.new_base / ref).read_text(encoding="utf-8"))
    major, minor, patch = (int(x) for x in new_main_ver.groups())
    main_ver = f"{major}.{minor}.{patch}"
    target = f"{major}.{minor}.{patch + 1}"

    change_rows = [line for line in rd(args.change, ref) if line.startswith(f"| {old_ver} ")]
    if len(change_rows) != 1:
        raise SystemExit(f"the change's own history row {old_ver} found {len(change_rows)} times in the change")
    out, notes, _ = rebuild(rd(args.old_base, ref), rd(args.change, ref), rd(args.new_base, ref), lambda line: bool(STAMP_HEAD.match(line)))
    rows = [k for k, line in enumerate(out) if line == change_rows[0]]  # main may hold a row of the same number
    if len(rows) != 1:
        raise SystemExit(f"change's history row {old_ver} found {len(rows)} times after the rebuild")
    row = out.pop(rows[0]).replace(f"| {old_ver}  | ", f"| {target}  | ", 1).replace(f"| {old_ver} | ", f"| {target} | ", 1)
    main_rows = [k for k, line in enumerate(out) if line.startswith(f"| {main_ver} ") and line.count("|") >= 4]
    if len(main_rows) != 1:
        raise SystemExit(f"new main's history row {main_ver} found {len(main_rows)} times")
    out.insert(main_rows[0] + 1, row)
    text = "\n".join(out)
    for old_stamp, new_stamp in (
        (re.compile(r"\*\*Version:\*\* \d+\.\d+\.\d+\n\*\*Status:\*\* Active\n\*\*Last Updated:\*\* \d{4}-\d{2}-\d{2}"), f"**Version:** {target}\n**Status:** Active\n**Last Updated:** {args.date}"),
        (re.compile(r"\*\*Last Updated:\*\* \d{4}-\d{2}-\d{2}\n\*\*Version:\*\* \d+\.\d+\.\d+\n\*\*Maintainer:\*\*"), f"**Last Updated:** {args.date}\n**Version:** {target}\n**Maintainer:**"),
    ):
        text, n = old_stamp.subn(new_stamp, text)
        if n != 1:
            raise SystemExit(f"REFERENCE.md stamp matched {n} times")
    results = {ref: text}
    print(f"{ref}: {old_ver} -> {target} (main is {main_ver}); " + "; ".join(notes))

    cl = "CHANGELOG.md"
    out, notes, _ = rebuild(rd(args.old_base, cl), rd(args.change, cl), rd(args.new_base, cl), lambda line: False)
    text = "\n".join(out)
    mentions = text.count(f"(`docs/REFERENCE.md` ({old_ver})") + text.count(f"`docs/REFERENCE.md` ({old_ver})")
    text = text.replace(f"`docs/REFERENCE.md` ({old_ver})", f"`docs/REFERENCE.md` ({target})")
    results[cl] = text
    print(f"{cl}: " + "; ".join(notes) + f"; renumbered {mentions} REFERENCE.md version mention(s)")

    for rel, body in results.items():
        dest = args.out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(body, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
