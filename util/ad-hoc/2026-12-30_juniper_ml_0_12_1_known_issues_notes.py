#!/usr/bin/env python3
"""Write the juniper-ml 0.12.1 release notes with their Overview, Release Summary and Known Issues filled in.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-30
Status: ad-hoc -- one-off (the juniper-ml 0.12.1 cut)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-21_juniper_ml_0_11_7_known_issues_notes.py (the precedent this follows);
    util/ad-hoc/2026-12-30_juniper_ml_0_12_1_cut_cochanges.py (the cut's co-changes);
    util/ad-hoc/2026-12-30_juniper_ml_0_12_1_resolution_check.py (the measurement the filled blocks cite);
    util/release_train/notes_render.py (its standard template hard-codes the four blocks this replaces).

Why this exists
---------------
The 0.12.1 notes are the CHANGELOG's ``[0.12.1]`` section inside a fixed template. Four template blocks are wrong
for this release:

* the Overview never says what 0.12.1 changes for an install: three widened caps, while the other entries change
  repository tooling the wheel does not ship;
* "Primary focus" is the template's generic list;
* "Breaking changes: YES" comes from the CHANGELOG's Removed heading, whose one entry is the orchestrator's move to
  its own repository: tooling the wheel never shipped;
* "None known at time of release." leaves out what an existing environment keeps, what juniper-recurrence 0.10.0
  changes, and that ``[all]`` does not reach juniper-service-core 0.9.0.

The renderer has no input for these, so the ceremony's body is rewritten after the cut in the two places that hold
it: the Release (``gh release edit --notes-file``) and the archive branch's ``notes/releases/RELEASE_NOTES_v0.12.1.md``.

The input must be the body the ceremony rendered: each block is replaced exactly once, the rest is asserted unchanged,
and a body already filled is refused.

Usage: python3 util/ad-hoc/2026-12-30_juniper_ml_0_12_1_known_issues_notes.py RENDERED.md FILLED.md
Exit status: 0 written; 2 refused.
"""

import sys
from pathlib import Path

HEADER = "# Juniper ML v0.12.1 Release Notes\n"

OVERVIEW_OLD = "release-train from this package's CHANGELOG.\n\n---\n"
OVERVIEW_NEW = (
    "release-train from this package's CHANGELOG.\n"
    + "\n"
    + "For `pip install juniper-ml[...]` it widens three caps and moves no floor. `[tools]` and `[doc-tools]` admit"
    + " juniper-doc-tools 0.2.0 (`<0.3.0`, was `<0.2.0`). `[tools]` admits juniper-service-core 0.9.0 (`<0.10.0`, was"
    + " `<0.9.0`). `[recurrence]` admits juniper-recurrence 0.10.0 (`<0.11.0`, was `<0.10.0`). A new `[all]` install"
    + " resolves juniper-doc-tools 0.2.0 and juniper-recurrence 0.10.0, and keeps juniper-service-core 0.8.2 (see Known"
    + " Issues). Every other entry below changes this repository's tooling, tests or documentation, none of which the"
    + " wheel ships.\n"
    + "\n"
    + "---\n"
)

FOCUS_OLD = "- **Primary focus:** removals, behavioural changes\n"
FOCUS_NEW = (
    "- **Primary focus:** three widened caps (juniper-doc-tools 0.2.0, juniper-service-core 0.9.0, juniper-recurrence"
    + " 0.10.0); otherwise repository tooling, tests and documentation, none of which the wheel ships\n"
)

BREAKING_OLD = "- **Breaking changes:** YES\n"
BREAKING_NEW = (
    "- **Breaking changes:** NO in juniper-ml. The Removed entry is repository tooling, which the wheel never shipped. A"
    + " new `[recurrence]` or `[all]` install gets juniper-recurrence 0.10.0, whose setting precedence changed (see"
    + " Known Issues)\n"
)

KNOWN_OLD = "## Known Issues\n\nNone known at time of release.\n"
KNOWN_NEW = (
    "## Known Issues\n"
    + "\n"
    + "- **A plain `pip install -U` keeps what an environment already holds.** No floor moved, so pip's default"
    + " `--upgrade-strategy only-if-needed` leaves juniper-doc-tools 0.1.2, juniper-service-core 0.8.2 and"
    + " juniper-recurrence 0.9.2 installed (checked with `[tools,recurrence]` on 2026-12-30). A new install is not"
    + " affected. To move an existing environment, add `--upgrade-strategy eager`; in that check it moved"
    + " juniper-doc-tools to 0.2.0 and juniper-recurrence to 0.10.0.\n"
    + "- **juniper-recurrence 0.10.0 ranks environment variables above the experiment YAML's `service:` block for every"
    + " setting** (juniper-recurrence#282). A deployment whose YAML and environment disagree behaves differently under"
    + " it. A new `[recurrence]` or `[all]` install resolves 0.10.0.\n"
    + "- **`[all]` does not reach juniper-service-core 0.9.0.** juniper-canopy 0.11.0, juniper-cascor 0.17.0,"
    + " juniper-data 0.18.1 and juniper-recurrence 0.10.0 each cap it `<0.9.0`, so a new `[servers]`, `[recurrence]` or"
    + " `[all]` install resolves 0.8.2. Only `[tools]` on its own resolves 0.9.0.\n"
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
