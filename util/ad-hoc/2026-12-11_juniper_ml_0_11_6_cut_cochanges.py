#!/usr/bin/env python3
"""The juniper-ml 0.11.6 cut's co-changes: the ``[recurrence]`` floors the Overtoad ruled on 2026-12-09, and every site that names them.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-11
Status: ad-hoc -- one-off (the juniper-ml 0.11.6 release proposal)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-13_juniper_ml_0_11_5_cut_cochanges.py (the 0.11.5 cut this follows);
         util/ad-hoc/2026-11-06_raise_recurrence_floor_0_8_1.py (the last ``[recurrence]`` floor raise, juniper-ml#2473);
         util/ad-hoc/2026-09-21_sync_readme_compat_table.py (README's flat table, which this renders the same way);
         prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-11_lmu-followups-deploy-pins-landed-juniper-ml-0-11-6-cut-next.md

Why this exists
---------------
The Overtoad ruled on 2026-12-09 ("0.11.6, raise floors"): juniper-ml 0.11.6 raises ``[recurrence]`` to
``juniper-recurrence>=0.9.0,<0.10.0`` and ``juniper-recurrence-model>=0.8.0,<0.9.0``, on the
``release/juniper-ml-v0.11.6`` branch, and is cut through a GitHub Release. 0.11.5's caps (``<0.9.0`` and ``<0.7.0``)
keep out juniper-recurrence 0.9.0 and juniper-recurrence-model 0.7.0 and 0.8.0, so ``pip install -U
"juniper-ml[recurrence]"`` moves an environment that holds app 0.9.0 back to 0.8.1 with model 0.6.0. ``[all]`` is the
self-reference ``juniper-ml[clients,worker,servers,tools,recurrence]``, so it takes the same floors with no edit.

``util/release_train/propose.py`` bumps the version, moves ``[Unreleased]`` and renders the four ``docs/REFERENCE.md``
sites that name the release from the ``pyproject.toml`` it leaves behind. The floors move AFTER it, in this commit,
so this script owes:

* the pins: ``pyproject.toml`` and the exact-string contract in ``tests/test_pyproject_extras.py``;
* the four extras tables ``ExtrasDocsLockstepTest`` holds to ``pyproject.toml``: ``AGENTS.md``, ``README.md`` and
  ``docs/QUICK_START.md`` inline, and ``docs/REFERENCE.md``'s split-column table, where the package and its range
  sit in different cells, so a search for the combined string cannot see them (juniper-ml#1458);
* README's flat "Ecosystem Compatibility" table (``ReadmeCompatTableTest``), rendered as
  ``util/ad-hoc/2026-09-21_sync_readme_compat_table.py`` renders it. ``>=0.9.0,<0.10.0`` is one character wider
  than any other pin, so the whole table is re-padded;
* the ``docs/REFERENCE.md`` compatibility paragraph. The proposal renames its ``sets them to`` clause to 0.11.6 but
  renders it from the pins it found, and leaves the history after it ("as 0.11.4 did: 0.11.4 raised ...") reading as
  this release's. The whole paragraph is replaced with one that records 0.11.6's pins and keeps 0.11.4's and 0.11.5's
  as history. It stays ONE physical line with one ``X.Y.Z sets them to`` clause, which
  ``ReferenceCompatibilityMatrixTest`` reads;
* ``docs/REFERENCE.md``'s note on the 0.8.0 crossval fault, which says what the extra floors "since juniper-ml#2473";
* the CHANGELOG entry, first under ``[0.11.6]``'s ``### Changed``;
* the rewordings of the release-day review (``_REWORDS``). ``[0.11.6]`` becomes the Release body, which cannot be
  re-cut, and a four-week ``[Unreleased]`` held sentences that were true when their own PR merged and are false on
  the release day, or that a later entry contradicts. Each is reworded to what 0.11.6 holds.

The matrix's ``0.11.x`` row does not move: the three ``recurrence`` pins have no column, and nothing else in
``pyproject.toml`` changed since ``v0.11.5``. The row is rendered from ``pyproject.toml`` and asserted against the row
on disk, so a column floor that moved stops the script. ``docs/REFERENCE.md``'s repair recipe for an environment on
0.8.0 (``python -m pip install -U "juniper-recurrence>=0.8.1,<0.9.0"``) and the same command in
``docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md`` stay: both repair 0.8.0 within its own series, which is still true.

Every edit asserts its exact old text exactly once, counted over the whole file. A site already at its target is
reported and left alone, so a re-run after a rebase is safe. No edit's old text occurs in its new text, so applied and
owed cannot be confused: the CHANGELOG insertion is anchored across the first line of the entry that follows it. The
script then re-runs every step on its own output and requires that nothing is owed, and checks that the CHANGELOG
changed by exactly the rewordings and the entry: outside ``[0.11.6]`` it is byte-identical, and inside it, taking the
entry out and turning each rewording back gives the original section.

Usage
-----
    python3 util/ad-hoc/2026-12-11_juniper_ml_0_11_6_cut_cochanges.py [--check]

Run it on a tree whose ``pyproject.toml`` already says 0.11.6 and whose CHANGELOG already has ``## [0.11.6]`` (the
proposal branch). ``--check`` writes nothing and exits 1 while an edit is still owed. Exit 2 is a refusal: nothing
is written.
"""

from __future__ import annotations

import argparse
import re
import sys
import tomllib
from pathlib import Path
from typing import NoReturn

