#!/usr/bin/env python3
"""The co-change commit of the juniper-recurrence 0.9.0 release proposal: the two security floors, the `[0.9.0]`
CHANGELOG text made true on release day, and the carriers that state the old floors or the old version.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-08
Status: ad-hoc -- one-off (the juniper-recurrence 0.9.0 cut)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-07_lmu-followups-r3b-landed-app-0-9-0-release-next.md
         (steps 4 and 5); util/ad-hoc/2026-12-08_juniper_recurrence_0_9_0_security_notes_header.py (the same cut's
         notes header); notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md (R19)

Why this exists
---------------
The Overtoad's ruling 2 of 2026-12-05 releases the app once, as 0.9.0, carrying #252, R3b and ruling 1 of
2026-11-09's floors (R19). ``propose.py`` bumps the version, moves ``[Unreleased]`` to ``[0.9.0]`` and edits
``AGENTS.md``; it does not raise floors, and it does not read the section it moves. That section is ~217 lines
written on ``main`` from 2026-11-04 on, and much of it compares with ``main``'s state just before each change, not
with 0.8.1, which is what a reader of the Release compares with:

* the ``### Security`` entry ends "The ``pyproject.toml`` floors move in the next release PR". This PR is that one.
* #252's and R3b's entries describe model ranges (``>=0.7.0,<0.9.0``) and a lock (0.7.0) that no release carried;
  0.8.1 shipped ``>=0.6.0,<0.7.0`` and locked 0.6.0. "A request that omits the field fits exactly what it fitted
  before" is false against 0.8.1, whose model (0.6.0) lacks #246 and #245.
* nothing said that juniper-ml 0.11.5 caps ``[recurrence]`` below 0.9.0, that a snapshot saved with ``"current"``
  restores silently wrong into 0.8.1, that the client cannot send the new field (juniper-recurrence#267), or that a
  plain ``pip install -U`` leaves an extra's floor unapplied.
* "is being cut", "today", "no longer", "so far", "the rename", "a companion PR", a bare "#767" (a juniper-cascor PR)
  and a bench test against a model 0.9.0 cannot install.
* three commits in the tag window have no entry: the ceilings #259 and #263, and #260's test configuration.
* the app's README, which is the package's PyPI page, says "Version: 0.2.0" and that every release so far predates
  the one-artifact publisher; ``AGENTS.md`` and ``conf/conda_environment.yaml`` state the old floors.

Two independent release-day reviews of the rendered notes (an outside reader re-deriving every claim, findings C-1 to
C-17; completeness, upgrade consequences and the security header, findings S-1 to S-21) produced most of these
corrections. Their texts are folded in here, so this script alone reproduces the release commit. The Release body and
``notes/releases/RELEASE_NOTES_juniper-recurrence_v0.9.0.md`` are rendered from the section and cannot be re-cut.

Every edit is exact text, bounded to the section it belongs to (or to its file), and must find its anchor exactly
once, as old text or as new text.

Usage
-----
    python3 util/ad-hoc/2026-12-08_juniper_recurrence_0_9_0_cut_cochanges.py --root <juniper-recurrence checkout>
    python3 util/ad-hoc/2026-12-08_juniper_recurrence_0_9_0_cut_cochanges.py --root <checkout> --check

``--root`` is a juniper-recurrence checkout on which the proposal's own commit is applied (``## [0.9.0]`` exists).
Without ``--check`` it applies what is owed, then re-checks its own output. With ``--check`` it writes nothing.
Exit codes: 0 = nothing owed (after applying, or already); 1 = ``--check`` found edits owed; 2 = refused (an anchor
found neither as old nor as new text exactly once, a section boundary missing, or the result failed its re-check).
"""

from __future__ import annotations

import argparse
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

CHANGELOG = "juniper-recurrence/CHANGELOG.md"
PYPROJECT = "juniper-recurrence/pyproject.toml"
README = "juniper-recurrence/README.md"
AGENTS = "AGENTS.md"
CONDA = "conf/conda_environment.yaml"
SECTION_090 = ("\n## [0.9.0] - ", "\n## [0.8.1] - 2026-11-04\n")
DEPENDENCIES = ("\ndependencies = [\n", "\n]\n\n[project.optional-dependencies]\n")
OBSERVABILITY = ("\nobservability = [\n", "\ntorch = [\n")
WHOLE = None

EXPECTED_FLOORS = {
    "juniper-service-core": ">=0.7.2,<0.8.0",
    "juniper-observability[prometheus]": ">=0.4.2,<0.5.0",
}


class Refused(Exception):
    """An anchor or a section boundary is not where the edit expects it (exit 2)."""


@dataclass(frozen=True)
class Edit:
    name: str
    rel: str
    section: "tuple | None"
    old: str
    new: str


