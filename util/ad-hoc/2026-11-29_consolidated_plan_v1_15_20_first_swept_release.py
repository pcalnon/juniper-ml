#!/usr/bin/env python3
"""Consolidated development plan v1.15.19 -> v1.15.20: the first Release through a swept publisher, and R-OBS-SC-2's news.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-11-29
Status: ad-hoc — one-off (a record revision of notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: juniper-ml#2700 (v1.15.19); util/ad-hoc/2026-11-29_swept_release_sha256_check.py (the check this records);
         notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md (ml#2695, ml#2705: the news
         it carries); util/ad-hoc/2026-11-29_consolidated_plan_v1_15_19_fix_pass_12.py (the pattern)

Why
---
v1.15.19's session left two record items unowned: the check of the first Release through a swept publisher (gap 16 of
``…REMAINING-TASKS.md``), which it took to be still to come, and the plan's passages that still put juniper-observability
0.4.3 at its ``pypi`` gate or give R-OBS-SC-3 0.4.4. The first had already happened: juniper-ci-tools-v0.10.0
(2026-11-29 01:55:33Z) ran juniper-ml's swept ``publish-ci-tools.yml``, and ``util/ad-hoc/2026-11-29_swept_release_sha256_check.py``
passes it. This revision records that check in section 5's note on the template sweep, with the evidence it adds to the
Overtoad's two open items (provenance, and the publish action's image digest), and marks each stale passage from the
2026-11-29 entries of ``…REMAINING-TASKS.md``: 0.4.3 on PyPI since 2026-11-27, R-OBS-SC-3 at 0.4.5 and 0.4.4 a profiling
patch, R21's second pass and R22 done, R15's two floor PRs merged, and no cascor release before cascor's port.

It records the Overtoad's five rulings of 2026-11-30 (four in one AskUserQuestion, asked 2026-11-29 23:46:54Z, answered
2026-11-30 00:33:05Z): M11-C's pre-build scripts pinned in fix pass 13; M11-E's image digest recorded and its tag
accepted; the tmp/ of six worktrees and one scratch directory archived and the worktrees to be removed (R41, R16, R17);
and the PR to merge when green, once its independent review leaves no BLOCKER or MAJOR open. Review round 1 (1 BLOCKER, 1 MAJOR, 8 MINOR, 7 NIT) added six passages the first draft
missed, and corrected its claim that no record of the template's review held the image digest.

It also records why v1.15.19's writer's ``--check`` exits 1 on ``main`` since juniper-ml#2703: that sweep respelled one
word of the writer's section 5 note three times (British to American), so the writer no longer finds its own text; a
word diff of the note against the writer's text shows no other difference. On v1.15.20 that writer also refuses its
Date, Version and Validation-record anchors, which this revision supersedes, and writes nothing.

Usage
-----
    python3 util/ad-hoc/2026-11-29_consolidated_plan_v1_15_20_first_swept_release.py [--tree DIR] [--check]

An edit already present is skipped, so a re-run is a no-op. An anchor found other than once refuses the whole run before
anything is written, and so does any rise in the number of plan lines over 512 characters (28 before this revision).
``--check`` writes nothing and exits 1 while an edit is pending.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]
PLAN = "notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md"
MAX_LINE = 512

# Multi-line texts are bound to names here rather than written inside a list display: adjacent literals inside a list
# or tuple trip CodeQL's py/implicit-string-concatenation-in-list and flake8-bugbear's B914.
_TNOTE = "§5, the note on the template sweep"
_RT = "`…REMAINING-TASKS.md`"
_RT_29 = _RT + " § \"Checked and changed, 2026-11-26 to 2026-11-29\""
_CHECK = "`util/ad-hoc/2026-11-29_swept_release_sha256_check.py`"
_WRITER = "`util/ad-hoc/2026-11-29_consolidated_plan_v1_15_20_first_swept_release.py`"
_REVIEW = "`reports/2026-11-29_plan-v1-15-20-review/`"
_HANDOFF = "`HO/HANDOFF_2026-11-30_one-artifact-sweep-plan-v1-15-20-first-swept-release-checked-fix-pass-13-next.md`"
_ME = "`quiet-inventing-penguin`"
_SC3 = "R-OBS-SC-3 is now 0.4.5 (the Overtoad's ruling of 2026-11-29), 0.4.4 being a profiling patch"
_ON_PYPI = "0.4.3 has been on PyPI since 2026-11-27"
_ARCHIVE = "`juniper-ml/tmp/worktree-archive-2026-11-30/`"
_CANOPY_LOG = "`juniper-ml/tmp/worktree-archive-2026-11-30/moonlit-percolating-sun/tmp/ports/juniper-canopy/review/ml_obs_043_testpypi_job.log`"
_DIALOG = "AskUserQuestion asked 2026-11-29 23:46:54Z, answered 2026-11-30 00:33:05Z; this record's session"
_TRIO_DONE = "both done on 2026-11-29: the second pass took both to observability 0.4.3 at 02:00Z, and R22 passed in all three environments at 02:01Z"
# Written once each exists: the archive's outcome, review round 2's counts and the gates as run on the final files.
_HOUSEKEEPING_DONE = (
    "      - Moved on 2026-11-30 (renames 00:37:52Z to 00:46:38Z), all seven PROVED (its `SOURCES.tsv`): 1,015,394 files, 13,858 links, 32 special "
    "files and about 20.6 GB, each entry at its new path with its recorded inode, size and mtime. The six `git worktree remove`s are the Overtoad's "
    "to run, since this session's worktree isolation refuses git on another worktree: the archive's `remove_worktrees.bash` (a dry run first; it "
    "keeps the branches; version 1, `remove_worktrees.v1.bash`, never passed `--force`).\n"
    "        - Its dry run (the Overtoad's, and review round 2's at 00:54:45Z) found that git will refuse five of the six removals, since each of the "
    "five holds untracked or modified files outside `tmp/`, which the question did not name. Only `purring-hugging-hippo` is clean.\n"
    "        - This session then copied every such file into the same archive (`<name>/uncommitted/`, with `uncommitted.tsv` and a sha256 manifest) "
    "and classified each against git: `ethereal-munching-peacock`'s 39 and 8 of `moonlit-percolating-sun`'s 9 are on `main`, now or in its "
    "history; the ninth is juniper-ml's port writer as reviewed, before its landing renamed five tuple targets `_` for CodeQL.\n"
    "        - The three R16 trees' 2,547 to 2,663 entries each are the 2026-11-20..22 rename's substitution of a version git holds (2,520 to 2,623 "
    "modified files, 11 links replaced by copies, the rest equal, masked, to versions `main` held, two per tree only once the article the "
    "substitution glued inside an identifier is undone, `byThe Overtoad` and `repoWithThe Overtoad`): no uncommitted work.\n"
    "        - So a `--force` removal loses nothing, and passing `--force` is the Overtoad's to rule: the archive's `remove_worktrees.bash` (version 2) "
    "passes it only with `--force-archived`, after `verify_archived.py` proves the dirty set and each dirty file's content unchanged since the archive, "
    "and every copy intact (the content check is review round 3's: the first version compared only the set of paths).\n"
    "        - **Ruled 2026-11-30** (AskUserQuestion asked 01:29:05Z, answered 09:41:46Z; this record's session): **\"Yes, via --force-archived "
    "(Recommended)\"**: the Overtoad runs version 2 with `--force-archived`, a dry run first and then with `--execute`. Not chosen: \"Only the clean "
    "one now\" and \"Keep all six for now\".\n"
)
_ROUND3 = (
    "    - Round 3, a third independent agent, read round 2's three MAJORs and the work added after round 2: each MAJOR CLOSED; and 0 BLOCKER, "
    "1 MAJOR, 7 MINOR and 3 NIT in the new work.\n"
    "      - The MAJOR, R3-01: `verify_archived.py` never hashed the live files, so a dirty file edited again after the archive would pass, and "
    "`--force` would delete its new content. It now hashes each live file too; the round's own harness, re-run by this session, refuses that case.\n"
    "      - It re-derived all 7,911 archived rows rather than trusting the classifier: each rename-only and link-copy row equals git byte for byte "
    "but where \"owner\" became \"Overtoad\" (46,414 such words, and no other change). Each MINOR and NIT was applied.\n"
)
_ROUND2 = (
    "    - Round 2, a second independent agent, read the corrections and the new text (the rulings, the archive, the handoff): 0 BLOCKER, 3 MAJOR, "
    "4 MINOR and 5 NIT.\n"
    "      - The MAJORs: the check failed good Releases of 3 of the 18 publishers (two name their install step a third way, and juniper-data has its "
    "`notify-consumers` job); the removals read as ready, though git refuses five of the six; and the merge ruling lacked its condition.\n"
    "      - Each was re-checked at its source and applied; the archive of the five worktrees' uncommitted files and `remove_worktrees.bash` "
    "version 2 followed (§6).\n"
    + _ROUND3
)
_GATES = (
    "    - Gates on the final files, each passing:\n"
    "      - the CodeQL prescreen (0 predicted alerts in the two `.py` files), the helpers check (0 problems) and flake8 (0 for B914, F, E9, E2 and B);\n"
    "      - the tmp- and home-path literal gates (the first caught one line of the writer, reworded); `pre-commit run --files` (exit 0, no file "
    "changed), which reaches neither `reports/` nor `prompts/`; and the doc-link check as CI runs it;\n"
    "      - on a probe commit, the symbol-loss and docs-deletion screens (no unwaived finding) and the markdown-structure delta (0 regressions).\n"
)


# --- Header ------------------------------------------------------------------------------------------------------------
_DATE_OLD = "the CodeQL alerts v1.15.18's landing opened, and fix pass 12, probed 2026-11-29)"
_DATE_NEW = (
    "the CodeQL alerts v1.15.18's landing opened, and fix pass 12, probed 2026-11-29; the first Release through a swept publisher, "
    "the R-OBS-SC-2 news of 2026-11-29 and the Overtoad's rulings of 2026-11-30, probed 2026-11-29 and 2026-11-30)"
)

_VERSION_OLD = "- **Version**: 1.15.19\n"
_VERSION_NEW = "- **Version**: 1.15.20\n"

_STATUS_ANCHOR = "  - Planning only: this plan changes no code,"
_STATUS_NEW = (
    "  - v1.15.20 (2026-11-30) records the first Release through a swept publisher and the Overtoad's five rulings of 2026-11-30, and carries "
    + _RT + "'s news of 2026-11-29 into the plan's passages (Overview; XC-SENTRY; §4 Wave 1; §5; §6; §7.1; §12). Like v1.15.0, no round checks it.\n"
    "    - juniper-ci-tools-v0.10.0 (2026-11-29 01:55:33Z, the run_tests rollout's) ran juniper-ml's swept `publish-ci-tools.yml`, its install job "
    "included, and PyPI serves TestPyPI's files, the build's SHA256SUMS: gap 16's check is done. Nothing has run the republish job yet: it runs only "
    "on a dispatch, and no swept publisher has had one.\n"
    "    - From " + _RT + " (ml#2695, ml#2705): " + _ON_PYPI + ", with TestPyPI's files; R-OBS-SC-3 moves to 0.4.5, 0.4.4 being a profiling "
    "patch (the Overtoad's ruling of 2026-11-29); R21's second pass and R22 are done; and R15's floor PRs merged, while no cascor release should precede "
    "cascor's port. The passages that said otherwise are marked.\n"
    "    - The rulings (§6, mid-wave sitting): M11-C's pre-build scripts are pinned in fix pass 13; M11-E's image digest is recorded and its tag "
    "accepted; six worktrees' `tmp/` and one scratch directory are archived, and the worktrees are to go (R41, R16, R17).\n"
    "      - The five that hold uncommitted files outside `tmp/` go with `--force` once those files are archived and verified, by a fifth ruling "
    "(09:41:46Z); and this record's PR merges when green, once its independent review leaves no BLOCKER or MAJOR open (the Validation record).\n"
    "    - v1.15.19's writer's `--check` exits 1 since juniper-ml#2703: that spelling sweep respelled one word of its section 5 note three times "
    "(British to American), and nothing else in the note differs. On v1.15.20 it also refuses its Date, Version and Validation-record anchors, which "
    "this revision supersedes, and writes nothing; run v1.15.20's writer instead.\n"
    + _STATUS_ANCHOR
)

_H18_GATE_OLD = "the first Release since the one-artifact publish, juniper-observability-v0.4.3, whose PyPI job waits at its `pypi` gate.\n"
_H18_GATE_NEW = "the first Release since the one-artifact publish, juniper-observability-v0.4.3, whose PyPI job waits at its `pypi` gate (v1.15.20: approved 2026-11-27).\n"

_H18_SC3_OLD = "It marks the passages that still gave 0.4.3 to R-OBS-SC-3, which the Overtoad moved to 0.4.4 on 2026-11-24.\n"
_H18_SC3_NEW = "It marks the passages that still gave 0.4.3 to R-OBS-SC-3, which the Overtoad moved to 0.4.4 on 2026-11-24 (v1.15.20: and to 0.4.5 on 2026-11-29).\n"

_H19_OLD = "Only the \"What remains\" list of §5, the note on the template sweep, is marked.\n"
_H19_NEW = _H19_OLD + "      - v1.15.20 carries it into them.\n"

# --- Overview, section 3 and section 5: R-OBS-SC-3 and 0.4.3's gate ---------------------------------------------------
_XC_OLD = "so (a) and (b) outlast 0.4.3 too (`…REMAINING-TASKS.md`).\n"
_XC_NEW = _XC_OLD + "       - v1.15.20: " + _SC3 + ", and " + _ON_PYPI + " (" + _RT + ").\n"

_S3_OLD = "- v1.15.18: R-OBS-SC-3 is now juniper-observability 0.4.4 (the Overtoad's ruling of 2026-11-24); 0.4.3 is the sentry-sdk 3.x port, not that design (" + _TNOTE + ").\n"
_S3_NEW = _S3_OLD + "- v1.15.20: " + _SC3 + "; " + _ON_PYPI + " (" + _TNOTE + ").\n"

_ROW_OLD = "since 0.4.3 is the sentry-sdk 3.x port (cut 2026-11-26, at its `pypi` gate) |"
_ROW_NEW = (
    "since 0.4.3 is the sentry-sdk 3.x port (cut 2026-11-26, at its `pypi` gate); v1.15.20: **0.4.5**, by the Overtoad's ruling of 2026-11-29, "
    "0.4.4 being a profiling patch (0.4.3 on PyPI since 2026-11-27) |"
)

_OPEN_OLD = "0.4.3 is the sentry-sdk 3.x port, cut on 2026-11-26 and at its `pypi` gate (" + _TNOTE + ").\n"
_OPEN_NEW = _OPEN_OLD + "  - v1.15.20: " + _SC3 + "; " + _ON_PYPI + " (" + _TNOTE + ").\n"

_PROMPT_OLD = "and 2026-11-24 (the move to 0.4.4); no design is on `main` yet.\n"
_PROMPT_NEW = _PROMPT_OLD + (
    "  - v1.15.20: the design is now 0.4.5's (the Overtoad's ruling of 2026-11-29), 0.4.4 being a profiling patch. The ruling adds a note to the "
    "start prompt, which carries none yet (read 2026-11-29); no design is on `main` yet.\n"
)

_LEFT_DESIGN_OLD = "    - v1.15.18: the design is now 0.4.4's (the Overtoad's ruling of 2026-11-24; the prompt's addendum of that day), and 0.4.3 is the sentry-sdk 3.x port;\n"
_LEFT_DESIGN_NEW = _LEFT_DESIGN_OLD + "    - v1.15.20: and 0.4.5's since the Overtoad's ruling of 2026-11-29, 0.4.4 being a profiling patch;\n"

_LEFT_TRIO_OLD = "and R22's per-environment probe follows that pass, before any restart (`…REMAINING-TASKS.md` § \"Checked and changed, 2026-11-24\");\n"
_LEFT_TRIO_NEW = _LEFT_TRIO_OLD + (
    "    - v1.15.20: both done on 2026-11-29, R21's second pass at 02:00Z (both on 0.4.3, sentry-sdk still below 3) and R22 at 02:01Z, PASS in "
    "all three environments (" + _RT_29 + ");\n"
)

_NEWEST_OLD = "TestPyPI serves its files, and its PyPI job waits at the `pypi` gate (" + _TNOTE + ").\n"
_NEWEST_NEW = _NEWEST_OLD + (
    "      - v1.15.20: the gate was approved on 2026-11-27, and PyPI serves TestPyPI's files; for juniper-ci-tools-v0.10.0 (2026-11-29 01:55:33Z), "
    "now the newest Release, PyPI too serves TestPyPI's files (" + _TNOTE + ").\n"
)

# --- Section 5, the note on the template sweep: the first Release through a swept publisher ------------------------------
_FIRST_OLD = "and a session can re-read both indexes; no session holds that check (that document's §4, gap 16).\n"
_FIRST_NEW = _FIRST_OLD + (
    "  - v1.15.20: the gate was approved at 21:33:47Z on 2026-11-27, and PyPI serves TestPyPI's two files (" + _RT_29 + ").\n"
    "- **The first Release through a swept publisher** (v1.15.20) is juniper-ci-tools-v0.10.0, cut by the run_tests rollout on 2026-11-29 (Release "
    "published 01:55:33Z; the handoff of ml#2708, merged 2026-11-29 23:48:33Z). Its tag's commit, `7e485e9a`, is 11 commits past juniper-ml#2673's "
    "merge `e2e463ea`, which changed `publish-ci-tools.yml`, and the file is the same blob at the tag, so its run, 46213391196, ran the swept publisher.\n"
    "  - Each job did what the template says: `Build and Validate` (01:55:37Z to 01:55:59Z; its steps include `Assert release tag matches built "
    "version` and `Record SHA256SUMS`), `Publish to TestPyPI`, `Verify the TestPyPI install` (01:56:30Z to 01:56:42Z, the first Release to run it) "
    "and `Publish to PyPI` (02:01:45Z to 02:02:03Z), after the `pypi` gate: `pcalnon`'s approval and the five-minute wait timer, whose end released "
    "the job (deployment `waiting` 01:56:44Z, `queued` 02:01:44Z).\n"
    "  - Each upload job checked the files against SHA256SUMS before its upload and the index after it, and the PyPI job checked TestPyPI again first. "
    "`Republish the tested files (dispatch only)` was skipped, as on any release event: it runs only on a dispatch, and every run of the 18 publishers "
    "since 2026-11-24 belongs to this Release or to 0.4.3's, so nothing has exercised it yet.\n"
    "  - Re-read by this record's session with " + _CHECK + ", which lands with v1.15.20: the run's artifact `juniper-ci-tools-dist`, its "
    "SHA256SUMS, TestPyPI's files and PyPI's are the same two, the wheel `4608a2e5…` and the sdist `6f6a193a…`, none yanked. So gap 16's check is done.\n"
    "    - Its version as review round 1 left it (it also judges the upload and install jobs' checking steps, the job names and the workflow's blob) read `RESULT: PASS` "
    "at 00:38:52Z on 2026-11-30 (run `20261130T003852Z`). Two drafts' runs of 2026-11-29 read PASS too; the first also listed the artifact's zip "
    "digest, `sha256:36c4ca22…`, among the image pulls.\n"
    "      - The landed version, after review round 2's fixes (sha256 `1a4f0a67…`), read `RESULT: PASS` in review round 3's run `20261130T014042Z`, "
    "and its negative control `FAIL (4)` (`20261130T014103Z`), both under `tmp/s30dd287a/review3/scratch/liveroot/tmp/swept-release-check/`.\n"
    "    - Its negative control, the same check of juniper-observability-v0.4.3 (whose run predates its publisher's port), fails on four counts: a tag "
    "before the port, a workflow at the tag other than the port's, and no install job, so no install step in one (its `Verify install from TestPyPI` ran "
    "inside `Publish to TestPyPI`, a job that can mint). Its files too are the same on both indexes.\n"
    "    - The run_tests lane's own verifier, `util/ad-hoc/2026-11-28_verify_ci_tools_0_10_0_published_wheel.py` (ml#2693), had read the same equality "
    "on 2026-11-29 (\"14 of 14\", ml#2708's handoff).\n"
    "  - Evidence for two of the Overtoad's open items (§6, mid-wave sitting):\n"
    "    - provenance: the PyPI files carry `environment: pypi`, and the TestPyPI files `testpypi` (publisher `pcalnon/juniper-ml`, "
    "`publish-ci-tools.yml`); whether the trusted publishers require it still needs the Overtoad's PyPI login;\n"
    "    - M11-E: both upload jobs pulled `ghcr.io/pypa/gh-action-pypi-publish:7245906f…` at `sha256:411241df…`, as 0.4.3's two upload jobs had on "
    "2026-11-26 and 2026-11-27, and GHCR served that digest for the tag at 23:31:58Z on 2026-11-29 (this record's session's "
    "transcript) and 00:39:40Z on 2026-11-30 (`tmp/s30dd287a/evidence/ghcr_manifest_head.txt`).\n"
    "      - No review record cites a digest, but one review's saved log holds it: the canopy port's review kept 0.4.3's TestPyPI job log (written "
    "2026-11-26 04:33:43Z), whose pull, at line 223, reads `sha256:411241df…`. Archived on 2026-11-30 at " + _CANOPY_LOG + ".\n"
    "      - By the Overtoad's ruling of 2026-11-30 (§6), that digest is this plan's record of the image, and the tag is accepted.\n"
)

_TRIO_OLD = "R21's second pass, to 0.4.3, and R22's probe follow 0.4.3 on PyPI. `JuniperCascor1`'s editable installs still report 0.4.1 and 0.7.1 to pip.\n"
_TRIO_NEW = _TRIO_OLD + "      - v1.15.20: both done on 2026-11-29 (02:00Z and 02:01Z; R22 PASS in all three environments).\n"

_SDK_OLD = "and 0.4.3, the 3.x port (ml#2647), takes both majors (`>=2.35.0,<4`), at its `pypi` gate.\n"
_SDK_NEW = _SDK_OLD + (
    "      - v1.15.20: " + _ON_PYPI + ", and R15's floor PRs merged on 2026-11-29, juniper-data#554 (20:56:16Z) and juniper-canopy#848 "
    "(20:56:30Z): both `main` locks pin 0.4.3 beside sentry-sdk 3.0.1. cascor's port follows 0.4.4; until it lands, cascor's two locks pin "
    "sentry-sdk 3.0.0 beside observability 0.4.2 (read 2026-11-29), so no cascor release and no image built from cascor's `main` should precede it "
    "(`…REMAINING-TASKS.md` § \"Checked and changed, 2026-11-29\").\n"
)

_NUMBER_OLD = "so that release's number is the Overtoad's (`…REMAINING-TASKS.md` § \"Checked and changed, 2026-11-26\").\n"
_NUMBER_NEW = _NUMBER_OLD + (
    "    - v1.15.20: ruled 2026-11-29 (asked 2026-11-26 23:15:03Z, answered 2026-11-29 01:59:11Z), \"0.4.4 now; R-OBS-SC-3 to 0.4.5 (Recommended)\": "
    "a small patch adds `profile_session_sample_rate` and `profile_lifecycle` to `configure_sentry`, off by default and on both SDK majors, and "
    "cascor's R15 port follows it (" + _RT_29 + ").\n"
)

_GAP16_OLD = "is not (that file records the 0.4.3 equality under R14).\n"
_GAP16_NEW = _GAP16_OLD + (
    "    - v1.15.20: and gap 16 itself is done: juniper-ci-tools-v0.10.0 (2026-11-29) ran a swept publisher, its install job included, and PyPI "
    "serves TestPyPI's files, the build's SHA256SUMS (the first Release through a swept publisher, above). Nothing has run the republish job yet, "
    "which only a dispatch runs.\n"
)

# --- Section 5's "What remains": fix pass 13's scope, the Overtoad's items and the arc's worktrees ------------------
_FP13_OLD = "as each port's review moved its pins, not the checker. No session holds them.\n"
_FP13_NEW = _FP13_OLD + (
    "    - v1.15.20: fix pass 13 also pins each publisher's pre-build `run:` scripts beside the install pins (M11-C, the Overtoad's ruling of "
    "2026-11-30; §6). No session holds it.\n"
)

_WITH_OLD = "  - with the Overtoad: the items in §6's mid-wave sitting (\"Left with the Overtoad by the template sweep\" and the earlier trusted-publisher check);\n"
_WITH_NEW = _WITH_OLD + (
    "    - v1.15.20: M11-C, M11-E, R41, R16 and R17 were ruled on 2026-11-30 (§6); R18's retention, the 2026-11-26 archive's and the trusted-publisher "
    "check stay open;\n"
)

_ARC_WT_OLD = "  - the arc's two worktrees: `ethereal-munching-peacock` and `moonlit-percolating-sun` may go only once all of their `tmp/` is archived (R41), which is not done.\n"
_ARC_WT_NEW = _ARC_WT_OLD + (
    "    - v1.15.20: all of both worktrees' `tmp/`, the parts listed below as not archived included, moved on 2026-11-30 into " + _ARCHIVE + ", by the "
    "Overtoad's ruling (§6). Each path this plan cites under one of the six worktrees' `tmp/` is now under that worktree's name in the archive, "
    "at `juniper-ml/tmp/worktree-archive-2026-11-30/NAME/tmp` followed by the same path, and R17's directory at "
    "`…/juniper-ml-tmp/retry-after-guard-ssq1mano/`.\n"
)

# --- Passages review round 1 found still unmarked (R1-01, R1-05) --------------------------------------------------------
_OV_OLD = "but not query strings, Sentry Logs or exception values (0.4.3; v1.15.15; v1.15.18: 0.4.4).\n"
_OV_NEW = _OV_OLD + "       - v1.15.20: that release, R-OBS-SC-3, is now 0.4.5 (the Overtoad's ruling of 2026-11-29), 0.4.4 being a profiling patch (" + _TNOTE + ").\n"

_XCS_OLD = (
    "its second pass, to 0.4.3, and R22's probe follow 0.4.3 on PyPI. At 21:54:57Z on 2026-11-26 the primary is on `main` at `557490fb`, whose "
    "observability is 0.4.3's code (" + _TNOTE + ").\n"
)
_XCS_NEW = _XCS_OLD + (
    "  - v1.15.20: both done on 2026-11-29: R21's second pass took `JuniperData` and `JuniperCanopy1` to observability 0.4.3 at 02:00Z (sentry-sdk "
    "still below 3), and R22 passed in all three environments at 02:01Z (" + _TNOTE + ").\n"
)

_W1_OLD = "its second pass, to 0.4.3, and R22's probe wait for 0.4.3 on PyPI, and the primary's `main` carries 0.4.3's code (" + _TNOTE + ").\n"
_W1_NEW = _W1_OLD + "       - v1.15.20: " + _TRIO_DONE + " (" + _TNOTE + ").\n"

_TRIO5_OLD = "(a second pass follows 0.4.3 on PyPI), and the primary's `main` carries 0.4.3's code (" + _TNOTE + ").\n"
_TRIO5_NEW = _TRIO5_OLD + (
    "    - v1.15.20: the second pass took both to observability 0.4.3 on 2026-11-29 at 02:00Z, and R22 passed in all three environments at 02:01Z ("
    + _TNOTE + ").\n"
)

_CAL_OLD = "0.4.4 since the Overtoad's ruling of 2026-11-24 (v1.15.18) (ruling 4 of 2026-11-13)"
_CAL_NEW = "0.4.4 since the Overtoad's ruling of 2026-11-24 (v1.15.18) and 0.4.5 since that of 2026-11-29 (v1.15.20) (ruling 4 of 2026-11-13)"

_RISK_OLD = "(0.4.3 until the Overtoad's ruling of 2026-11-24, 0.4.4 since; v1.15.18)"
_RISK_NEW = "(0.4.3 until the Overtoad's ruling of 2026-11-24, 0.4.4 until that of 2026-11-29, 0.4.5 since; v1.15.18; v1.15.20)"

_FIRST_START_OLD = "is the first to start)."
_FIRST_START_NEW = "is the first to start; v1.15.20: published 2026-11-27)."

_NO_SWEPT_OLD = "with no install job: no Release has yet run a swept one.\n"
_NO_SWEPT_NEW = "with no install job: no Release has yet run a swept one (v1.15.20: juniper-ci-tools-v0.10.0 did on 2026-11-29, below).\n"

_GAP4_OLD = "  - Gap 4 is R17's (`tmp/retry-after-guard-ssq1mano` is still there);"
_GAP4_NEW = (
    "  - Gap 4 is R17's (`tmp/retry-after-guard-ssq1mano` is still there; v1.15.20: moved on 2026-11-30 into "
    "`juniper-ml/tmp/worktree-archive-2026-11-30/juniper-ml-tmp/`, §6);"
)

_R1617_OLD = "; and R17, `juniper-ml/tmp/retry-after-guard-ssq1mano`;\n"
_R1617_NEW = (
    "; and R17, `juniper-ml/tmp/retry-after-guard-ssq1mano` (v1.15.20: both ruled 2026-11-30, below; R17's directory is archived, and R16's "
    "removals wait on the Overtoad);\n"
)

# --- Section 6, the Overtoad packet ------------------------------------------------------------------------------------
_UPGRADE_OLD = "a second pass to 0.4.3, after its `pypi` gate, and R22's probe come before the restart (" + _TNOTE + ").\n"
_UPGRADE_NEW = _UPGRADE_OLD + (
    "  - v1.15.20: both done on 2026-11-29: `JuniperData` and `JuniperCanopy1` hold 0.4.3 (02:00Z), and R22 passed in all three environments "
    "(02:01Z) (" + _TNOTE + ").\n"
)

_RULED_OLD = "when R-OBS-SC-3 (0.4.3; v1.15.18: 0.4.4) is designed"
_RULED_NEW = "when R-OBS-SC-3 (0.4.3; v1.15.18: 0.4.4; v1.15.20: 0.4.5) is designed"

_FOLLOW_OLD = "The design session to launch is now 0.4.4's (the Overtoad's ruling of 2026-11-24). The rest is open (" + _TNOTE + ").\n"
_FOLLOW_NEW = _FOLLOW_OLD + (
    "  - v1.15.20: R21's second pass and R22's probe are done (2026-11-29), and the design session to launch is 0.4.5's (the Overtoad's ruling "
    "of 2026-11-29).\n"
)

_TP_OLD = "  - v1.15.18: \"Symlinks\" was answered \"Rebuild as one signed commit (Recommended)\", and juniper-cascor#772 merged on 2026-11-23.\n"
_TP_NEW = _TP_OLD + (
    "  - v1.15.20: the PyPI files of the first Release through a swept publisher, juniper-ci-tools-v0.10.0, carry `environment: pypi` (" + _TNOTE
    + "); the check of the trusted publishers themselves is still the Overtoad's.\n"
)

_M11E_OLD = "or to record the image digest the template's review saw (M11-E);\n"
_M11E_NEW = _M11E_OLD + (
    "    - v1.15.20: no record of that review cites a digest, though the canopy port's review kept 0.4.3's TestPyPI job log, whose pull reads "
    "`sha256:411241df…` (" + _TNOTE + "). The first Release through a swept publisher pulled the image at that digest in both upload jobs, as 0.4.3's "
    "had, and GHCR still served it on 2026-11-30.\n"
    "    - v1.15.20: **ruled 2026-11-30** (" + _DIALOG + "). M11-C: **\"Pin in fix pass 13 (Recommended)\"**: fix pass 13, which SWEEP items 28 "
    "and 29 already require, also pins each publisher's pre-build `run:` scripts beside the install pins and requires exact equality, with one pin "
    "round over all 18 publishers, then the reviewed checker pass. Not chosen: \"Accept in writing\".\n"
    "    - M11-E: **\"Record digest, accept tag (Recommended)\"**: this plan records `sha256:411241df…` as the image the first swept Releases ran, and "
    "accepts in writing that the runner pulls the publish action's image by its tag; no template change. Not chosen: \"Accept in writing only\".\n"
    "      - The question said that no record of the review held a digest. Review round 1 then found the canopy port review's log, whose digest is the "
    "one recorded, so the correction moves no part of the ruling.\n"
)

_R41_OLD = "the review's `tmp/v1_15_19/review2/` keeps four dangling symlinks of its own tests.\n"
_R41_NEW = _R41_OLD + (
    "    - v1.15.20: and this record's session's, " + _ME + ": its `tmp/` holds the checks' runs (`tmp/swept-release-check/`, "
    "`tmp/publish-port-verify-all-mains/20261129T232455Z/`, `tmp/fix-pass-12-equivalence/20261129T232408Z-5ck02cck/` and `…/20261130T003923Z-nsuset05/`) and its scratch "
    "(`tmp/s30dd287a/`), to archive before it is removed.\n"
    "    - v1.15.20: **ruled 2026-11-30** (" + _DIALOG + "): **\"R41: the sweep's 3 worktrees\"**, **\"R16: the 3 older worktrees\"** and "
    "**\"R17: the guard's scratch dir\"**: each `tmp/` moves into " + _ARCHIVE + " with a manifest, then the worktree is removed. The 2026-11-23 and "
    "2026-11-26 archives stay as they are (R18 open).\n"
    + _HOUSEKEEPING_DONE
)

# --- Validation record -------------------------------------------------------------------------------------------------
_VAL_OLD = "the markdown-structure delta (0 regressions).\n- **Gate severity, from round 9.**"
_VAL_NEW = (
    "the markdown-structure delta (0 regressions).\n"
    "  - v1.15.20 is a record of the first Release through a swept publisher and of " + _RT + "'s news of 2026-11-29. No round checks it (Overtoad "
    "ruling 2026-10-24). Its facts were read on 2026-11-29 and 2026-11-30: the Release, its run's jobs, steps, approvals, artifact and logs from `gh`; the files and "
    "their provenance from PyPI's and TestPyPI's JSON and integrity APIs; the image digest from GHCR's registry API.\n"
    "    - The R-OBS-SC-2 news is " + _RT + "'s (ml#2695, ml#2705). Its two merges and PyPI's 0.4.3 were re-read against `gh` and PyPI the same day, and agree.\n"
    "    - v1.15.19's verification, re-run on `main` at `98d41b97`: alerts 1145 and 1144 `fixed` (11:19:28Z); `main`'s analysis of the merge `d8224b66` "
    "reads 326 results, its parent's 328; the equivalence proof `RESULT: PASS` (13 of 13); the review archive's check 70 PASS; the done-check "
    "\"18 of 18 pass\" (run 20261129T232455Z).\n"
    "    - v1.15.19's writer's `--check` exits 1 there, reporting its section 5 note pending. A word diff of the plan's note against the writer's text "
    "finds three differences, each the same word respelled by juniper-ml#2703, and none else. `main` then moved to `8e27da33` (ml#2706, no files; "
    "ml#2708, ten new files), `fbf8f621` (ml#2709, merged 2026-11-30 00:49:25Z, four files) and `f63ccdf2` (ml#2712, merged 01:19:57Z, "
    "`CHANGELOG.md` only), which touch neither the plan nor `…REMAINING-TASKS.md`.\n"
    "    - The outputs are kept in this record's session's `tmp/s30dd287a/evidence/`: the proof's (`RESULT: PASS (statement diff as expected; 13 of 13 "
    "cases equal)`, from its re-run of 00:39:23Z on `8e27da33`, cases in `tmp/fix-pass-12-equivalence/20261130T003923Z-nsuset05/`), the word diff's, GHCR's manifest read and the `pypi` deployment's statuses.\n"
    "    - Round 1, one independent agent of this record's session, read the change and its sources before the PR: 1 BLOCKER, 1 MAJOR, 8 MINOR and 7 NIT.\n"
    "      - The BLOCKER: six stale passages unmarked (three gave R-OBS-SC-3 0.4.4, three had R21's second pass and R22 to come). The MAJOR: \"no record "
    "of the template's review holds a digest\" was false, the canopy port review's saved log holding `sha256:411241df…`.\n"
    "      - Each was re-checked at its source and applied. The check's step names were widened past the round's fix to the install step's three "
    "names on `main` (\"Verify TestPyPI install\", \"Verify install from TestPyPI\" and \"Verify install from TestPyPI (no-deps, version-only "
    "import)\"), and it allows juniper-data's notify-consumers jobs, the one extra job the port checker allows (review round 2).\n"
    + _ROUND2
    + "    - Merge approval: the Overtoad's **\"Yes, merge when green (Recommended)\"** (" + _DIALOG + "), to \"May I merge this session's juniper-ml "
    "PR with util/safe_merge.py once its required checks pass on the current head and its independent review leaves no BLOCKER or MAJOR open?\".\n"
    + _GATES
    + "- **Gate severity, from round 9.**"
)

# --- Changed by this plan ----------------------------------------------------------------------------------------------
_CREATED_OLD = "landed by its own PR).\n- **Modified** (v1.15.19's PR):"
_CREATED_NEW = (
    "landed by its own PR).\n"
    "  - with v1.15.20's PR: " + _WRITER + " (the writer) and " + _CHECK + " (the check); its review, " + _REVIEW + "; and this record's session's "
    "handoff " + _HANDOFF + ", which supersedes `HO/HANDOFF_2026-11-29_one-artifact-sweep-fix-pass-12-codeql-alerts-fixed-overtoad-items-next.md` (ml#2700).\n"
    "- **Modified** (v1.15.19's PR):"
)

_OUTSIDE_OLD = "(the done-check of 2026-11-27 00:18Z, after #2685 merged).\n"
_OUTSIDE_NEW = _OUTSIDE_OLD + (
    "  - by v1.15.20's session (2026-11-29 and 2026-11-30), in its worktree `juniper-ml/.claude/worktrees/quiet-inventing-penguin/` (gitignored "
    "`tmp/`, kept under the 2026-10-26 retention rule; to archive before that worktree is removed):\n"
    "    - `tmp/swept-release-check/` (the check's runs, each with the artifact it read), `tmp/publish-port-verify-all-mains/20261129T232455Z/` (the "
    "done-check), `tmp/fix-pass-12-equivalence/20261129T232408Z-5ck02cck/` (the proof's re-run on `98d41b97`) and `…/20261130T003923Z-nsuset05/` (its re-run on `8e27da33`, whose output `evidence/` keeps);\n"
    "    - `tmp/s30dd287a/`: `evidence/` (the outputs the Validation record cites), `review1/` and `review2/` (the reviews' briefs, findings and fixes, "
    "copied into the review archive), `housekeeping/` (the archive's script and log), the job logs, this session's scripts and scratch.\n"
    "  - by v1.15.20's session, on the Overtoad's ruling of 2026-11-30: " + _ARCHIVE + " (new; its `README.md`, `MANIFEST.sha256`, `LINKS.txt`, `SOURCES.tsv` and "
    "`archive_run.log`, with copies of `archive_tmp.py`, `holders.py` and `remove_worktrees.bash`): the `tmp/` of six worktrees and `juniper-ml/tmp/retry-after-guard-ssq1mano/`, moved there (§6, mid-wave sitting).\n"
    "    - and, after the Overtoad's dry run, copies of the five dirty worktrees' 7,911 uncommitted files outside `tmp/` (`<name>/uncommitted/`, with "
    "`uncommitted.tsv` and `uncommitted.MANIFEST.sha256` for all six), with `archive_uncommitted.py` and its log, `explain_unexplained.out`, "
    "`verify_archived.py`, and `remove_worktrees.bash` version 2 beside version 1, now `remove_worktrees.v1.bash`.\n"
)

_MEMORY_OLD = "the prescreen's two blind spots and the PR analyses that read 0); it did not change `MEMORY.md`.\n"
_MEMORY_NEW = _MEMORY_OLD + (
    "  - by v1.15.20's session, `30dd287a` (2026-11-30): `reference_host_grep_is_ugrep_honouring_ignore_files.md` (a bullet: `xargs command grep` "
    "runs nothing, which reads as no match) and `reference_worktree_isolated_session_command_refusals.md` (a paragraph: `git -C` into another "
    "worktree of the same repository is refused, even `status`); it did not change `MEMORY.md`.\n"
)

PLAN_EDITS = [
    (_DATE_OLD, _DATE_NEW),
    (_VERSION_OLD, _VERSION_NEW),
    (_STATUS_ANCHOR, _STATUS_NEW),
    (_H18_GATE_OLD, _H18_GATE_NEW),
    (_H18_SC3_OLD, _H18_SC3_NEW),
    (_H19_OLD, _H19_NEW),
    (_XC_OLD, _XC_NEW),
    (_S3_OLD, _S3_NEW),
    (_ROW_OLD, _ROW_NEW),
    (_OPEN_OLD, _OPEN_NEW),
    (_PROMPT_OLD, _PROMPT_NEW),
    (_LEFT_DESIGN_OLD, _LEFT_DESIGN_NEW),
    (_LEFT_TRIO_OLD, _LEFT_TRIO_NEW),
    (_NEWEST_OLD, _NEWEST_NEW),
    (_FIRST_OLD, _FIRST_NEW),
    (_TRIO_OLD, _TRIO_NEW),
    (_SDK_OLD, _SDK_NEW),
    (_NUMBER_OLD, _NUMBER_NEW),
    (_GAP16_OLD, _GAP16_NEW),
    (_FP13_OLD, _FP13_NEW),
    (_WITH_OLD, _WITH_NEW),
    (_ARC_WT_OLD, _ARC_WT_NEW),
    (_OV_OLD, _OV_NEW),
    (_XCS_OLD, _XCS_NEW),
    (_W1_OLD, _W1_NEW),
    (_TRIO5_OLD, _TRIO5_NEW),
    (_CAL_OLD, _CAL_NEW),
    (_RISK_OLD, _RISK_NEW),
    (_FIRST_START_OLD, _FIRST_START_NEW),
    (_NO_SWEPT_OLD, _NO_SWEPT_NEW),
    (_GAP4_OLD, _GAP4_NEW),
    (_R1617_OLD, _R1617_NEW),
    (_UPGRADE_OLD, _UPGRADE_NEW),
    (_RULED_OLD, _RULED_NEW),
    (_FOLLOW_OLD, _FOLLOW_NEW),
    (_TP_OLD, _TP_NEW),
    (_M11E_OLD, _M11E_NEW),
    (_R41_OLD, _R41_NEW),
    (_VAL_OLD, _VAL_NEW),
    (_CREATED_OLD, _CREATED_NEW),
    (_OUTSIDE_OLD, _OUTSIDE_NEW),
    (_MEMORY_OLD, _MEMORY_NEW),
]


def long_lines(text: str) -> list[tuple[int, int]]:
    return [(n, len(line)) for n, line in enumerate(text.split("\n"), 1) if len(line) > MAX_LINE]


def apply(text: str, edits: list[tuple[str, str]], check: bool) -> tuple[str, int, int]:
    """Apply each (old, new) edit; return the new text, the pending count and the refused count."""
    pending = refused = 0
    for old, new in edits:
        site = old.strip()[:72]
        if new in text and text.count(old) <= text.count(new):
            # ``new`` may contain ``old`` (an insertion after an anchor); applied means each old sits inside a new.
            print(f"  = plan: {site}... already applied")
            continue
        if text.count(old) != 1:
            print(f"  ! plan: {site}... REFUSED: found {text.count(old)} times, expected 1")
            refused += 1
            continue
        text = text.replace(old, new)
        pending += 1
        print(f"  ~ plan: {site}... {'pending' if check else 'applied now'}")
    return text, pending, refused


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tree", type=Path, default=_REPO, help="the juniper-ml checkout to edit (default: this script's own)")
    ap.add_argument("--check", action="store_true", help="write nothing; exit 1 while an edit is pending")
    args = ap.parse_args()

    plan_path = args.tree / PLAN
    plan0 = plan_path.read_text(encoding="utf-8")
    plan1, pending, refused = apply(plan0, PLAN_EDITS, args.check)

    before, after = long_lines(plan0), long_lines(plan1)
    grown = len(after) > len(before)
    if grown:
        new_long = [n for n, _ in after if n not in {m for m, _ in before}]
        print(f"  ! plan lines over {MAX_LINE} characters: {len(before)} before, {len(after)} after; lines now long: {new_long}")
    if refused or grown:
        print(f"REFUSED: {refused} anchor(s); {len(after) - len(before)} new long plan line(s); nothing written", file=sys.stderr)
        return 1
    print(f"  plan lines over {MAX_LINE} characters: {len(before)} before, {len(after)} after")
    if args.check:
        return 1 if pending else 0
    if pending:
        plan_path.write_text(plan1, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