_REPO = Path(__file__).resolve().parents[2]
_VERSION = "0.11.6"
_PREVIOUS = "0.11.5"

_OLD_MODEL = "juniper-recurrence-model>=0.6.0,<0.7.0"
_NEW_MODEL = "juniper-recurrence-model>=0.8.0,<0.9.0"
_OLD_APP = "juniper-recurrence>=0.8.1,<0.9.0"
_NEW_APP = "juniper-recurrence>=0.9.0,<0.10.0"
_CLIENT = "juniper-recurrence-client>=0.3.0,<0.4.0"
_ALL = "juniper-ml[clients,worker,servers,tools,recurrence]"

#: A requirement's package name, an optional PEP 508 extras marker (kept with the name, as README's table keys it),
#: and its version spec.
_SPEC_RE = re.compile(r"^(?P<pkg>juniper-[a-z0-9-]+(?:\[[^\]]*\])?)(?P<spec>.*)$")

#: The compatibility matrix's columns, in table order, with what 0.11.6 declares for each (0.11.5's, unchanged).
_MATRIX_FLOORS = {
    "juniper-data": ">=0.17.1",
    "juniper-cascor": ">=0.12.0",
    "juniper-canopy": ">=0.9.0",
    "juniper-data-client": ">=0.5.0",
    "juniper-cascor-client": ">=0.8.0",
    "juniper-cascor-worker": ">=0.4.0",
    "juniper-ci-tools": ">=0.1.0",
    "juniper-doc-tools": ">=0.1.0,<0.2.0",
    "juniper-observability": ">=0.4.2",
}
_ROW = "| 0.11.x     | >=0.17.1     | >=0.12.0       | >=0.9.0        | >=0.5.0             | >=0.8.0               | >=0.4.0               | >=0.1.0          | >=0.1.0,<0.2.0     | >=0.4.2               |"

#: (site, path, exact old text, exact new text). Each old text must occur exactly once in its file.
_PIN_EDITS: list[tuple[str, str, str, str]] = [
    ("the [recurrence] pins", "pyproject.toml", f'    "{_OLD_MODEL}",\n    "{_OLD_APP}",\n', f'    "{_NEW_MODEL}",\n    "{_NEW_APP}",\n'),
    ("the exact-string [recurrence] contract", "tests/test_pyproject_extras.py", f'        "{_OLD_MODEL}",\n        "{_OLD_APP}",\n', f'        "{_NEW_MODEL}",\n        "{_NEW_APP}",\n'),
    (
        "the split-column Available Extras table",
        "docs/REFERENCE.md",
        "| `recurrence`| `juniper-recurrence-model`                                                               | `>=0.6.0,<0.7.0`  |\n"
        "|             | `juniper-recurrence`                                                                     | `>=0.8.1,<0.9.0`  |\n",
        "| `recurrence`| `juniper-recurrence-model`                                                               | `>=0.8.0,<0.9.0`  |\n"
        "|             | `juniper-recurrence`                                                                     | `>=0.9.0,<0.10.0` |\n",
    ),
]

#: The three inline extras tables' ``recurrence`` row, before. The new row swaps the two pins and gives up one space of
#: the padding before the closing pipe, so the row keeps its width (the app pin is one character longer).
_INLINE_ROWS = {
    "AGENTS.md": "| `recurrence` | `" + _OLD_MODEL + "`, `" + _OLD_APP + "`, `" + _CLIENT + "`" + " " * 86 + "|",
    "README.md": "| `recurrence` | `" + _OLD_MODEL + "`, `" + _OLD_APP + "`, `" + _CLIENT + "`" + " " * 86 + "|",
    "docs/QUICK_START.md": "| `recurrence`| `" + _OLD_MODEL + "`, `" + _OLD_APP + "`, `" + _CLIENT + "`" + " " * 86 + "|",
}

_TRACKS = (
    "Between a PR that changes one of these pins and the release that publishes it, the current series' row and the `recurrence` clause that follows track `pyproject.toml`, not a published release: "
    "that PR rewrites the row or the clause in place, and `ReferenceCompatibilityMatrixTest` in `tests/test_pyproject_extras.py` fails until it does. "
)
_STEM = "Every package below ships from PyPI; servers and tools land under their own extras, clients and worker keep their existing groups. The `0.6.x` row is kept for history and covers 0.7.x too -- 0.7.0/0.7.1 changed no floor. "
_SERVERS_HISTORY = "0.11.0 and 0.11.1 published `juniper-data>=0.17.0` and `juniper-cascor>=0.11.0`, which 0.11.2 raised to `>=0.17.1` and `>=0.12.0`. "
_TOOLS_HISTORY = "0.11.0 published `juniper-observability>=0.2.0`, which 0.11.1 raised to `>=0.4.1`; 0.11.1 also raised `juniper-service-core`, which has no column here, from `>=0.2.0,<0.8.0` to `>=0.7.1,<0.8.0`"
_EXTRAS_MARKER = "0.11.3 requests the three servers with their own extras (juniper-ml#2062; the extras table above names them), and an extras marker has no column here"
_RECURRENCE_0_11_4 = f"`{_OLD_MODEL}`, `{_OLD_APP}` and `{_CLIENT}`"
_RECURRENCE_0_11_6 = f"`{_NEW_MODEL}`, `{_NEW_APP}` and `{_CLIENT}`"
_RECURRENCE_0_11_0 = f"`{_OLD_MODEL}`, `juniper-recurrence>=0.8.0,<0.9.0` and `{_CLIENT}`"
_RECURRENCE_OLD = f"`juniper-recurrence-model>=0.3.0,<0.4.0`, `juniper-recurrence>=0.5.0,<0.6.0` and `{_CLIENT}`"
_RAISED_0_8_1 = "0.11.4 raised `juniper-recurrence` to `>=0.8.1`, the release that floors `juniper-model-core[crossval]>=0.3.0`"