EDITS = (
    # ---- pyproject.toml: the R19 floors ------------------------------------------------------------------------
    Edit(
        "pyproject: juniper-service-core floor 0.7.2",
        PYPROJECT,
        DEPENDENCIES,
        "    # no longer adds a table entry for every unseen client address.\n"
        '    "juniper-service-core>=0.7.1,<0.8.0",\n',
        "    # no longer adds a table entry for every unseen client address.\n"
        "    # Floor raised to 0.7.2 (0.9.0, 2026-12-08; ruling 1 of 2026-11-09, R19 of juniper-ml's\n"
        "    # R-OBS-SC-2 follow-ups): the image lock has pinned 0.7.2 since #233, and 0.7.2 rounds the\n"
        "    # default FailedAuthThrottle's Retry-After up instead of truncating it. The SecurityMiddleware\n"
        "    # that app.py adds builds that throttle, which acts only when API keys are configured.\n"
        '    "juniper-service-core>=0.7.2,<0.8.0",\n',
    ),
    Edit(
        "pyproject: juniper-observability floor 0.4.2",
        PYPROJECT,
        OBSERVABILITY,
        "    # configure_sentry no longer sends frame-local variables, which could hold the real key.\n"
        '    "juniper-observability[prometheus]>=0.4.1,<0.5.0",\n',
        "    # configure_sentry no longer sends frame-local variables, which could hold the real key.\n"
        "    # Floor 0.4.2 (0.9.0, 2026-12-08; ruling 1 of 2026-11-09, R19): configure_sentry scrubs\n"
        "    # transactions, parsed cookies and four more credential headers. This app never configures\n"
        "    # Sentry, so the floor is consistency with the image lock (0.4.2 since #233) and the sibling\n"
        "    # services.\n"
        '    "juniper-observability[prometheus]>=0.4.2,<0.5.0",\n',
    ),
    # ---- CHANGELOG [0.9.0] ### Added --------------------------------------------------------------------------
    Edit(
        "Added (R3b): an omitted field keeps the drive, not 0.8.1's fit (C-2, S-3)",
        CHANGELOG,
        SECTION_090,
        "  first never enters. A request that omits the field fits exactly what it fitted before.\n",
        "  first never enters. A request that omits the field keeps the drive every earlier release used; against 0.8.1 its\n"
        "  fit can still differ through the model floor (#246 and #245, under `### Fixed`).\n",
    ),
    Edit(
        "Added (R3b): the required diagnostics field and older services (S-16)",
        CHANGELOG,
        SECTION_090,
        "    `training diagnostics` and `cross-validation diagnostics` log lines carry it with the rest of the block.\n",
        "    `training diagnostics` and `cross-validation diagnostics` log lines carry it with the rest of the block. Being\n"
        "    required, it makes this release's response models (`juniper_recurrence.schemas`) refuse a `diagnostics` body from\n"
        "    an older service; `juniper-recurrence-client` returns those bodies as served and reads none of their fields, so\n"
        "    it is unaffected.\n",
    ),
    Edit(
        "Added (R3b): the companion PR is juniper-ml#2917; the client gap is #267",
        CHANGELOG,
        SECTION_090,
        "  - juniper-ml's experiment runner (`util/experiments/run_experiment.py`) adds `alignment` to its `train:` allowlist\n"
        "    in a companion PR, forwards it to both routes, and stops a run whose service ignored it (an app older than this\n"
        "    field answers 200 without applying it: pydantic drops a key the request model does not define).\n",
        "  - juniper-ml's experiment runner (`util/experiments/run_experiment.py`) adds `alignment` to its `train:` allowlist\n"
        "    (juniper-ml#2917, merged 2026-12-07), forwards it to both routes, and stops a run whose service ignored it (an\n"
        "    app older than this field answers 200 without applying it: pydantic drops a key the request model does not\n"
        "    define).\n"
        "  - The HTTP client cannot send the field yet: `juniper-recurrence-client` 0.3.1's `train()` and `crossval()` take a\n"
        "    fixed set of keyword arguments, and `alignment` is not among them (juniper-recurrence#267, open). A request sent\n"
        "    without the client can carry it.\n",
    ),
    Edit(
        "Added (R3b): what the model floor adds to the API, and the rollback hazard (C-3, S-4)",
        CHANGELOG,
        SECTION_090,
        "  - Not changed: the model's topology meta and the snapshot meta already carry `alignment` from\n"
        "    juniper-recurrence-model 0.8.0, so `GET /v1/model` and the snapshot routes report it with no app change, and a\n"
        "    snapshot restores with the alignment it was saved with.\n",
        "  - Also new, through the model floor and with no app code: juniper-recurrence-model 0.8.0's topology meta and\n"
        "    snapshot meta carry `alignment`, so from this release `GET /v1/model` (`topology.meta.alignment`) and the snapshot\n"
        "    routes report it, and a snapshot restores with the alignment it was saved with; one saved by an earlier release\n"
        "    has none and restores as `\"previous\"`.\n"
        "  - **Do not restore a snapshot saved with `\"current\"` into an older service.** 0.8.1 and earlier run\n"
        "    juniper-recurrence-model 0.6.0 or older, whose loader ignores the key, so such a snapshot loads there without an\n"
        "    error, as a `\"previous\"` model whose predictions differ (juniper-recurrence-model 0.8.0's notes say the same).\n",
    ),
    Edit(
        "Added (3.15): the four lanes, not every CI test job (C-11)",
        CHANGELOG,
        SECTION_090,
        "- **CI runs every lane's tests on Python 3.15 as well, as an informational leg that blocks nothing** (repo-wide,\n"
        "  recorded here as the bench is). Phase 1 of the ecosystem's Python 3.15 migration (the Overtoad's request of\n"
        "  2026-11-14): 3.15 results are reported, and no merge, commit or deployment waits on them.\n",
        "- **CI runs the app, model, client and bench lanes' tests on Python 3.15 as well, as an informational leg that\n"
        "  blocks nothing** (repo-wide, recorded here as the bench is). Phase 1 of the ecosystem's Python 3.15 migration (the\n"
        "  Overtoad's request of 2026-11-14): 3.15 results are reported, and no merge, commit or deployment waits on them.\n",
    ),
    Edit(
        "Added (3.15): which AGENTS.md and README (C-12)",
        CHANGELOG,
        SECTION_090,
        "  - `AGENTS.md` § Testing and the README's Development section describe the leg.\n",
        "  - The repository's `AGENTS.md` § Testing and its root `README.md` § Development describe the leg.\n",
    ),
    # ---- CHANGELOG [0.9.0] ### Changed ------------------------------------------------------------------------
    Edit(
        "Changed (R3b): compare with 0.8.1; the four unreleased steps; the lock; juniper-ml's caps (S-2)",
        CHANGELOG,
        SECTION_090,
        "- **`juniper-recurrence-model` is floored at 0.8.0, and the image lock moves to it** (#247, R3b). The three model\n"
        "  ranges (`dependencies`, `[torch]`, `[bench-torch]`) move from `>=0.7.0,<0.9.0` to `>=0.8.0,<0.9.0`: the\n"
        "  `alignment` keyword and read-only property the new field uses first ship in 0.8.0 (#261, on PyPI since 2026-12-07),\n"
        "  and on 0.7.0 every fit would raise `TypeError`. `requirements.lock` moves `juniper-recurrence-model` 0.7.0 -> 0.8.0\n"
        "  alone (TARGETED; 31 pins, unchanged count), with a dated header paragraph; 0.8.0's PyPI `requires_dist` equals\n"
        "  0.7.0's, so no other pin can move.\n",
        "- **`juniper-recurrence-model` is floored at 0.8.0, and the image lock moves to it** (#247, R3b). The three model\n"
        "  ranges (`dependencies`, `[torch]`, `[bench-torch]`) are `>=0.8.0,<0.9.0`, where 0.8.1 shipped `>=0.6.0,<0.7.0`:\n"
        "  the `alignment` keyword and read-only property the new field uses first ship in 0.8.0 (#261, on PyPI since\n"
        "  2026-12-07), and on 0.7.0 every fit would raise `TypeError`. The image lock pins `juniper-recurrence-model` 0.8.0,\n"
        "  where 0.8.1's pinned 0.6.0.\n"
        "  - The ranges reached `>=0.8.0,<0.9.0` in four steps on `main`, none of them released on its own: the ceiling went\n"
        "    to `<0.8.0` (#259) and then to `<0.9.0` (#263), each before that model release was cut; #252 floored them at\n"
        "    0.7.0 (under `### Fixed`); and R3b floored them at 0.8.0.\n"
        "  - R3b's lock move was 0.7.0 -> 0.8.0 alone (TARGETED; 31 pins, unchanged count), with a dated header paragraph;\n"
        "    0.8.0's PyPI `requires_dist` equals 0.7.0's, so no other pin can move. Against 0.8.1's image this release moves\n"
        "    three pins: the model, and the two under `### Security`.\n"
        "  - **juniper-ml does not admit this release yet.** Its newest release, 0.11.5, caps the `[recurrence]` extra, and\n"
        "    so `[all]`, at `juniper-recurrence<0.9.0` and `juniper-recurrence-model<0.7.0`. So `pip install \"juniper-ml[all]\"`\n"
        "    installs 0.8.1, asking for `juniper-ml[all]` and `juniper-recurrence==0.9.0` together fails to resolve, and\n"
        "    `pip install -U \"juniper-ml[all]\"` over an environment holding 0.9.0 moves the app back to 0.8.1 and the model to\n"
        "    0.6.0 (see the snapshot warning under `### Added`). `pip install -U juniper-recurrence` in an environment built\n"
        "    through juniper-ml installs 0.9.0 past those caps with no warning, and `pip check` stays clean: pip does not\n"
        "    record which extras were installed, so it does not check a requirement that sits under one.\n",
    ),
    Edit(
        "Changed (bench caps): juniper-data 0.18.0 is on PyPI; #265 widened the caps (C-16)",
        CHANGELOG,
        SECTION_090,
        "  unchanged at `>=0.9.0`). juniper-data 0.18.0 is being cut (the Overtoad's rulings of 2026-12-04 and 2026-12-05), and\n"
        "  juniper-ml's `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md` (§5, R-DATA-2) widens these\n"
        "  caps before its Release, so a fresh `.[bench,bench-equities]` install resolves it once it is published.\n",
        "  unchanged at `>=0.9.0`). juniper-data 0.18.0 is on PyPI since 2026-12-07, cut under the Overtoad's rulings of\n"
        "  2026-12-04 and 2026-12-05. juniper-ml's `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md`\n"
        "  (§5, R-DATA-2) has these caps widened before juniper-data's Release, which #265 did on 2026-12-05, so a fresh\n"
        "  `.[bench,bench-equities]` install resolves it.\n",
    ),
    Edit(
        "Changed (bench caps): tested with the pair this release installs (C-4, S-10)",
        CHANGELOG,
        SECTION_090,
        "  - **Tested.** `python -m pytest bench/ -ra -p no:dash -p no:playwright`, this lane's command, against juniper-data\n"
        "    0.18.0's tree (`main` at `a8c36db3` plus the version bump) and juniper-recurrence-model 0.7.0 from PyPI, installed\n"
        "    with `.[test,bench,bench-plots]` on Python 3.14: 40 passed, 1 skipped (torch absent, as in CI).\n",
        "  - **Tested.** CI's bench lane, `python -m pytest bench/ -ra -p no:dash -p no:playwright` over\n"
        "    `./juniper-recurrence[test,bench,bench-plots]`, on `main` at `d9f1005f` (the code this release ships) resolved\n"
        "    juniper-data 0.18.0 and juniper-recurrence-model 0.8.0 from PyPI: 40 passed, 1 skipped (torch absent) on\n"
        "    Python 3.12, 3.13, 3.14 and 3.15 (run 47885053246, 2026-12-07).\n",
    ),
    # ---- CHANGELOG [0.9.0] ### Fixed --------------------------------------------------------------------------
    Edit(
        "Fixed (one artifact): juniper-cascor#767, not #767 (C-7)",
        CHANGELOG,
        SECTION_090,
        "  repo-wide CI changes are). The port of juniper-cascor#763 and #767, after the Overtoad's directive of 2026-11-15:\n",
        "  repo-wide CI changes are). The port of juniper-cascor#763 and juniper-cascor#767, after the Overtoad's directive\n"
        "  of 2026-11-15:\n",
    ),
    Edit(
        "Fixed (one artifact): 'so far' is dated (C-13)",
        CHANGELOG,
        SECTION_090,
        "  release so far is byte-identical on the two indexes (26 versions compared on 2026-11-15), but nothing checked it:\n",
        "  release before this change was byte-identical on the two indexes (26 versions compared on 2026-11-15), but nothing\n"
        "  checked it:\n",
    ),
    Edit(
        "Fixed (3.15 green legs): a follow-up to an unreleased leg (C-9)",
        CHANGELOG,
        SECTION_090,
        "- **A failing informational Python 3.15 leg no longer shows as a failed check** (repo-wide, recorded here as the\n"
        "  bench is; the Overtoad's report of 2026-11-15: the 3.15 checks \"are supposed to produce an informational message\n",
        "- **A failing informational Python 3.15 leg concludes green and reports its failures as warnings** (repo-wide,\n"
        "  recorded here as the bench is; a follow-up to the leg under `### Added`, made before any release carried that\n"
        "  leg; the Overtoad's report of 2026-11-15: the 3.15 checks \"are supposed to produce an informational message\n",
    ),
    Edit(
        "Fixed (3.15 green legs): 'pass today' is dated",
        CHANGELOG,
        SECTION_090,
        "  state of `UNSTABLE`, and a failing `gh pr checks`. All four 3.15 legs pass on `main` today, so this lands before\n"
        "  the first red one.\n",
        "  state of `UNSTABLE`, and a failing `gh pr checks`. All four 3.15 legs passed on `main` when this landed on\n"
        "  2026-11-15, so it came before the first red one.\n",
    ),
    Edit(
        "Fixed (3.15 green legs): one warning names the failed steps (C-10)",
        CHANGELOG,
        SECTION_090,
        "    A last step, `Report the informational Python 3.15 result`, reports each failed step as a `::warning`\n"
        "    annotation and as a table in the job summary, and emits a `::notice` when every step passed. The blocking legs\n"
        "    are unchanged: the expression is false on them.\n",
        "    A last step, `Report the informational Python 3.15 result`, names the failed steps in one `::warning`\n"
        "    annotation, writes every step's outcome to a table in the job summary, and emits a `::notice` when every step\n"
        "    passed. The blocking legs are unchanged: the expression is false on them.\n",
    ),
    Edit(
        "Fixed (one-artifact sweep): the owner field is 0.8.1's again (C-8)",
        CHANGELOG,
        SECTION_090,
        "    wheel the install check installed), the workflow-level `permissions` comment (a job's own block replaces it, rather\n"
        "    than adding to it), and the trusted-publisher registration header, whose `owner` field (PyPI's: the GitHub account)\n"
        "    the rename had changed.\n",
        "    wheel the install check installed) and the workflow-level `permissions` comment (a job's own block replaces it,\n"
        "    rather than adding to it). The trusted-publisher registration header's `owner` field, which a rename on `main`\n"
        "    changed after 0.8.1, reads `pcalnon` again, as 0.8.1 shipped it.\n",
    ),
    Edit(
        "Fixed (#252 floor): title",
        CHANGELOG,
        SECTION_090,
        "- **`juniper-recurrence-model` floor raised to `>=0.7.0`, so the GCV default's abstention holds on every install**\n"
        "  (#252). juniper-recurrence-model 0.7.0 (on PyPI since 2026-12-04) carries #246: when GCV finds that the\n",
        "- **`juniper-recurrence-model` is floored past 0.6.0, so the GCV default's abstention holds for every new fit** (#252).\n"
        "  juniper-recurrence-model 0.7.0 (on PyPI since 2026-12-04) carries #246: when GCV finds that the\n",
    ),
    Edit(
        "Fixed (#252 floor): 0.8.1's range; #252's step and R3b's; the shipped lock's resolver run (C-15)",
        CHANGELOG,
        SECTION_090,
        "  −0.00017 for the intercept-only fit. The old range, `>=0.6.0,<0.9.0`, admitted 0.6.0, so\n"
        "  `pip install -U juniper-recurrence` over an environment holding 0.6.0 kept it, while the README said the fit abstains.\n"
        "  - The three model ranges (`dependencies`, `[torch]` and `[bench-torch]`) move to `>=0.7.0,<0.9.0`, and\n"
        "    `tests/test_pyproject_floors.py` passes unchanged: the three ranges and the image lock agree.\n"
        "  - `requirements.lock` moves `juniper-recurrence-model` 0.6.0 -> 0.7.0 and nothing else (31 pins; its header records\n"
        "    the move), so the image serves the fix. 0.7.0's PyPI `requires_dist` equals 0.6.0's, and pip's resolver, run for\n"
        "    Python 3.13 with every other pin as a constraint, resolves exactly the lock's 31 pins on x86_64 and on aarch64.\n"
        "    The new pin is a pure-Python wheel, and the arm64 pre-flight passes for all 31 pins.\n",
        "  −0.00017 for the intercept-only fit. 0.8.1's range, `>=0.6.0,<0.7.0`, admits no release with #246, while its\n"
        "  README said the fit abstains.\n"
        "  - #252 floored the three model ranges (`dependencies`, `[torch]` and `[bench-torch]`) at 0.7.0 and moved\n"
        "    `requirements.lock` 0.6.0 -> 0.7.0 and nothing else; R3b then floored and locked 0.8.0 (`### Changed`), which\n"
        "    carries #246 as well. `tests/test_pyproject_floors.py` passes unchanged at both steps: the three ranges and the\n"
        "    image lock agree.\n"
        "  - 0.7.0's PyPI `requires_dist` equals 0.6.0's, as 0.8.0's equals 0.7.0's, so neither move could shift another pin.\n"
        "    For the shipped lock (model 0.8.0), pip's resolver, run for Python 3.13 with every other pin as a constraint,\n"
        "    resolved exactly its 31 pins on x86_64 and on aarch64 (its header records the run); the new pin is a\n"
        "    pure-Python wheel, and the arm64 pre-flight passes for all 31 pins.\n",
    ),
    Edit(
        "Fixed (#252 floor): a restored snapshot keeps its saved fit (S-5)",
        CHANGELOG,
        SECTION_090,
        # The anchor runs into the next entry's first line: an appended bullet must break the old text, or the
        # counts cannot tell an applied edit from an owed one (the new text would contain the old).
        "    scale) is held at its train mean instead of being standardized by that spread.\n"
        "\n"
        "- **The GCV default's abstention is stated as the behavior",
        "    scale) is held at its train mean instead of being standardized by that spread.\n"
        "  - Both apply to a new fit. A snapshot saved by 0.8.1 or earlier restores its saved coefficients and train\n"
        "    statistics, so a null-model fit saved then still predicts with the best grid point's fit until it is refit.\n"
        "\n"
        "- **The GCV default's abstention is stated as the behavior",
    ),
    Edit(
        "Fixed (#252 text): the floor is 0.8.0",
        CHANGELOG,
        SECTION_090,
        "  described the abstention #246 delivers, which 0.6.0 did not; with the floor at 0.7.0 every install has it.\n",
        "  described the abstention #246 delivers, which 0.6.0 did not; with the floor at 0.8.0 (#252 set 0.7.0), every new\n"
        "  fit has it.\n",
    ),
    Edit(
        "Fixed (#252 text) scoped, and #260's entry (S-18)",
        CHANGELOG,
        SECTION_090,
        "    target's train mean) and when the flag is null, and no longer names a model release. No field, type or value\n"
        "    changes.\n"
        "\n"
        "### Security\n",
        "    target's train mean) and when the flag is null, and no longer names a model release. #252 changes no field, type\n"
        "    or value (R3b's new `alignment` field is under `### Added`).\n"
        "\n"
        "- **The test suite collects again under opentelemetry-api 1.46.0** (#260; test configuration only, the package is\n"
        "  unchanged). opentelemetry-api 1.46.0 (PyPI 2026-12-04) warns at import of its private `opentelemetry._logs`\n"
        "  module, which fastapi 0.165.1 imports during `import fastapi`, so under the suite's `filterwarnings = [\"error\"]`\n"
        "  every test module that imports fastapi failed at collection: 13 errors on Python 3.12, 3.13 and 3.14.\n"
        "  `pyproject.toml`'s pytest configuration ignores that one message as a `DeprecationWarning`; every other warning\n"
        "  still fails the suite.\n"
        "\n"
        "### Security\n",
    ),
    # ---- CHANGELOG [0.9.0] ### Security -----------------------------------------------------------------------
    Edit(
        "Security: two patches; the floors as they are; #233's two pins against 0.8.1's three (C-14, S-9, C-6, C-1)",
        CHANGELOG,
        SECTION_090,
        "- **The image picks up R-OBS-SC-2's two security patches.** `requirements.lock` moves\n"
        "  `juniper-observability` 0.4.1 -> 0.4.2 and `juniper-service-core` 0.7.1 -> 0.7.2, and nothing\n"
        "  else (31 pins; its header records the regeneration). The image installs that lock\n"
        "  (`Dockerfile:36`).\n",
        "- **The image picks up R-OBS-SC-2's two patches; the package floors service-core at 0.7.2, and\n"
        "  observability at 0.4.2 under its optional `[observability]` extra.** `requirements.lock` moves\n"
        "  `juniper-observability` 0.4.1 -> 0.4.2 and `juniper-service-core` 0.7.1 -> 0.7.2\n"
        "  (juniper-recurrence#233 moved those two pins and nothing else; 31 pins; its header records the\n"
        "  regeneration). Against 0.8.1's lock the model pin moves too (`### Changed`). The image installs\n"
        "  that lock (`Dockerfile:36`), and 0.9.0's image is the first published with either patch.\n",
    ),
    Edit(
        "Security: the throttle acts only with API keys (S-7)",
        CHANGELOG,
        SECTION_090,
        "    rejected again. 0.7.2 rounds the wait up, with the same floor of 1.\n",
        "    rejected again. 0.7.2 rounds the wait up, with the same floor of 1. The throttle counts only\n"
        "    401s, so it acts only where API keys are configured (`JUNIPER_RECURRENCE_API_KEYS` or\n"
        "    `JUNIPER_RECURRENCE_API_KEYS_FILE`), after 10 failed attempts from one address within 60 s\n"
        "    (service-core's defaults); without keys nothing changes.\n",
    ),
    Edit(
        "Security: observability's fixes are its Sentry module's (S-17)",
        CHANGELOG,
        SECTION_090,
        "  - **observability 0.4.2**'s fixes are all in `configure_sentry`, and this image has no Sentry\n"
        "    path (the lock installs no `sentry-sdk`), so that pin is consistency with the sibling services.\n",
        "  - **observability 0.4.2**'s fixes are all in its Sentry module (`configure_sentry` and the hook it\n"
        "    installs). This service calls neither, however it is installed, and the image has no `sentry-sdk`,\n"
        "    so that pin is consistency with the sibling services.\n",
    ),
    Edit(
        "Security: the floors move in this release (R19); an extra's floor needs the extra named (C-5, S-1)",
        CHANGELOG,
        SECTION_090,
        "    Both new pins are pure-Python wheels, and the arm64 pre-flight passes for all 31 pins. The\n"
        "    `pyproject.toml` floors move in the next release PR.\n",
        "    Both new pins are pure-Python wheels, and the arm64 pre-flight passes for all 31 pins.\n"
        "  - **The floors move in this release** (ruling 1 of 2026-11-09; R19 of juniper-ml's\n"
        "    `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`):\n"
        "    `juniper-service-core>=0.7.2,<0.8.0` in `dependencies` and\n"
        "    `juniper-observability[prometheus]>=0.4.2,<0.5.0` in `[observability]`, where 0.8.1 floored 0.7.1\n"
        "    and 0.4.1. So `pip install -U juniper-recurrence` moves an environment off service-core 0.7.1.\n"
        "    It leaves observability alone, since pip does not remember an extra installed earlier: only\n"
        "    `pip install -U \"juniper-recurrence[observability]\"` moves an environment off 0.4.1. The lock\n"
        "    already pins both, so it does not move.\n",
    ),
    # ---- carriers ---------------------------------------------------------------------------------------------
    Edit(
        "README (the PyPI page): the version header (S-12)",
        README,
        WHOLE,
        "**Version**: 0.2.0\n",
        "**Version**: 0.9.0\n",
    ),
    Edit(
        "README (the PyPI page): which tags predate the one-artifact publisher, and which set skip-existing (R2-1, R2-4)",
        README,
        WHOLE,
        "**Each rung acts on the workflow file as of the tag.** A tag cut before the one-artifact publish change merged\n"
        "(juniper-recurrence#236, 2026-11-15), every release so far included, has the old workflow: no republish job,\n"
        "`skip-existing` on both uploads, no sha256 check, a rebuild on every dispatch, and a 7-day artifact. Never dispatch\n"
        "such a tag: a plain dispatch would rebuild, skip the TestPyPI upload, test TestPyPI's original files and then push the\n"
        "rebuild to PyPI (the juniper-ci-tools 0.9.1 defect, which \"Re-run all jobs\" caused there). For such a tag, use **Re-run\n"
        "failed jobs** on its release run within 7 days of it; otherwise cut a new patch version. A tag cut after #236 and before\n"
        "this change runs rung 1 without the check of the release run's TestPyPI jobs.\n",
        "**Each rung acts on the workflow file as of the tag.** A tag cut before the one-artifact publish change merged\n"
        "(juniper-recurrence#236, 2026-11-15) has the old workflow: every app release before 0.9.0, every client release to\n"
        "0.3.1 and every model release to 0.6.0. That workflow has no republish job, no sha256 check, a rebuild on every\n"
        "dispatch and a 7-day artifact; from app 0.3.0, client 0.3.0 and model 0.2.0 on, both uploads also set `skip-existing`\n"
        "(the earlier tags' runs fired on the tag push and set none). Never dispatch such a tag: where `skip-existing` is set,\n"
        "a plain dispatch would rebuild, skip the TestPyPI upload, test TestPyPI's original files and then push the\n"
        "rebuild to PyPI (the juniper-ci-tools 0.9.1 defect, which \"Re-run all jobs\" caused there). For such a tag, use **Re-run\n"
        "failed jobs** on its release run within 7 days of it; otherwise cut a new patch version. A tag cut after #236 and before\n"
        "juniper-recurrence#241 (2026-11-26) would run rung 1 without the check of the release run's TestPyPI jobs; no tag was\n"
        "cut in that window.\n",
    ),
    Edit(
        "AGENTS.md: the app's observability floor (S-13)",
        AGENTS,
        WHOLE,
        "(`[prometheus]>=0.4.0` for the app's `/metrics`;",
        "(`[prometheus]>=0.4.2` for the app's `/metrics`;",
    ),
    Edit(
        "AGENTS.md: the status line defers to the version table (S-14)",
        AGENTS,
        WHOLE,
        "Live monorepo: the application (`juniper-recurrence` 0.3.0), the model core (`juniper-recurrence-model` 0.2.0), and"
        " the HTTP client (`juniper-recurrence-client` 0.2.0) are all published to PyPI",
        "Live monorepo: the application, the model core and the HTTP client (versions in the table above) are all published"
        " to PyPI",
    ),
    Edit(
        "conda spec: Last Modified (S-11)",
        CONDA,
        WHOLE,
        "# Last Modified: 2026-12-04\n",
        "# Last Modified: 2026-12-08\n",
    ),
    Edit(
        "conda spec: juniper-service-core floor (S-11)",
        CONDA,
        WHOLE,
        "      - juniper-service-core>=0.7.1,<0.8.0\n",
        "      - juniper-service-core>=0.7.2,<0.8.0\n",
    ),
    Edit(
        "conda spec: juniper-observability floor (S-11)",
        CONDA,
        WHOLE,
        "      - juniper-observability[prometheus]>=0.4.1,<0.5.0\n",
        "      - juniper-observability[prometheus]>=0.4.2,<0.5.0\n",
    ),
)


