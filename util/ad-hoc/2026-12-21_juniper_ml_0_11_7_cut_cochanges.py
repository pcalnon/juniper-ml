#!/usr/bin/env python3
"""The juniper-ml 0.11.7 cut's co-changes: the compatibility paragraph, and the release-day rewordings of ``[0.11.7]``.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-21
Status: ad-hoc -- one-off (the juniper-ml 0.11.7 release proposal)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-21_juniper_ml_0_11_7_manifest_override.py (the version);
         util/ad-hoc/2026-12-11_juniper_ml_0_11_6_cut_cochanges.py (the 0.11.6 cut this follows)

Why this exists
---------------
juniper-ml 0.11.7 publishes juniper-ml#3037's ``[recurrence]`` pin ``juniper-recurrence-client>=0.3.0,<0.5.0``, which
is already on ``main``, so no pin moves in this cut. ``util/release_train/propose.py`` bumps the version, moves
``[Unreleased]`` and renames the ``docs/REFERENCE.md`` compatibility paragraph's ``X.Y.Z declares`` and
``X.Y.Z sets them to`` to 0.11.7. It leaves the rest of the paragraph describing ``main`` between 0.11.6 and this
release ("the next juniper-ml release publishes it"; "the ``0.11.x`` row is 0.11.6's"). This commit owes:

* ``docs/REFERENCE.md``: that paragraph, which stays ONE physical line with one ``sets them to`` clause
  (``ReferenceCompatibilityMatrixTest`` reads it);
* ``CHANGELOG.md``: the rewordings of the release-day review, inside ``[0.11.7]`` only. That section becomes the
  Release body, which cannot be re-cut. The reviews' findings are in the primary checkout's
  ``tmp/lmu-followups-20261204/s-amp-T-01a2954b/ml0117/review-r1/`` and ``review-r2/``.

Every edit names its exact old text, which must occur once in its scope, and its new text, which must not occur
there (an edit whose new text would already occur is anchored on more words). Each edit is owed or applied; a run
with some of each refuses. After applying, the script re-runs every edit on its own output and requires all
applied, and checks that ``CHANGELOG.md`` outside ``[0.11.7]`` is byte-identical and that turning every rewording
back gives the original section.

Usage
-----
    python3 util/ad-hoc/2026-12-21_juniper_ml_0_11_7_cut_cochanges.py <checkout> <outdir>   # edited files under <outdir>
    python3 util/ad-hoc/2026-12-21_juniper_ml_0_11_7_cut_cochanges.py --check <checkout>    # 0 owed, 1 applied

Exit status: 0 done / owed; 1 already applied (``--check``); 2 refused.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import NoReturn

_VERSION = "0.11.7"
_SECTION_HEAD = f"## [{_VERSION}] - "

#: (file, old, new). REFERENCE edits are whole-file; CHANGELOG edits are scoped to the [0.11.7] section.
_REFERENCE_EDITS: list[tuple[str, str]] = [
    ("The `0.11.x` row is 0.11.6's.", "The `0.11.x` row is 0.11.7's."),
    ("0.11.3, 0.11.4 and 0.11.6 move no floor in a column:", "0.11.3, 0.11.4, 0.11.6 and 0.11.7 move no floor in a column:"),
    ("; 0.11.4 and 0.11.6 move only `recurrence` pins.", "; 0.11.4, 0.11.6 and 0.11.7 move only `recurrence` pins."),
    (
        "0.11.6 published the client pin as `>=0.3.0,<0.4.0`; `main` widened it to `<0.5.0` on 2026-12-20, after "
        + "juniper-recurrence-client 0.4.0 was cut, and the next juniper-ml release publishes it. ",
        "0.11.7 widened the client pin from 0.11.6's `>=0.3.0,<0.4.0` to `<0.5.0`, admitting juniper-recurrence-client "
        + "0.4.0 (juniper-ml#3037). ",
    ),
]
_NEW_ENTRY = (
    "- **Orchestrator and local-model test pins merged from the Cursor pull requests juniper-ml#2987, #2989 and "
    + "#2991.**\n"
    + "  `tests/test_orchestrator.py` pins gate restore, attempt recording and sandbox ownership (#2987), and gate\n"
    + "  commands, push URLs and probe estimates (#2989); `tests/test_local_llm.py` pins route refusals, the GPU floor\n"
    + "  and the context cap (#2991).\n"
)
#: Review round 1 (A = Added, B = Changed + Fixed, C = the whole body) and round 2 (R2, on the corrections); the ids are in the review files.
_CHANGELOG_EDITS: list[tuple[str, str]] = [
    # A-01 / C-04: the fork-drift gate before stage 1 (#3024), superseded by #3041 under Changed.
    ("so the gate holds 26 guards at 65 sites", "so the gate held 26 guards at 65 sites (22 at this release, under Changed)"),
    ("Seven guards hold", "Seven guards (eleven at this release) held"),
    (
        "Five hold in one pool only, by design differences no ruling has settled; each is a pair of rows, one",
        "Five held in one pool only (one at this release, cascor's total-byte budget), by design differences the cascor"
        + " worker-pool migration assigns to its stages (stage 1 and the first part of stage 2, both under Changed,"
        + " settled the other four); each was a pair of rows, one",
    ),
    # R2-02: tense.
    ("in both pools and are `ENFORCED` in each:", "in both pools and were `ENFORCED` in each:"),
    # After juniper-ml#3042 (stage 2, part 1) merged on 2026-12-21: #3041's count is superseded, and #3042's
    # service-core behaviors are unreleased.
    (
        "The gate holds 24 guards at 65\n  sites, three of them `KNOWN_GAP`.",
        "The gate then held 24 guards at 65\n  sites, three of them `KNOWN_GAP` (22 and one at this release, in the entry above).",
    ),
    (
        "juniper-service-core rolls a failed `task_assign` send back at once",
        "juniper-service-core (unreleased: first in its 0.8.0, which this release's `[tools]` cap `<0.8.0` excludes) rolls"
        + " a failed `task_assign` send back at once",
    ),
    # A-02: the orchestrator plan is approved and has phases O8 and O9.
    ("(draft for the Overtoad's review)", "(O0 approved: the Overtoad answered its §11 questions on 2026-12-18 and 2026-12-19)"),
    ("and phases O0 to O7", "and phases O0 to O9 (O8 and O9 added under Changed)"),
    # A-03: the reviewed installer copy is not on main.
    ("installer (`resources/install_ollama.bash`), records", "installer, records"),
    # A-04, A-05, A-06: measurements of 2026-12-12, before the recurrence releases of 2026-12-21.
    (
        'expectations hold. Under 0.11.6, `pip install -U "juniper-ml[recurrence]"` and `[all]` move app 0.8.1 to 0.9.0,',
        "expectations held on 2026-12-12, before the recurrence releases of 2026-12-21. Then, under 0.11.6,"
        + ' `pip install -U "juniper-ml[recurrence]"` and `[all]` moved app 0.8.1 to 0.9.0,',
    ),
    ("each resolves juniper-recurrence 0.9.0 with", "on 2026-12-12 each resolved juniper-recurrence 0.9.0 with"),
    (
        "four packages it names have released since and are not written up",
        "four packages it names had released since (at the 2026-12-12 re-probe) and were not written up",
    ),
    # A-07, B-02: the regression list holds 290 suites at this release.
    ("(283 in all)", "(283 in all then; 290 at this release)"),
    ("Seven suites, CI-wired (275 in the regression list)", "Seven suites, CI-wired (the regression list then held 275; it holds 290 at this release)"),
    # A-08: the REFERENCE version.
    ("records the O2 and O3 constraints.", "records the O2 and O3 constraints (0.6.122)."),
    # B-01 / C-02: this is the release that publishes the pin.
    (
        "reaches PyPI with the next juniper-ml release.",
        'reaches PyPI with this release: a new install resolves 0.4.0, while `pip install -U "juniper-ml[recurrence]"`'
        + " keeps an installed 0.3.1 (see Known Issues).",
    ),
    # B-03: #2878 never merged.
    ("Cursor's juniper-ml#2878 pinned that stop as the", "Cursor's unmerged juniper-ml#2878 would have pinned that stop as the"),
    # B-04: R53-F1 is unreleased and capped out.
    (
        "S24-Q1): a worker result refused for its attachments",
        "S24-Q1; unreleased, first in juniper-service-core 0.8.0, which this release's `[tools]` cap `<0.8.0` excludes): a"
        + " worker result refused for its attachments",
    ),
    # B-05, B-06 / C-07: counts of one mutation script at earlier states.
    ("kills 10 of 10 mutants, two of them new", "killed 10 of 10 mutants then, two of them new"),
    ("kills 8 of 8 mutants, each applied", "killed 8 of 8 mutants then (20 of 20 at this release), each applied"),
    ("kills what is left of that group at cleanup", "killed what was left of that group at cleanup"),
    # C-08: two Fixed entries fix code that first ships in this release.
    (
        "processes open it together.** O4's first deploy",
        "processes open it together.** O4 is new in this release. Its first deploy",
    ),
    (
        "write outside the sandbox**\n  (carries juniper-ml#2994,",
        "write outside the sandbox**\n  (O2 is new in this release; carries juniper-ml#2994,",
    ),
    # C-09: two bold lead-ins without a stop.
    ("watchdog and its metrics** The `queue` table holds", "watchdog and its metrics.** The `queue` table holds"),
    ("#3000)** `tests/test_ollama_bench_grades.py` pins", "#3000).** `tests/test_ollama_bench_grades.py` pins"),
    # C-06: three merged test PRs without an entry, inserted before the orchestrator bounds entry.
    (
        "`docs/REFERENCE.md` 0.6.125.\n\n- **Orchestrator bounds:",
        "`docs/REFERENCE.md` 0.6.125.\n\n" + _NEW_ENTRY + "\n- **Orchestrator bounds:",
    ),
]


def _refuse(message: str) -> NoReturn:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(2)


def _section_bounds(text: str) -> tuple[int, int]:
    start = text.find(_SECTION_HEAD)
    if start < 0 or text.count(_SECTION_HEAD) != 1:
        _refuse(f"expected exactly one {_SECTION_HEAD!r} heading in CHANGELOG.md")
    end = text.find("\n## [", start + 1)
    return start, (len(text) if end < 0 else end + 1)


def _apply(scope: str, edits: list[tuple[str, str]], label: str) -> tuple[str, list[str]]:
    states = []
    for old, new in edits:
        n_old, n_new = scope.count(old), scope.count(new)
        if n_old == 1 and n_new == 0:
            states.append("owed")
            scope = scope.replace(old, new)
        elif n_old == 0 and n_new == 1:
            states.append("applied")
        else:
            _refuse(f"{label}: old text {n_old}x, new text {n_new}x -- neither owed nor applied: {old[:80]!r}")
    return scope, states


def _edit_all(texts: dict[str, str]) -> tuple[dict[str, str], list[str]]:
    reference, ref_states = _apply(texts["docs/REFERENCE.md"], _REFERENCE_EDITS, "docs/REFERENCE.md")
    changelog = texts["CHANGELOG.md"]
    lo, hi = _section_bounds(changelog)
    section, cl_states = _apply(changelog[lo:hi], _CHANGELOG_EDITS, "CHANGELOG.md [0.11.7]")
    return {"docs/REFERENCE.md": reference, "CHANGELOG.md": changelog[:lo] + section + changelog[hi:]}, ref_states + cl_states


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="report owed (0) or applied (1); write nothing")
    ap.add_argument("checkout", type=Path)
    ap.add_argument("outdir", type=Path, nargs="?")
    args = ap.parse_args()
    if not args.check and args.outdir is None:
        _refuse("outdir is required without --check")
    texts = {rel: (args.checkout / rel).read_text(encoding="utf-8") for rel in ("docs/REFERENCE.md", "CHANGELOG.md")}
    if f'version = "{_VERSION}"' not in (args.checkout / "pyproject.toml").read_text(encoding="utf-8"):
        _refuse(f"{args.checkout} is not the {_VERSION} proposal tree (pyproject.toml)")
    edited, states = _edit_all(texts)
    if len(set(states)) != 1:
        _refuse(f"edits disagree (some owed, some applied): {states}")
    if args.check:
        print(f"{states[0]} ({len(states)} edits)")
        return 0 if states[0] == "owed" else 1
    if states[0] == "applied":
        _refuse("already applied")
    again, states2 = _edit_all(edited)
    if set(states2) != {"applied"} or again != edited:
        _refuse("a re-run on the output still owes an edit")
    lo, hi = _section_bounds(texts["CHANGELOG.md"])
    lo2, hi2 = _section_bounds(edited["CHANGELOG.md"])
    if texts["CHANGELOG.md"][:lo] != edited["CHANGELOG.md"][:lo2] or texts["CHANGELOG.md"][hi:] != edited["CHANGELOG.md"][hi2:]:
        _refuse("CHANGELOG.md changed outside [0.11.7]")
    undone = edited["CHANGELOG.md"][lo2:hi2]
    for old, new in reversed(_CHANGELOG_EDITS):
        undone = undone.replace(new, old)
    if undone != texts["CHANGELOG.md"][lo:hi]:
        _refuse("undoing the rewordings does not give the original [0.11.7] section")
    for rel, text in edited.items():
        out = args.outdir / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"wrote {out}")
    print(f"{len(states)} edits applied ({len(_REFERENCE_EDITS)} REFERENCE, {len(_CHANGELOG_EDITS)} CHANGELOG)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