#: What ``propose.py`` leaves: 0.11.5's paragraph with the release renamed in "declares" and in "sets them to", and the
#: pins it found in ``pyproject.toml`` before this script ran.
_SENTENCE_PROPOSED = (
    f"`juniper-ml` {_VERSION} declares the following pins. {_TRACKS}{_STEM}"
    "The `0.11.x` row is 0.11.5's: its floors are 0.11.2's, except `juniper-observability`, which 0.11.5 raises from `>=0.4.1` to `>=0.4.2`. "
    f"0.11.3 and 0.11.4 move no floor in a column: {_EXTRAS_MARKER}. {_SERVERS_HISTORY}"
    f"{_TOOLS_HISTORY}, and 0.11.5 raises it to `>=0.7.2,<0.8.0`. "
    f"The three `recurrence` pins have no columns here. {_VERSION} sets them to {_RECURRENCE_0_11_4} (see the extras table above), as 0.11.4 did: {_RAISED_0_8_1}. "
    f"0.11.0 through 0.11.3 published {_RECURRENCE_0_11_0}, and 0.8.0 through 0.10.0 published {_RECURRENCE_OLD}."
)
_SENTENCE_NEW = (
    f"`juniper-ml` {_VERSION} declares the following pins. {_TRACKS}{_STEM}"
    "The `0.11.x` row is 0.11.6's. Its floors are 0.11.2's, except `juniper-observability`, which 0.11.5 raised from `>=0.4.1` to `>=0.4.2`. "
    f"0.11.3, 0.11.4 and 0.11.6 move no floor in a column: {_EXTRAS_MARKER}; 0.11.4 and 0.11.6 move only `recurrence` pins. {_SERVERS_HISTORY}"
    f"{_TOOLS_HISTORY}, and 0.11.5 raised it to `>=0.7.2,<0.8.0`. "
    f"The three `recurrence` pins have no columns here. {_VERSION} sets them to {_RECURRENCE_0_11_6} (see the extras table above). "
    f"{_VERSION} raised `juniper-recurrence` to `>=0.9.0,<0.10.0` and `juniper-recurrence-model` to `>=0.8.0,<0.9.0`, the model range juniper-recurrence 0.9.0 requires. "
    f"0.11.4 and 0.11.5 published {_RECURRENCE_0_11_4} ({_RAISED_0_8_1}), "
    f"0.11.0 through 0.11.3 published {_RECURRENCE_0_11_0}, and 0.8.0 through 0.10.0 published {_RECURRENCE_OLD}."
)

_FAULT_NOTE_OLD = (
    "`juniper-ml`'s `[recurrence]` extra floors `juniper-recurrence>=0.8.1,<0.9.0` since juniper-ml#2473, first released in `juniper-ml` 0.11.4 (PyPI 2026-11-07), "
    "so a fresh install of the extra cannot resolve 0.8.0."
)
_FAULT_NOTE_NEW = (
    "`juniper-ml`'s `[recurrence]` extra floored `juniper-recurrence>=0.8.1,<0.9.0` from juniper-ml#2473, first released in `juniper-ml` 0.11.4 (PyPI 2026-11-07), "
    "through 0.11.5, and floors `juniper-recurrence>=0.9.0,<0.10.0` from 0.11.6, so a fresh install of the extra from 0.11.4 on cannot resolve 0.8.0."
)

_REFERENCE_VERSION_CELL = f"| **Version**            | `{_VERSION}`     |"