def _bounds(text: str, section: "tuple | None", rel: str) -> tuple:
    if section is None:
        return 0, len(text)
    start, end = section
    if text.count(start) != 1 or text.count(end) != 1:
        raise Refused(f"{rel}: section boundaries {section!r} are not unique ({text.count(start)}, {text.count(end)})")
    lo = text.index(start)
    hi = text.index(end, lo)
    if lo >= hi:
        raise Refused(f"{rel}: section boundaries {section!r} are out of order")
    return lo, hi


def state(text: str, edit: Edit) -> str:
    """'owed' (old text once, new text absent), 'applied' (new once, old absent), else Refused."""
    lo, hi = _bounds(text, edit.section, edit.rel)
    seg = text[lo:hi]
    n_old, n_new = seg.count(edit.old), seg.count(edit.new)
    if n_old == 1 and n_new == 0:
        return "owed"
    if n_new == 1 and n_old == 0:
        return "applied"
    raise Refused(f"{edit.rel}: '{edit.name}': old text {n_old}x, new text {n_new}x in its section (want 1 and 0, or 0 and 1)")


def apply(text: str, edit: Edit) -> str:
    lo, hi = _bounds(text, edit.section, edit.rel)
    seg = text[lo:hi]
    return text[:lo] + seg.replace(edit.old, edit.new, 1) + text[hi:]


