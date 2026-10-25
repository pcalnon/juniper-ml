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

<<<<<<< HEAD
A reference is a backticked ``<file>:<a>[-<b>]``, or a bare ``:<a>[-<b>]`` that inherits the file of the last
``<file>:<a>`` reference in the same paragraph (a blank line or a new top-level bullet ends a paragraph). A reference followed, in the
same parenthesis, by `` at `<rev>` `` with a revision other than ``--old-label`` is listed as SKIPPED: it was
read at another commit and is not this tool's to move. A file the diff does not name is UNCHANGED between the
two commits within the paths the diff was made over, so its lines stand.

For each reference it prints one JSON line: the file, the old range, the status (MOVED, UNCHANGED, TOUCHED,
SKIPPED, UNKNOWN-FILE, NOFILE for a bare reference with no ``<file>:<a>`` reference before it in its paragraph,
or PORT for a bare reference that is one of the arc's service ports), the new range when one exists, and 60
characters of context either side. The file attribution is a heuristic, not a parser of the
prose: a row's file and revision are to be read against its context, and a NOFILE row by hand.
=======
A reference is a backticked ``<file>:<a>[-<b>]``, or a bare ``:<a>[-<b>]`` that inherits the last file named
in the same paragraph (a blank line or a new top-level bullet ends a paragraph). A reference followed, in the
same parenthesis, by `` at `<rev>` `` with a revision other than ``--old-label`` is listed as SKIPPED: it was
read at another commit and is not this tool's to move. A file the diff does not name is UNCHANGED between the
two commits, so its lines stand.

For each reference it prints one JSON line: the file, the old range, the status (MOVED, UNCHANGED, TOUCHED,
<<<<<<< HEAD
SKIPPED or UNKNOWN-FILE), the new range when one exists, and 60 characters of context either side.
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
SKIPPED, UNKNOWN-FILE, NOFILE for a bare reference whose paragraph names no file before it, or PORT for a bare
reference that is one of the arc's service ports), the new range when one exists, and 60 characters of context
either side. The file attribution is a heuristic, not a parser of the
prose: a row's file and revision are to be read against its context, and a NOFILE row by hand.
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))

    python3 util/ad-hoc/2026-10-23_phase16_canopy_line_relocator.py --diff D --text T [--old-label 25c5c887] [--self-test]

``--self-test`` runs known answers for the hunk arithmetic (an insertion, a deletion, a replacement, a line
<<<<<<< HEAD
inside a hunk) and for the scan (an inherited file, a NOFILE reference, a port, a bare reference read at another
revision, a reference after a double-backticked span), and exits 0 only if every one passes.
=======
inside a hunk) and exits 0 only if every one passes.
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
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
<<<<<<< HEAD
<<<<<<< HEAD
# The arc's service ports: the trio (8051, 8101, 8202) and the verify legs (8052, 8053, 8058, 8059).
KNOWN_PORTS = {8051, 8052, 8053, 8058, 8059, 8101, 8202}
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
# The arc's service ports: the trio (8051, 8101, 8202) and the verify legs (8052, 8053, 8058, 8059).
KNOWN_PORTS = {8051, 8052, 8053, 8058, 8059, 8101, 8202}
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))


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
<<<<<<< HEAD
        # A double-backticked span (``x``) would shift the single-backtick pairing for the rest of the paragraph and
        # hide its references (round 2 of Phase 16's review, Lane 16P-R2A, found three hidden that way).
        para = re.sub(r"``([^`]+)``", r"`\1`", para)
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
        last_file = None
        for span in SPAN.finditer(para):
            body = span.group(1)
            after = para[span.end():span.end() + 60]
            q = QUALIFIER.match(after)
            rev = q.group(1) if q else None
            for m in re.finditer(r"%s|%s" % (NAMED.pattern, BARE.pattern), body):
<<<<<<< HEAD
<<<<<<< HEAD
                ctx_lo = max(0, span.start() - 60)
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
                ctx_lo = max(0, span.start() - 60)
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
                if m.group(1):
                    fname, a, b = m.group(1), int(m.group(2)), int(m.group(3) or m.group(2))
                    last_file = fname
                elif last_file is not None and m.group(4):
                    fname, a, b = last_file, int(m.group(4)), int(m.group(5) or m.group(4))
<<<<<<< HEAD
<<<<<<< HEAD
                elif m.group(4):
                    # A bare reference with no file:line reference before it in its paragraph: reported, never dropped
=======
                elif m.group(4):
                    # A bare reference with no file named before it in its paragraph: reported, never dropped
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
                    # (round 1 of Phase 16's review, Lane 16P-A, found twelve such references the first version skipped).
                    # The arc's legs and trio are named by bare ports in the same form, so those read PORT.
                    a, b = int(m.group(4)), int(m.group(5) or m.group(4))
                    status = "PORT" if a == b and a in KNOWN_PORTS else "NOFILE"
                    rows.append({"file": None, "old": [a, b], "rev": rev or old_label, "status": status,
                                 "context": " ".join(para[ctx_lo:span.end() + 60].split())})
                    continue
<<<<<<< HEAD
                else:
                    continue
=======
                else:
                    continue
                ctx_lo = max(0, span.start() - 60)
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
                else:
                    continue
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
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
<<<<<<< HEAD
<<<<<<< HEAD
    # The scan: an inherited file, a bare reference with no file before it, a port, and a reference read elsewhere.
    text = (
        "A claim (`dashboard_manager.py:11`, `:25`) holds.\n\n"
        "Another (`:30`) on `:8052`, and (`:40` at `4f69524b`).\n\n"
        "A ``double`` span, then (`dashboard_manager.py:50`).\n"
=======
    # The scan: an inherited file, a bare reference with no file before it, a port, and a reference read elsewhere.
    text = (
        "A claim (`dashboard_manager.py:11`, `:25`) holds.\n\n"
        "Another (`:30`) on `:8052`, and (`:40` at `4f69524b`).\n"
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
    )
    rows = scan(text, {"src/frontend/dashboard_manager.py": hunks}, "25c5c887")
    got = [(r["file"], r["old"], r["status"], r.get("new")) for r in rows]
    want = [
        ("dashboard_manager.py", [11, 11], "MOVED", [13, 13]),
        ("dashboard_manager.py", [25, 25], "MOVED", [24, 24]),
        (None, [30, 30], "NOFILE", None),
        (None, [8052, 8052], "PORT", None),
        (None, [40, 40], "NOFILE", None),
<<<<<<< HEAD
        ("dashboard_manager.py", [50, 50], "MOVED", [51, 51]),
    ]
    if got != want:
        bad.append(("scan", want, got))
    for b in bad:
        print("FAIL", b)
    total = len(cases) + 3
    print("self-test:", "PASS" if not bad else "FAIL", f"({total - len(bad)} of {total})")
=======
    for b in bad:
        print("FAIL", b)
    print("self-test:", "PASS" if not bad else "FAIL", f"({len(cases) + 2 - len(bad)} of {len(cases) + 2})")
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
    ]
    if got != want:
        bad.append(("scan", want, got))
    for b in bad:
        print("FAIL", b)
    total = len(cases) + 3
    print("self-test:", "PASS" if not bad else "FAIL", f"({total - len(bad)} of {total})")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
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