#: CHANGELOG.md: the entry, first under [0.11.6]'s ``### Changed``, and the first line of the entry it goes above.
_ENTRY_MARKER = "`[recurrence]` now floors `juniper-recurrence>=0.9.0,<0.10.0` and `juniper-recurrence-model>=0.8.0,<0.9.0`"
_CL_ENTRY = f"""- **{_ENTRY_MARKER}**
  (the Overtoad's ruling of 2026-12-09: "0.11.6, raise floors"). 0.11.4 and 0.11.5 pinned
  `juniper-recurrence>=0.8.1,<0.9.0` and `juniper-recurrence-model>=0.6.0,<0.7.0`. `[all]` names `[recurrence]`, so it
  takes the same pins. The client pin, `juniper-recurrence-client>=0.3.0,<0.4.0`, stays.
  - **Why.** 0.11.5's caps keep out juniper-recurrence 0.9.0 (PyPI 2026-12-08) and juniper-recurrence-model 0.7.0
    and 0.8.0 (PyPI 2026-12-04 and 2026-12-07). Under them, `pip install -U "juniper-ml[recurrence]"` (or `[all]`)
    moves an environment that holds app 0.9.0 back to 0.8.1, with model 0.6.0. 0.9.0 requires
    `juniper-recurrence-model>=0.8.0,<0.9.0`, so the two pins move together.
  - **What the move brings** is in the three releases' notes
    (`notes/releases/RELEASE_NOTES_juniper-recurrence_v0.9.0.md`,
    `notes/releases/RELEASE_NOTES_juniper-recurrence-model_v0.8.0.md` and
    `notes/releases/RELEASE_NOTES_juniper-recurrence-model_v0.7.0.md`). Among them: an opt-in `alignment` input on
    `POST /v1/train`, `POST /v1/crossval` and the `train` CLI, reported in every `diagnostics` block
    (juniper-recurrence#247); the intercept-only fit a readout returns when GCV selects the null model
    (juniper-recurrence#246); and the guard that holds a memory column that is constant over the training rows (its
    spread at most 1e-8 of its feature's scale) at its train mean, in every readout rung that standardizes
    (juniper-recurrence#245). A request that omits `alignment` keeps the drive every earlier release used, but its
    fit can still differ from 0.8.1's through those two. The client, 0.3.1, cannot send `alignment` yet
    (juniper-recurrence#267).
  - **Who it reaches.** A fresh install of the extra resolves app 0.9.0 with model 0.8.0, and
    `pip install -U "juniper-ml[recurrence]"` (or `[all]`) moves an environment that holds older releases to them. A
    floor under an extra reaches only an install that names the extra: pip does not record which extras were
    installed, so `pip install -U juniper-ml` alone leaves the recurrence packages where they are, and `pip check`
    does not check a requirement under an extra (measured with pip 26.2.1 and 26.3). App 0.9.0 also floors
    `juniper-service-core>=0.7.2,<0.8.0` where 0.8.1 floored `>=0.7.1`: `[tools]`, and so `[all]`, has floored 0.7.2
    since 0.11.5, and a `[recurrence]`-only environment that holds service-core 0.7.1 now moves to 0.7.2 as well.
  - **Rolling back** to 0.11.5's range: a model snapshot saved with `alignment="current"` restores under app 0.8.1
    without an error, as a `"previous"` model whose predictions differ (model 0.6.0's loader ignores the key). Do not
    restore such a snapshot after rolling back (juniper-deploy#290's entry records the same caveat for its image pin).
  - **Pre-flighted against real PyPI** on 2026-12-11 with `util/ad-hoc/2026-10-18_preflight_extras_against_pypi.py`:
    PREFLIGHT_RESULT
  - Applied on `release/juniper-ml-v0.11.6` by `util/ad-hoc/2026-12-11_juniper_ml_0_11_6_cut_cochanges.py`, which
    asserts each site's exact text: `pyproject.toml`, the exact-string contract in `tests/test_pyproject_extras.py`,
    the four extras tables (`AGENTS.md`, `README.md`, `docs/QUICK_START.md` and `docs/REFERENCE.md`), README's
    Ecosystem Compatibility table (re-rendered: the wider pin widens its column), and two passages of
    `docs/REFERENCE.md`: the compatibility paragraph and the note on the 0.8.0 crossval fault. In `CHANGELOG.md` it
    also adds this entry and rewords 17 passages of other entries of this release to what holds on the release day.
"""
_PREFLIGHT_RESULT = (
    "`[recurrence]` resolves in 32 packages and `[all]` in 96 on Python 3.12, 3.13 and 3.14, with recurrence 0.9.0,\n"
    "    model 0.8.0 and client 0.3.1."
)
#: CHANGELOG.md, inside [0.11.6]: (finding, exact old text, its replacement). Round 1 of the release-day review; each
#: old text was true when its own PR merged and is false, or contradicts another entry, on 2026-12-11.
_REWORDS: tuple[tuple[str, str, str], ...] = (
    (
        'A1-01: the run_tests engine is in juniper-ci-tools 0.10.0, on PyPI',
        (
            '  2026-11-26: the engine moves into juniper-ci-tools (`juniper-ci-tools/CHANGELOG.md`, Unreleased), and each repo\n'
            + '  keeps a `util/run_tests.py` that declares a `RepoSpec`.'
        ),
        (
            '  2026-11-26: the engine moves into juniper-ci-tools (`juniper-ci-tools/CHANGELOG.md`, 0.10.0; on PyPI since\n'
            + '  2026-11-29), and each repo keeps a `util/run_tests.py` that declares a `RepoSpec`.'
        ),
    ),
    (
        "A1-02: tests/test_run_tests.py's fake-checkout suite moved to juniper-ci-tools",
        (
            '  - `tests/test_run_tests.py` is wired into ci.yml (263 suites). It checks that the real workflows parse the way CI runs\n'
            + '    them, and drives the script end to end on a fake checkout. Mutation-checked: eight deliberate breaks of the runner\n'
            + '    each fail their test.'
        ),
        (
            '  - `tests/test_run_tests.py` is wired into ci.yml (263 suites). It checks that the real workflows parse the way CI runs\n'
            + '    them, and drove the script end to end on a fake checkout until that suite moved to\n'
            + '    `juniper-ci-tools/tests/test_run_tests.py` (above). Mutation-checked: eight deliberate breaks of the runner each\n'
            + '    failed their test.'
        ),
    ),
    (
        "A1-03: ci.yml's regression step was a list of 261",
        "  wrapper: ci.yml's regression step is a hand-maintained list of 261 `python3 -m unittest` commands under `bash -e`,",
        "  wrapper: ci.yml's regression step was a hand-maintained list of 261 `python3 -m unittest` commands under `bash -e`,",
    ),
    (
        'A1-04: AGENTS.md does not record the three suites',
        '  - `docs/REFERENCE.md` and `AGENTS.md` record the three suites (242 in all) and the two tools.',
        '  - `docs/REFERENCE.md` records the three suites (242 in all) and the two tools.',
    ),
    (
        'A1-05: the macOS agent-guard ruling is ruling 24 in section 8',
        (
            "  - **ci.yml's `host-tooling-macos` job runs every agent-guard suite**, by the Overtoad's ruling of 2026-11-12 (the next\n"
            + '    update of `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md` adds it to its section 8).'
        ),
        (
            "  - **ci.yml's `host-tooling-macos` job runs every agent-guard suite**, by the Overtoad's ruling of 2026-11-12\n"
            + '    (ruling 24 in section 8 of `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`).'
        ),
    ),
    (
        'A1-06: ACCEPTED_WARNING_CLASSES has held the Firefox-profile class since 2026-11-24',
        (
            '  `ACCEPTED_WARNING_CLASSES` in `util/ad-hoc/yamaguchi_watchdog.py`, is empty until the Overtoad reads the warnings and\n'
            + '  names classes, so until then every `Warning` run still alerts.'
        ),
        (
            '  `ACCEPTED_WARNING_CLASSES` in `util/ad-hoc/yamaguchi_watchdog.py`, was empty until the Overtoad read the warnings and\n'
            + '  named a class (the Firefox-profile class, accepted on 2026-11-24, above); until then every `Warning` run alerted.'
        ),
    ),
    (
        'A1-07: Fixed comes after Changed',
        '    are back (above, under Fixed).',
        '    are back (below, under Fixed).',
    ),
    (
        'A1-08: Cursor pull requests were opened again from 2026-12-04',
        '    and no Cursor pull request has been opened in any of the nine repositories since 2026-11-08 00:51Z.',
        (
            '    and, as of 2026-11-24, no Cursor pull request had been opened in any of the nine repositories since\n'
            + '    2026-11-08 00:51Z.'
        ),
    ),
    (
        'A1-09: the service-core release that carries the rulings is the next one',
        "    inherits and ruling 53's two follow-ups; the juniper-service-core release now also carries rulings 50, 52 and 53's",
        "    inherits and ruling 53's two follow-ups; the next juniper-service-core release also carries rulings 50, 52 and 53's",
    ),
    (
        'A1-10: the macOS job runs 21 suites',
        '    `tests/test_claude_agent_guard_push_signed_abbrev.py`, and the five carried here; 20 suites in all.',
        (
            '    `tests/test_claude_agent_guard_push_signed_abbrev.py`, and the five carried here; 20 suites in all (21 with\n'
            + '    `tests/test_host_state_gate_boundaries.py`, below).'
        ),
    ),
    (
        'A2-01: all 18 publishers have a Build and Validate job',
        (
            "13 of the 18 publishers have a separate `Build and Validate` job: canopy's,\n"
            + "    juniper-ml's 7, recurrence's 3, and cascor's protocol and model publishers. juniper-cascor#763 gave cascor's\n"
            + '    main publisher one too, and its ports give the last 4 one.'
        ),
        (
            "13 of the 18 publishers had a separate `Build and Validate` job: canopy's,\n"
            + "    juniper-ml's 7, recurrence's 3, and cascor's protocol and model publishers. juniper-cascor#763 gave cascor's\n"
            + '    main publisher one too, and its ports gave the last 4 one.'
        ),
    ),
    (
        "A2-02: the template moved to juniper-cascor#777's in the sweep",
        (
            "    `republish` job are byte-identical to juniper-cascor's `publish.yml` at `675884888f5a`. They read only the workflow\n"
            + "    `env` values `PUBLISH_PACKAGE` and `PUBLISH_DIST_DIR`, a step's `INDEX_URL`, and the runner's own variables.\n"
        ),
        (
            "    `republish` job were byte-identical to juniper-cascor's `publish.yml` at `675884888f5a` when this change landed;\n"
            + "    the sweep (the next entry) moved them to juniper-cascor#777's merge, `f5ed3017`. They read only the workflow `env`\n"
            + "    values `PUBLISH_PACKAGE` and `PUBLISH_DIST_DIR` (and, since the sweep, `PUBLISH_TAG_PREFIX`), a step's\n"
            + "    `INDEX_URL`, and the runner's own variables.\n"
        ),
    ),
    (
        'A2-03: rulings 16 and 18 are in section 8',
        (
            "(the Overtoad's rulings 16 and 18 (2026-11-09; the\n"
            + "  record's next update adds them to its section 8), the Overtoad's ruling of 2026-11-12 and the Overtoad's ruling of\n"
            + '  2026-11-15).'
        ),
        (
            "(the Overtoad's rulings 16 and 18 (2026-11-09; in\n"
            + "  section 8 of `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`), the Overtoad's ruling of\n"
            + "  2026-11-12 and the Overtoad's ruling of 2026-11-15)."
        ),
    ),
    (
        'A2-05: the doc-tools change followed (juniper-ml#2735)',
        (
            "The ruling's juniper-doc-tools change, which\n"
            + '    makes the checker test such anchors, follows these.'
        ),
        (
            "The ruling's juniper-doc-tools change, which\n"
            + '    makes the checker test such anchors, followed these (juniper-ml#2735, under Changed).'
        ),
    ),
    (
        'A2-06: the 0.11.5 section is not in this body',
        '#2517 (0.11.5, below)',
        '#2517 (in 0.11.5)',
    ),
    (
        "A2-07: ruling 51's words, as the record quotes them",
        (
            'ruling 51 of 2026-11-30,\n'
            + '  "Links, then the checker (Recommended)", in the Cursor flood'
        ),
        (
            'ruling 51 of 2026-11-30,\n'
            + '  "Links, then the checker", in the Cursor flood'
        ),
    ),
    (
        'A2-08: the install check is its own job',
        "when the release run's TestPyPI job, install check included, succeeded or failed only for a transient index lag;",
        "when the release run's TestPyPI upload and install check succeeded or failed only for a transient index lag;",
    ),
)
_NEXT_CHANGED = "- **`conf/python_versions.yaml`'s juniper-ml recipe runs `util/run_tests.py regression`.**\n"
_CHANGED = "### Changed\n\n"
_CL_SITE = f"CHANGELOG.md the floor entry, first under [{_VERSION}]'s ### Changed"
_HEADING_NEW_RE = re.compile(r"^## \[" + re.escape(_VERSION) + r"\] - \d{4}-\d{2}-\d{2}$", re.MULTILINE)
_UNRELEASED = "## [Unreleased]\n\n"


