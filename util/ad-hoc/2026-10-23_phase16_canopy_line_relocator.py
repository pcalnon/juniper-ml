#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-23
# Status      : ad-hoc — Phase 16's line-reference relocator; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Relocate canopy line references from one commit to another through a zero-context diff.

Phase 16 of the canopy E2E ledger ports a text whose canopy line references were read at ``25c5c887``
(canopy#731's merge, 2026-10-10). The text keeps those references; this tool says, for each one, where the
same lines are at a later commit and whether any hunk of the diff touched them, so a reference that only
moved can be cited at the later commit and a touched one is re-read by hand.

It reads two files, made beforehand with plain commands:

  * ``--diff``: ``git -C <canopy> diff -U0 <old> <new> -- <paths>``;
  * ``--text``: the markdown to scan.

A reference is a backticked ``<file>:<a>[-<b>]``, or a bare ``:<a>[-<b>]`` that inherits the last file named
in the same paragraph (a blank line or a new top-level bullet ends a paragraph). A reference followed, in the
same parenthesis, by `` at `<rev>` `` with a revision other than ``--old-label`` is listed as SKIPPED: it was
read at another commit and is not this tool's to move. A file the diff does not name is UNCHANGED between the
two commits, so its lines stand.

For each reference it prints one JSON line: the file, the old range, the status (MOVED, UNCHANGED, TOUCHED,
SKIPPED or UNKNOWN-FILE), the new range when one exists, and 60 characters of context either side.

    python3 util/ad-hoc/2026-10-23_phase16_canopy_line_relocator.py --diff D --text T [--old-label 25c5c887] [--self-test]

``--self-test`` runs known answers for the hunk arithmetic (an insertion, a deletion, a replacement, a line
inside a hunk) and exits 0 only if every one passes.
"""
import argparse
import json
import re
import sys
from pathlib import Path

HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
FILE_HDR = re.compile(r"^\+\+\+ b/(.+)$")
SPAN = re.compile(r"`([^`]+)`")
NAMED = re.compile(r"([\w./-]+\.(?:py|md|js|yaml|yml|toml|txt|lock|cfg|ini)):(\d+)(?:-(\d+))?")
BARE = re.compile(r"(?<![\w.]):(\d+)(?:-(\d+))?")
QUALIFIER = re.compile(r"^[^;)]{0,40}?\bat\s+`([^`]+)`")


def parse_diff(text):
    """Return {path: [(old_start, old_len, new_start, new_len), ...]} from a -U0 diff."""
    hunks, cur = {}, None
    for line in text.splitlines():
        m = FILE_HDR.match(line)
        if m:
            cur = m.group(1)
            hunks.setdefault(cur, [])
            continue
        m = HUNK.match(line)
        if m and cur is not None:
            os_, ol, ns, nl = m.groups()
            hunks[cur].append((int(os_), 1 if ol is None else int(ol), int(ns), 1 if nl is None else int(nl)))
    return hunks


def map_line(hunks, line):
    """Map an old line number through hunks: (new_line, touched)."""
    shift = 0
    for os_, ol, ns, nl in hunks:
        if ol == 0:
            # Pure insertion after old line os_.
            if os_ < line:
                shift += nl
            continue
        if os_ <= line <= os_ + ol - 1:
            return None, True
        if os_ + ol - 1 < line:
            shift += nl - ol
    return line + shift, False


def map_range(hunks, a, b):
    touched = False
    out = []
    for ln in range(a, b + 1):
        new, t = map_line(hunks, ln)
        touched = touched or t
        out.append(new)
    if touched:
        return None, True
    # A range that stayed contiguous moved as a block; one split by an insertion inside it is touched.
    if out != list(range(out[0], out[0] + len(out))):
        return None, True
    return (out[0], out[-1]), False


def resolve(name, paths):
    """Match a cited file name to a diff path by its trailing components."""
    hits = [p for p in paths if p == name or p.endswith("/" + name)]
    return hits[0] if len(hits) == 1 else (None if not hits else "AMBIGUOUS")


def scan(text, hunks, old_label):
    rows = []
    paths = list(hunks)
    for para in re.split(r"\n\s*\n|\n(?=- )", text):
        last_file = None
        for span in SPAN.finditer(para):
            body = span.group(1)
            after = para[span.end():span.end() + 60]
            q = QUALIFIER.match(after)
            rev = q.group(1) if q else None
            for m in re.finditer(r"%s|%s" % (NAMED.pattern, BARE.pattern), body):
                if m.group(1):
                    fname, a, b = m.group(1), int(m.group(2)), int(m.group(3) or m.group(2))
                    last_file = fname
                elif last_file is not None and m.group(4):
                    fname, a, b = last_file, int(m.group(4)), int(m.group(5) or m.group(4))
                else:
                    continue
                ctx_lo = max(0, span.start() - 60)
                row = {"file": fname, "old": [a, b], "rev": rev or old_label,
                       "context": " ".join(para[ctx_lo:span.end() + 60].split())}
                if rev and rev != old_label:
                    row["status"] = "SKIPPED"
                elif fname.endswith(".js"):
                    row["status"] = "SKIPPED"  # the renderer's file, not canopy's
                else:
                    path = resolve(fname, paths)
                    if path is None:
                        row["status"] = "UNCHANGED"
                        row["new"] = [a, b]
                    elif path == "AMBIGUOUS":
                        row["status"] = "UNKNOWN-FILE"
                    else:
                        new, touched = map_range(hunks[path], a, b)
                        row["path"] = path
                        if touched:
                            row["status"] = "TOUCHED"
                        else:
                            row["new"] = list(new)
                            row["status"] = "UNCHANGED" if list(new) == [a, b] else "MOVED"
                rows.append(row)
    return rows


def self_test():
    # An insertion of 2 lines after old line 10; a deletion of old lines 20-22; a replacement of old 30-31 by 4.
    hunks = [(10, 0, 11, 2), (20, 3, 21, 0), (30, 2, 30, 4)]
    cases = [
        (5, (5, False)),     # before every hunk
        (10, (10, False)),   # the insertion point itself is kept
        (11, (13, False)),   # after the insertion: +2
        (21, (None, True)),  # inside the deletion
        (25, (24, False)),   # after insertion +2 and deletion -3
        (30, (None, True)),  # inside the replacement
        (40, (41, False)),   # +2 -3 +2
    ]
    bad = [(ln, want, map_line(hunks, ln)) for ln, want in cases if map_line(hunks, ln) != want]
    rng = map_range(hunks, 12, 15)
    if rng != ((14, 17), False):
        bad.append(("range 12-15", ((14, 17), False), rng))
    rng = map_range(hunks, 9, 12)
    if rng != (None, True):
        bad.append(("range 9-12 across an insertion", (None, True), rng))
    for b in bad:
        print("FAIL", b)
    print("self-test:", "PASS" if not bad else "FAIL", f"({len(cases) + 2 - len(bad)} of {len(cases) + 2})")
    return 0 if not bad else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--diff")
    ap.add_argument("--text")
    ap.add_argument("--old-label", default="25c5c887")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not (args.diff and args.text):
        ap.error("--diff and --text are required unless --self-test")
    hunks = parse_diff(Path(args.diff).read_text(encoding="utf-8"))
    rows = scan(Path(args.text).read_text(encoding="utf-8"), hunks, args.old_label)
    for r in rows:
        print(json.dumps(r, ensure_ascii=False))
    tally = {}
    for r in rows:
        tally[r["status"]] = tally.get(r["status"], 0) + 1
    print("TOTAL", json.dumps(tally, sort_keys=True), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