def _floor_lines(reqs: list, name: str) -> list:
    return [r for r in reqs if r.startswith(name) and r[len(name):len(name) + 1] in "<>=!~"]


def recheck(texts: dict) -> None:
    """The result's own checks: every edit applied, one [0.9.0] heading, an empty [Unreleased], the floors parse and
    agree with the conda spec, and no stale statement the edits were meant to remove survives in the section."""
    for edit in EDITS:
        if state(texts[edit.rel], edit) != "applied":
            raise Refused(f"re-check: '{edit.name}' is not applied in the result")
    changelog = texts[CHANGELOG]
    if changelog.count("\n## [0.9.0] - ") != 1:
        raise Refused("re-check: the CHANGELOG does not hold exactly one ## [0.9.0] heading")
    unreleased = changelog[changelog.index("\n## [Unreleased]\n") + len("\n## [Unreleased]\n"): changelog.index("\n## [0.9.0] - ")]
    if unreleased.strip():
        raise Refused("re-check: [Unreleased] is not empty")
    lo, hi = _bounds(changelog, SECTION_090, CHANGELOG)
    section = changelog[lo:hi]
    for stale in ("next release PR", "is being cut", "companion PR", "fits exactly what it fitted before", "`>=0.7.0,<0.9.0` to",
                  "and #767", "so far is byte-identical", "today", "no longer shows as a failed check", "the rename had changed"):
        if stale in section:
            raise Refused(f"re-check: the [0.9.0] section still says {stale!r}")
    project = tomllib.loads(texts[PYPROJECT])["project"]
    reqs = list(project["dependencies"]) + list(project["optional-dependencies"]["observability"])
    for name, spec in EXPECTED_FLOORS.items():
        found = _floor_lines(reqs, name)
        if found != [name + spec]:
            raise Refused(f"re-check: pyproject {name}: found {found}, want {[name + spec]}")
        if texts[CONDA].count(f"      - {name}{spec}\n") != 1:
            raise Refused(f"re-check: {CONDA} does not carry {name}{spec} exactly once")


def main(argv: list) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", required=True, help="a juniper-recurrence checkout with the proposal's commit applied")
    ap.add_argument("--check", action="store_true", help="report what is owed; write nothing")
    args = ap.parse_args(argv)
    root = Path(args.root)
    rels = sorted({e.rel for e in EDITS})
    texts = {rel: (root / rel).read_text(encoding="utf-8") for rel in rels}
    try:
        owed = [e for e in EDITS if state(texts[e.rel], e) == "owed"]
        for e in EDITS:
            print(f"{'OWED   ' if e in owed else 'applied'}  {e.name}")
        if args.check:
            if owed:
                print(f"{len(owed)} of {len(EDITS)} edit(s) owed")
                return 1
            recheck(texts)
            print("nothing owed; the re-check passes")
            return 0
        for e in owed:
            texts[e.rel] = apply(texts[e.rel], e)
        recheck(texts)
    except Refused as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 2
    for rel in rels:
        path = root / rel
        if path.read_text(encoding="utf-8") != texts[rel]:
            path.write_text(texts[rel], encoding="utf-8")
            print(f"wrote {rel}")
    print(f"applied {len(owed)} edit(s); the re-check passes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