def _refuse(message: str) -> NoReturn:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(2)


def _entry() -> str:
    entry = _CL_ENTRY.replace("PREFLIGHT_RESULT", _PREFLIGHT_RESULT)
    if "PREFLIGHT_RESULT" in entry or entry.count(_ENTRY_MARKER) != 1:
        _refuse("the CHANGELOG entry still holds its placeholder, or names its marker other than once")
    for line in entry.split("\n")[:-1]:
        if len(line) > 120 or line != line.rstrip():
            _refuse(f"CHANGELOG entry line is longer than 120 characters or ends in a space: {line!r}")
    return entry


def _pyproject(text: str) -> tuple[str, dict[str, str], list[str], list[str]]:
    data = tomllib.loads(text)
    extras = data["project"]["optional-dependencies"]
    pins: dict[str, str] = {}
    for extra, members in extras.items():
        if extra == "all":
            continue
        for member in members:
            match = _SPEC_RE.match(member.strip())
            if not match:
                _refuse(f"unparsable requirement {member!r}")
            pkg, spec = match.group("pkg"), match.group("spec").strip()
            if pins.setdefault(pkg, spec) != spec:
                _refuse(f"pyproject.toml gives {pkg} two specs: {pins[pkg]} and {spec}")
    return data["project"]["version"], pins, [m.strip() for m in extras["recurrence"]], [m.strip() for m in extras["all"]]


