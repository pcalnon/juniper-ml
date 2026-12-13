#!/usr/bin/env python3
"""Write the juniper-ml 0.11.6 release notes with their Known Issues filled in.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-11
Status: ad-hoc -- one-off (the juniper-ml 0.11.6 cut)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-30_observability_0_4_4_known_issues_notes.py (the precedent this follows);
    util/ad-hoc/2026-12-11_juniper_ml_0_11_6_cut_cochanges.py (the cut's co-changes);
    util/release_train/notes_render.py (its standard template hard-codes "None known at time of release.").

Why this exists
---------------
The 0.11.6 notes are the CHANGELOG's ``[0.11.6]`` section, and several of its entries name something still open on
the release day: juniper-recurrence#267 (the floor entry), six ``juniper-service-core`` changes that ship first in
its unreleased 0.8.0, juniper-ml#2763 (the ``experiment_stack.bash`` port entry's "Not fixed here"), juniper-data#536
(the secret scan's force-push gap) and the agent guard's "Still open" spellings. The renderer's fixed "None known at time of
release." contradicts them (release-day review findings A2-04, R2-01 and R2-05). The renderer has no input for that
section, so the ceremony's own body is rewritten after the cut, in the two places that hold it: the Release (``gh
release edit --notes-file``) and the archive branch's ``notes/releases/RELEASE_NOTES_v0.11.6.md``. The list restates
what the entries say; it makes no claim they do not.

The input must be the body the ceremony rendered, byte for byte: this replaces exactly one block, asserts the rest is
unchanged, and refuses a body that has already been filled.

Usage: python3 util/ad-hoc/2026-12-11_juniper_ml_0_11_6_known_issues_notes.py RENDERED.md FILLED.md
Exit status: 0 written; 2 refused (the input is not the rendered 0.11.6 body, or is already filled).
"""

import sys
from pathlib import Path

HEADER = "# Juniper ML v0.11.6 Release Notes\n"

OLD = "## Known Issues\n\nNone known at time of release.\n"

NEW = (
    "## Known Issues\n"
    + "\n"
    + "Each of these is open on the release date, and an entry above names it.\n"
    + "\n"
    + "- **juniper-recurrence-client 0.3.1, the newest client, cannot send `alignment`**, the input juniper-recurrence"
    + " 0.9.0 takes on `POST /v1/train` and `POST /v1/crossval`, so a fit requested through the client uses the"
    + ' default, `"previous"` (juniper-recurrence#267).\n'
    + "- **The six `juniper-service-core` changes above (one under Changed, five under Fixed) reach no install of this"
    + " release.** Each ships first in juniper-service-core 0.8.0, which is unreleased, and `[tools]` (and so `[all]`)"
    + " caps `juniper-service-core` at `<0.8.0`, as juniper-recurrence 0.9.0 does: an install gets 0.7.2, which has"
    + " none of them.\n"
    + "- **`util/experiment_stack.bash`: a run that loses its port to a launcher outside the lock protocol** (another"
    + " lock root, or a launcher from before this release's fix) can keep a server with no socket, which teardown"
    + " cannot find and lists under `services_stopped` (juniper-ml#2763).\n"
    + "- **The pull-request secret scan cannot see a commit that a force-push removed before any run scanned it**"
    + " (juniper-data#536; two entries above list it as still open, and `docs/REFERENCE.md` states the same gap for"
    + " this repository's `Security Scan` job).\n"
    + "- **The agent guard, `util/claude_agent_guard.py` 1.4.0, still passes the spellings its entry under Fixed lists"
    + ' as "Still open".**\n'
)


def main(argv) -> int:
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    rendered = Path(argv[1]).read_text(encoding="utf-8")
    if not rendered.startswith(HEADER):
        print(f"REFUSED: {argv[1]} does not start with {HEADER.strip()!r}", file=sys.stderr)
        return 2
    if rendered.count(NEW) or rendered.count(OLD) != 1:
        print(f"REFUSED: {argv[1]} holds the default Known Issues block x{rendered.count(OLD)} and the filled one x{rendered.count(NEW)} (expected 1 and 0)", file=sys.stderr)
        return 2
    filled = rendered.replace(OLD, NEW, 1)
    # Nothing but that block may change: the text before and after it must survive byte for byte.
    head, tail = rendered.split(OLD)
    if not (filled == head + NEW + tail and filled.startswith(head) and filled.endswith(tail)):
        print("REFUSED: the fill changed text outside the Known Issues block", file=sys.stderr)
        return 2
    if not filled.endswith("\n") or filled.endswith("\n\n"):
        print("REFUSED: the filled body must end in exactly one newline, or end-of-file-fixer rewrites it", file=sys.stderr)
        return 2
    Path(argv[2]).write_text(filled, encoding="utf-8")
    print(f"wrote {argv[2]}: {len(rendered.splitlines())} -> {len(filled.splitlines())} lines; only the Known Issues block changed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
