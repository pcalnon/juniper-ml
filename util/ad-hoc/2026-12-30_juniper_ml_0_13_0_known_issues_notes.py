#!/usr/bin/env python3
"""Write the juniper-ml 0.13.0 release notes with their Overview, Release Summary and Known Issues filled in.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-30
Status: ad-hoc -- one-off (the juniper-ml 0.13.0 cut)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-30_juniper_ml_0_12_1_known_issues_notes.py (the precedent this follows);
    util/ad-hoc/2026-12-30_juniper_ml_0_13_0_cut_cochanges.py (the cut's co-changes);
    util/ad-hoc/2026-12-30_juniper_ml_0_13_0_resolution_check.py (the measurement the filled blocks cite);
    util/release_train/notes_render.py (its standard template hard-codes the four blocks this replaces).

Why this exists
---------------
The 0.13.0 notes are the CHANGELOG's ``[0.13.0]`` section inside a fixed template. Four template blocks are wrong
for this release:

* the Overview never says what 0.13.0 changes for an install: one widened cap, while the other entries change
  repository tooling the wheel does not ship;
* "Primary focus" is the template's generic list;
* "Breaking changes: NO" leaves out that a new ``[recurrence]`` or ``[all]`` install gets juniper-recurrence 0.11.0,
  whose ``serve`` bind address and logging defaults changed;
* "None known at time of release." leaves out what an existing environment keeps, what juniper-recurrence 0.11.0
  changes, what the other releases of 2026-12-30 change for ``[servers]``, ``[worker]`` and ``[all]``, and that
  ``[all]`` does not reach juniper-service-core 0.9.

The renderer has no input for these, so the ceremony's body is rewritten after the cut in the two places that hold
it: the Release (``gh release edit --notes-file``) and the archive branch's ``notes/releases/RELEASE_NOTES_v0.13.0.md``.
The fill refuses unless each block occurs exactly once, and unless undoing it gives the rendered body back.

Usage: python3 util/ad-hoc/2026-12-30_juniper_ml_0_13_0_known_issues_notes.py RENDERED.md FILLED.md
Exit status: 0 written; 2 refused.
"""

import sys
from pathlib import Path

HEADER = "# Juniper ML v0.13.0 Release Notes\n"

OVERVIEW_OLD = "release-train from this package's CHANGELOG.\n\n---\n"
OVERVIEW_NEW = (
    "release-train from this package's CHANGELOG.\n"
    + "\n"
    + "For `pip install juniper-ml[...]` it widens one cap and moves no floor: `[recurrence]` admits juniper-recurrence"
    + " 0.11.0 (`<0.12.0`, was `<0.11.0`). A new `[recurrence]` or `[all]` install resolves juniper-recurrence 0.11.0,"
    + " was 0.10.0; every other extra resolves what it does under 0.12.1. It is the last of the nine releases that"
    + " follow phase 3 of the logging plan (`notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`"
    + " §3.1). Every other entry below changes this repository's tooling, tests or documentation, none of which"
    + " the wheel ships.\n"
    + "\n"
    + "---\n"
)

FOCUS_OLD = "- **Primary focus:** new features, behavioural changes, bug fixes\n"
FOCUS_NEW = "- **Primary focus:** one widened cap (juniper-recurrence 0.11.0); otherwise repository tooling, tests and documentation, none of which the wheel ships\n"

BREAKING_OLD = "- **Breaking changes:** NO\n"
BREAKING_NEW = (
    "- **Breaking changes:** NO in juniper-ml. A new `[recurrence]` or `[all]` install gets juniper-recurrence 0.11.0,"
    + " whose `serve` binds `127.0.0.1` by default and whose logging defaults changed (see Known Issues)\n"
)

KNOWN_OLD = "## Known Issues\n\nNone known at time of release.\n"
KNOWN_NEW = (
    "## Known Issues\n"
    + "\n"
    + "- **A plain `pip install -U` keeps what an environment already holds.** No floor moved, so pip's default"
    + " `--upgrade-strategy only-if-needed` leaves juniper-recurrence 0.10.0 installed (checked with `[recurrence]` on"
    + " 2026-12-30). A new install is not affected. To move an existing environment, add `--upgrade-strategy eager`; in"
    + " that check it moved juniper-recurrence to 0.11.0 and added juniper-logging and juniper-config-tools, which"
    + " 0.11.0 depends on (0.2.1 and 0.1.2 in a new install).\n"
    + "- **juniper-recurrence 0.11.0 changes two defaults.** `juniper-recurrence serve` binds `127.0.0.1`, was"
    + " `0.0.0.0` (juniper-recurrence#288): a host install that other machines reach must set"
    + " `JUNIPER_RECURRENCE_HOST=0.0.0.0` or pass `--host 0.0.0.0`. The service logs through juniper-logging"
    + " (juniper-recurrence#289): records go to stdout, were stderr, in a different line, and an unknown log level or"
    + " format stops startup. A new `[recurrence]` or `[all]` install resolves 0.11.0.\n"
    + "- **A new `[servers]`, `[worker]` or `[all]` install resolves the other releases of 2026-12-30, under 0.12.1 as"
    + " under 0.13.0**: juniper-canopy 0.12.0, juniper-data 0.19.0, juniper-cascor 0.17.1 and juniper-cascor-worker"
    + " 0.10.0. No juniper-ml pin moved for them. juniper-cascor 0.17.2 and juniper-data 0.19.1, the patches for"
    + " security audit finding SEC-F35, were not yet on PyPI when this Release was cut; the pins admit both, so a new"
    + " install takes them once they are. Three of the four change their logging defaults, each breaking for a"
    + " reader of the service's log: `notes/releases/RELEASE_NOTES_juniper-canopy_v0.12.0.md`,"
    + " `notes/releases/RELEASE_NOTES_juniper-data_v0.19.0.md` and"
    + " `notes/releases/RELEASE_NOTES_juniper-cascor-worker_v0.10.0.md`.\n"
    + "- **`[all]` does not reach juniper-service-core 0.9.** juniper-canopy 0.12.0, juniper-cascor 0.17.1 and"
    + " juniper-recurrence 0.11.0 each cap it `<0.9.0`, so a new `[servers]`, `[recurrence]` or `[all]` install resolves"
    + " 0.8.2. Only `[tools]` on its own resolves 0.9.1.\n"
)

BLOCKS = ((OVERVIEW_OLD, OVERVIEW_NEW), (FOCUS_OLD, FOCUS_NEW), (BREAKING_OLD, BREAKING_NEW), (KNOWN_OLD, KNOWN_NEW))


def main(argv) -> int:
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    rendered = Path(argv[1]).read_text(encoding="utf-8")
    if not rendered.startswith(HEADER):
        print(f"REFUSED: {argv[1]} does not start with {HEADER.strip()!r}", file=sys.stderr)
        return 2
    filled = rendered
    for old, new in BLOCKS:
        if filled.count(new) or filled.count(old) != 1:
            print(f"REFUSED: block {old[:40]!r} x{filled.count(old)}, filled x{filled.count(new)} (expected 1 and 0)", file=sys.stderr)
            return 2
        filled = filled.replace(old, new)
    undone = filled
    for old, new in BLOCKS:
        undone = undone.replace(new, old)
    if undone != rendered:
        print("REFUSED: undoing the fill does not give the rendered body back", file=sys.stderr)
        return 2
    out = Path(argv[2])
    if out.exists():
        print(f"REFUSED: {out} exists", file=sys.stderr)
        return 2
    out.write_text(filled, encoding="utf-8")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