def _render_readme_table(version: str, pins: dict[str, str]) -> str:
    """README's "Ecosystem Compatibility" block, as ``2026-09-21_sync_readme_compat_table.py`` renders it."""
    width_pkg = max(max(len(f"`{p}`") for p in pins), len("Package"))
    width_pin = max(max(len(f"`{s}`") for s in pins.values()), len("Pin"))
    rows = [f"| {'Package'.ljust(width_pkg)} | {'Pin'.ljust(width_pin)} |", f"|{'-' * (width_pkg + 2)}|{'-' * (width_pin + 2)}|"]
    for pkg in sorted(pins, key=lambda name: (name.split("[", 1)[0], name)):
        rows.append(f"| {f'`{pkg}`'.ljust(width_pkg)} | {f'`{pins[pkg]}`'.ljust(width_pin)} |")
    return f"The pyproject pins matching `juniper-ml` {version}:" + "\n\n" + "\n".join(rows) + "\n"


def _render_row(values: list[str]) -> str:
    """The matrix's 0.11.x row in its own cell widths."""
    widths = [len(cell) for cell in _ROW.split("|")[1:-1]]
    cells = [f" {text}".ljust(width) for text, width in zip(["0.11.x"] + values, widths)]
    for cell, width in zip(cells, widths):
        if len(cell) != width:
            _refuse(f"{cell.strip()!r} does not fit a {width}-character matrix cell")
    return "|" + "|".join(cells) + "|"


def _replace_once(text: str, old: str, new: str, site: str, owed: list[str], done: list[str]) -> str:
    if old in new or new in old:
        _refuse(f"{site}: the old and new texts overlap, so applied and owed cannot be told apart")
    if text.count(new) == 1 and old not in text:
        done.append(site)
        return text
    if text.count(old) != 1 or new in text:
        _refuse(f"{site}: expected the old text exactly once and the new text nowhere, found {text.count(old)} and {text.count(new)}")
    owed.append(site)
    return text.replace(old, new, 1)


def _inline_row_new(old: str) -> str:
    new = old.replace(_OLD_MODEL, _NEW_MODEL, 1).replace(_OLD_APP, _NEW_APP, 1)
    if not new.endswith("  |"):
        _refuse(f"inline extras row has no padding to give up: {old!r}")
    new = new[:-2] + "|"
    if len(new) != len(old):
        _refuse(f"inline extras row changed width: {len(old)} -> {len(new)}")
    return new


def _section_bounds(text: str) -> tuple[int, int]:
    starts = [match.start() for match in _HEADING_NEW_RE.finditer(text)]
    if len(starts) != 1:
        _refuse(f"CHANGELOG.md: expected exactly one '## [{_VERSION}] - YYYY-MM-DD' heading, found {len(starts)}")
    following = re.search(r"^## \[", text[starts[0] + 1 :], flags=re.MULTILINE)
    if following is None:
        _refuse(f"CHANGELOG.md: no version heading follows [{_VERSION}]")
    return starts[0], starts[0] + 1 + following.start()


def _reword(text: str, owed: list[str], done: list[str], applied: list[tuple[str, str]]) -> str:
    """Apply each round-1 rewording inside [0.11.6]; record the (old, new) pairs this pass applied."""
    for name, old, new in _REWORDS:
        site = f"CHANGELOG.md [{_VERSION}] {name}"
        start, end = _section_bounds(text)
        for candidate in (old, new):
            if candidate in text and not start <= text.index(candidate) < end:
                _refuse(f"{site}: found outside the [{_VERSION}] section")
        for line in new.split("\n"):
            if len(line) > 120 or line != line.rstrip():
                _refuse(f"{site}: a replacement line is longer than 120 characters or ends in a space: {line!r}")
        before = len(owed)
        text = _replace_once(text, old, new, site, owed, done)
        if len(owed) != before:
            applied.append((old, new))
    return text


def _changelog_step(text: str, entry: str, owed: list[str], done: list[str]) -> str:
    site = _CL_SITE
    if text.count(_ENTRY_MARKER) > 1:
        _refuse(f"{site}: the entry's marker occurs {text.count(_ENTRY_MARKER)} times")
    start, end = _section_bounds(text)
    section = text[start:end]
    if section.count(_CHANGED) != 1:
        _refuse(f"{site}: [{_VERSION}] has {section.count(_CHANGED)} '### Changed' headings, expected 1")
    if _ENTRY_MARKER in text and _ENTRY_MARKER not in section:
        _refuse(f"{site}: the entry exists outside [{_VERSION}]")
    old = _CHANGED + _NEXT_CHANGED
    new = _CHANGED + entry + "\n" + _NEXT_CHANGED
    if text.count(new) == 1:
        if old in text:
            _refuse(f"{site}: the entry is in place, but the anchor also occurs elsewhere")
        done.append(site)
        return text
    if section.count(old) != 1 or text.count(old) != 1:
        _refuse(f"{site}: expected '### Changed' directly above the run_tests recipe entry exactly once in [{_VERSION}] (found {section.count(old)} in the section, {text.count(old)} in the file)")
    owed.append(site)
    return text.replace(old, new, 1)


def _apply_all(texts: dict[str, str], entry: str, owed: list[str], done: list[str], applied: list[tuple[str, str]] | None = None) -> dict[str, str]:
    out = dict(texts)
    applied = [] if applied is None else applied
    for site, rel, old, new in _PIN_EDITS:
        out[rel] = _replace_once(out[rel], old, new, f"{rel} {site}", owed, done)
    for rel, old in _INLINE_ROWS.items():
        out[rel] = _replace_once(out[rel], old, _inline_row_new(old), f"{rel} the inline extras table's recurrence row", owed, done)

    # Rendered from the edited pins both ways, so a re-run on an edited tree renders the same pair: the table as it
    # stood with 0.11.5's two recurrence pins, and the table with 0.11.6's.
    version, new_pins, _, _ = _pyproject(out["pyproject.toml"])
    old_pins = dict(new_pins)
    for requirement in (_OLD_MODEL, _OLD_APP):
        package, spec = requirement.split(">=", 1)
        old_pins[package] = ">=" + spec
    out["README.md"] = _replace_once(out["README.md"], _render_readme_table(version, old_pins), _render_readme_table(version, new_pins), "README.md the Ecosystem Compatibility table", owed, done)

    out["docs/REFERENCE.md"] = _replace_once(out["docs/REFERENCE.md"], _SENTENCE_PROPOSED, _SENTENCE_NEW, "docs/REFERENCE.md the compatibility paragraph", owed, done)
    out["docs/REFERENCE.md"] = _replace_once(out["docs/REFERENCE.md"], _FAULT_NOTE_OLD, _FAULT_NOTE_NEW, "docs/REFERENCE.md the note on the 0.8.0 crossval fault", owed, done)
    out["CHANGELOG.md"] = _reword(out["CHANGELOG.md"], owed, done, applied)
    out["CHANGELOG.md"] = _changelog_step(out["CHANGELOG.md"], entry, owed, done)
    return out


def _conserved(original: str, edited: str, entry: str, inserted: bool, applied: list[tuple[str, str]]) -> bool:
    """True when the edit is exactly the applied rewordings plus the entry: undoing both gives the original back.

    The text outside [0.11.6] must be byte-identical. Inside it, removing the inserted entry and turning each applied
    replacement back into its old text must reproduce the original section, so a step that also moved, dropped or
    duplicated anything else is caught. (Every new text occurs nowhere in the original, so each is undone once.)"""
    o_start, o_end = _section_bounds(original)
    e_start, e_end = _section_bounds(edited)
    if original[:o_start] != edited[:e_start] or original[o_end:] != edited[e_end:]:
        return False
    section = edited[e_start:e_end]
    if inserted:
        if section.count(entry + "\n") != 1:
            return False
        section = section.replace(entry + "\n", "", 1)
    for old, new in reversed(applied):
        if section.count(new) != 1:
            return False
        section = section.replace(new, old, 1)
    return section == original[o_start:o_end]


def _verify(texts: dict[str, str]) -> None:
    """The edited tree's invariants: what the gates read, checked here so a wrong edit is refused before it is written."""
    version, pins, recurrence, every = _pyproject(texts["pyproject.toml"])
    if recurrence != [_NEW_MODEL, _NEW_APP, _CLIENT]:
        _refuse(f"pyproject.toml's [recurrence] is {recurrence}")
    if every != [_ALL]:
        _refuse(f"pyproject.toml's [all] is {every}, expected [{_ALL!r}]")
    # The matrix keys a package by its bare name: an extras marker has no column (juniper-ml#2062).
    bare: dict[str, str] = {}
    for pkg, spec in pins.items():
        if bare.setdefault(pkg.split("[", 1)[0], spec) != spec:
            _refuse(f"pyproject.toml gives {pkg.split('[', 1)[0]} two specs: {bare[pkg.split('[', 1)[0]]} and {spec}")
    for pkg, spec in _MATRIX_FLOORS.items():
        if bare.get(pkg) != spec:
            _refuse(f"pyproject.toml pins {pkg}{bare.get(pkg, ' (absent)')}, expected {pkg}{spec}")
    row = _render_row([bare[pkg] for pkg in _MATRIX_FLOORS])
    reference = texts["docs/REFERENCE.md"]
    if row != _ROW or reference.count(_ROW) != 1:
        _refuse(f"the 0.11.x row rendered from pyproject.toml is\n  {row}\nbut docs/REFERENCE.md must hold\n  {_ROW}\nexactly once (found {reference.count(_ROW)})")
    if reference.count(_REFERENCE_VERSION_CELL) != 1:
        _refuse(f"docs/REFERENCE.md's Package Overview Version cell is not {_VERSION} (propose.py writes it)")
    declares = [line for line in reference.split("\n") if "declares the following pins." in line]
    clauses = re.findall(r"(\d+\.\d+\.\d+) sets them to ", reference)
    if declares != [_SENTENCE_NEW] or clauses != [_VERSION]:
        _refuse(f"docs/REFERENCE.md: the 'declares' paragraph is not the new one-line paragraph, or its 'sets them to' clauses are {clauses}")
    for rel in ("pyproject.toml", "tests/test_pyproject_extras.py", "AGENTS.md", "README.md", "docs/QUICK_START.md", "docs/REFERENCE.md"):
        for stale in (_OLD_APP, "`>=0.8.1,<0.9.0`", _OLD_MODEL):
            # docs/REFERENCE.md keeps the old pins as history in its paragraph, and the 0.8.0 repair recipe.
            allowed = {"docs/REFERENCE.md": {_OLD_APP: 3, "`>=0.8.1,<0.9.0`": 0, _OLD_MODEL: 2}}.get(rel, {}).get(stale, 0)
            if texts[rel].count(stale) != allowed:
                _refuse(f"{rel} names {stale!r} {texts[rel].count(stale)} time(s), expected {allowed}")
    if version != _VERSION:
        _refuse(f"pyproject.toml declares {version}, not {_VERSION}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="report only; write nothing (exit 1 while an edit is owed)")
    args = ap.parse_args()
    owed: list[str] = []
    done: list[str] = []

    rels = ("pyproject.toml", "tests/test_pyproject_extras.py", "AGENTS.md", "README.md", "docs/QUICK_START.md", "docs/REFERENCE.md", "CHANGELOG.md")
    original = {rel: (_REPO / rel).read_text(encoding="utf-8") for rel in rels}
    version, _, _, _ = _pyproject(original["pyproject.toml"])
    if version != _VERSION:
        _refuse(f"pyproject.toml declares {version}, not {_VERSION} -- run this on the proposal branch")
    start, _ = _section_bounds(original["CHANGELOG.md"])
    if original["CHANGELOG.md"].count("## [Unreleased]") != 1 or original["CHANGELOG.md"][start - len(_UNRELEASED) : start] != _UNRELEASED:
        _refuse(f"CHANGELOG.md: '## [Unreleased]' must be empty and sit directly above '## [{_VERSION}]' -- re-home what it holds first")
    if f"## [{_PREVIOUS}] - " not in original["CHANGELOG.md"]:
        _refuse(f"CHANGELOG.md has no [{_PREVIOUS}] section")

    entry = _entry()
    applied: list[tuple[str, str]] = []
    edited = _apply_all(original, entry, owed, done, applied)
    _verify(edited)

    # The output must be a tree on which every step finds its target: a step that put the right text in the wrong
    # place is refused here, before anything is written.
    still_owed: list[str] = []
    again = _apply_all(edited, entry, still_owed, [])
    if still_owed or again != edited:
        _refuse(f"the edited text is not at its target; still owed: {still_owed}")

    # Conservation: the CHANGELOG changes by exactly the rewordings this run applied and the entry, and nothing else.
    if not _conserved(original["CHANGELOG.md"], edited["CHANGELOG.md"], entry, _CL_SITE in owed, applied):
        _refuse("CHANGELOG.md: the edit is not exactly the applied rewordings plus the entry")

    for site in done:
        print(f"  = {site}: already at target")
    for site in owed:
        print(f"  ~ {site}: {'owed' if args.check else 'written'}")
    if args.check:
        print("--check: nothing written")
        return 1 if owed else 0
    for rel in rels:
        if edited[rel] != original[rel]:
            (_REPO / rel).write_text(edited[rel], encoding="utf-8")
    return 0


if __name__ == "__main__":
    try:
        _status = main()
    except SystemExit:
        raise
    except Exception as error:  # noqa: BLE001 -- a malformed input is a refusal (exit 2), never "an edit is owed" (exit 1)
        print(f"ERROR: {type(error).__name__}: {error}", file=sys.stderr)
        raise SystemExit(2) from error
    raise SystemExit(_status)
