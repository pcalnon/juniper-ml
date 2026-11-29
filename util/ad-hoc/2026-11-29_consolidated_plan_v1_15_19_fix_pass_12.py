#!/usr/bin/env python3
"""Consolidated development plan v1.15.18 -> v1.15.19: fix pass 12, the two CodeQL alerts v1.15.18's landing opened.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-11-29
Status: ad-hoc — one-off (a record revision of notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: juniper-ml#2685 (v1.15.18's landing, which opened CodeQL alerts 1145 and 1144); ml#2687 (the handoff this
         version's supersedes); util/ad-hoc/2026-11-29_checker_fix_pass_12_equivalence.py (the proof);
         util/ad-hoc/2026-11-26_consolidated_plan_v1_15_18_template_sweep.py (the pattern)

Why
---
v1.15.18's landing put the template sweep's scripts on ``main`` byte for byte, and ``main``'s CodeQL analysis of the
merge then opened two alerts that the PR's own analyses had raised and then stopped reporting: #1145 in the port checker (a false positive) and #1144 in the
round-2 probes (a binding never read). On the Overtoad's choice of 2026-11-29 ("let's go with option 1") one statement
fixes each, a differential check proves nothing either file does changed, and the one pin of the checker's sha256
moves. This revision records it: the Date and Version lines and a header bullet; a note in section 5's template sweep
note, and ``v1.15.19:`` lines under the passage that names the landed checker and under gap 16 in "What remains" (0.4.3
is on PyPI); a pointer, in the header, to the R-OBS-SC-2 news this revision does not carry; this session's worktree among section
6's worktree removals; a Validation record entry; and the files in "Changed by this plan".

v1.15.18's writer is superseded: its Date and Version edits no longer match, so its ``--check`` now refuses those two and
exits 1. It also reports three of its insertions pending (the header's status bullets, section 5's template-sweep note and
the end of the "Created outside the repository" list, which it anchors on the "Modified outside the repository"
heading), because this revision inserts inside each; it writes nothing while an edit is refused. Run this one's instead.

Usage
-----
    python3 util/ad-hoc/2026-11-29_consolidated_plan_v1_15_19_fix_pass_12.py [--tree DIR] [--check]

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
_CHECKER = "`util/ad-hoc/2026-11-23_publish_port_template_identity.py`"
_PROBES = "`util/ad-hoc/2026-11-23_publish_sweep_r2_review_probes.py`"
_PROOF = "`util/ad-hoc/2026-11-29_checker_fix_pass_12_equivalence.py`"
_PR_HEAD = "`util/ad-hoc/2026-11-26_publish_port_check_pr_head.bash`"
_ALL_MAINS = "`util/ad-hoc/2026-11-26_publish_port_verify_all_mains.bash`"
_REVIEW = "`reports/2026-11-29_fix-pass-12-review/`"
_HANDOFF = "`HO/HANDOFF_2026-11-29_one-artifact-sweep-fix-pass-12-codeql-alerts-fixed-overtoad-items-next.md`"
_ME = "`purring-hugging-hippo`"


# --- Header ------------------------------------------------------------------------------------------------------------
_DATE_OLD = "and the entries ml#2619 lists as done, probed 2026-11-26)"
_DATE_NEW = "and the entries ml#2619 lists as done, probed 2026-11-26; the CodeQL alerts v1.15.18's landing opened, and fix pass 12, probed 2026-11-29)"

_VERSION_OLD = "- **Version**: 1.15.18\n"
_VERSION_NEW = "- **Version**: 1.15.19\n"

_STATUS_ANCHOR = "  - Planning only: this plan changes no code,"
_STATUS_NEW = (
    "  - v1.15.19 (2026-11-29) records fix pass 12 (" + _TNOTE + "). Like v1.15.0, no round checks it.\n"
    "    - v1.15.18's landing, juniper-ml#2685, opened two CodeQL alerts on `main` in files it landed byte for byte, and no check had flagged them when it merged (the PR's own analyses raised both, then read 0): "
    "#1145 (`py/uninitialized-local-variable`, an error) in the port checker and #1144 (`py/unused-local-variable`, a note) in the round-2 probes.\n"
    "    - On the Overtoad's choice of 2026-11-29, one statement fixes each, and nothing either file returns, raises, writes or prints changed. The proof "
    "lands with the fix, " + _PR_HEAD + " pins the new checker, and the done-check still reads \"18 of 18 pass\".\n"
    "    - It does not carry the news `…REMAINING-TASKS.md` records on 2026-11-29 (ml#2695) into the plan's other passages: juniper-observability 0.4.3 "
    "has been on PyPI since 2026-11-27, and R-OBS-SC-3 moves to 0.4.5 by the Overtoad's ruling of 2026-11-29. Only the \"What remains\" list of " + _TNOTE + ", "
    "is marked.\n"
    + _STATUS_ANCHOR
)

# --- Section 5: the template sweep's note --------------------------------------------------------------------------------
_HOWTO_OLD = "How to run it: `SW/dispositions.md` § \"Fix pass 11\", \"How to run the checker on a port\".\n"
_HOWTO_NEW = _HOWTO_OLD + (
    "  - v1.15.19: the landed checker is now fix pass 12's `859a20c7…` (1929 lines), which reports what `a452db3d…` reported (\"Fix pass 12\", below).\n"
)

_REMAINS_ANCHOR = "- **What remains**:\n  - SWEEP items 28 and 29: each a change to the template"
_FIX12_NEW = (
    "- **Fix pass 12, 2026-11-29** (v1.15.19; this record's session, `d769e173`): v1.15.18's landing, juniper-ml#2685, opened two CodeQL alerts on `main` "
    "in files it landed byte for byte. The PR's own analyses raised both before the merge (#1144 at 00:03:10Z, #1145 at 00:03:26Z) and then read 0, so no check reported them when it merged.\n"
    "  - #1145 (`py/uninitialized-local-variable`, an error), in the checker's `read_regular()` at line 793: `raw` was bound only inside "
    "`if kind == \"a regular file\":`. A false positive: the one path that skips that block is refused by the kind test after it, before `raw` is read, "
    "and CodeQL does not tie the two tests together.\n"
    "  - #1144 (`py/unused-local-variable`, a note), in the round-2 probes' `suite()` (" + _PROBES + ", line 491): the value `text = saved.setdefault(...)` "
    "bound was never read. A later `for rel, text in saved.items()` reads the name, through its own binding.\n"
    "  - Why they went unreported. The CodeQL prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) predicted 0: it has no rule for a name "
    "read before it is bound, and its unused-local rule judges names where CodeQL judges each binding.\n"
    "    - And the PR's own analyses went quiet: of the 14 analyses of its merge ref, one per pushed head (13 batches and one BEHIND refresh), seven of the "
    "first eight reported 1 or 2 results and the last six 0, so no review thread was posted. `main`'s analysis of `26915cbb` then went from 326 results to 328. "
    "Why the last six read 0 is not established.\n"
    "  - The Overtoad's choice (2026-11-29 01:57:01Z, this record's session): \"let's go with option 1\", that is, fix both in one PR, proved to change no "
    "behaviour, with the pins moved and this note. The other options were to leave both open and record them, or to dismiss them on GitHub, which the "
    "session advised against (restructure, never suppress).\n"
    "    - Option 1 also said it needed the Overtoad's ruling on whether a one-line, behaviour-neutral change counts as the \"new pass\" that needs a review round, and that reply did not give it. Asked again with the merge approval, the Overtoad ruled (2026-11-29 10:40:30Z, this record's session): "
    "**\"No round needed (Recommended)\"**, fix pass 12 being treated as fix pass 11 was, the proof and the two reviews enough; and **\"Yes, merge when green "
    "(Recommended)\"**.\n"
    "  - The fixes: the checker binds `raw = b\"\"` before its first test (`a452db3d…` → `859a20c7…`, 1929 lines), and the probes keep the call and drop the "
    "binding (`bc697f2b…` → `9f7e4add…`). Each file's header gains a `Changed:` line naming the bytes `26915cbb` landed; besides the two statements, "
    "only docstrings, a comment and line numbers moved.\n"
    "    - `SW/dispositions.md`'s FINAL note (§ \"Fix pass 11\") says \"Any later change to it is a new pass\", so the checker's change is fix pass 12. Like fix pass 11 it answers no "
    "BLOCKER or MAJOR, and by the Overtoad's ruling (above) no round follows it, as none followed fix pass 11; one independent agent read it, and a second its corrections (the Validation "
    "record's v1.15.19 entry).\n"
    "    - " + _PR_HEAD + " now accepts only `859a20c7…`, and with it passed juniper-cascor-client#207's head (`1 of 1 pass`); " + _ALL_MAINS
    + " names it in its header.\n"
    "  - The proof, " + _PROOF + " (it lands with v1.15.19): against `26915cbb`, each file's statement diff is exactly the expected one, and "
    "`read_regular()` of both versions answers 13 of 13 cases alike.\n"
    "    - The cases: regular files under, at and over the bound; an empty file; a symlink to a regular file and a dangling one; a directory; a FIFO; a "
    "socket; a character device; a missing path; a file with no permissions; and an `fstat` that reports a FIFO where `lstat` found a regular file.\n"
    "    - It is not vacuous: of nine copies run through it, the unchanged control passed and eight mutants failed. The session's five: the bound tested "
    "with `>=`; `raw` reset after the read; the probes' call made an assignment; a message changed elsewhere; `raw` bound to another value, a change of "
    "no behaviour that the statement diff refuses all the same.\n"
    "    - The review's three, each of which the check's first version passed: another statement of `suite()`'s loop made the bare call (which leaves "
    "`suite()` reading an unbound name), the checker's first docstring line changed (it is `--help`'s description), and a coding cookie added to the "
    "probes. So the version that lands names the exact statement pair, flags a changed first docstring line and parses bytes.\n"
    "    - After each run it removes the run's FIFO, socket and dangling symlink and makes its unreadable file 0600 again, so a run directory holds "
    "regular files, one empty directory and one symlink to a regular file. The earlier runs were cleaned the same way: 72 special files in the first 24 "
    "(a FIFO, a socket and a mode-000 file each), and 68 dangling symlinks in 71.\n"
    "    - The done-check, run with each checker at 02:07Z on 2026-11-29 (juniper-ml `main` `8c65939b`), printed \"18 of 18 pass\" both times, each line "
    "equal but the clock's and the checker's.\n"
    "  - The next change to the checker, SWEEP items 28 and 29's among them, is fix pass 13. It also takes round 1's n1 (" + _REVIEW + "): "
    "`read_regular()`'s new docstring says the one path that skips the read is refused, where two paths skip it.\n"
    + _REMAINS_ANCHOR
)

_GAP16_OLD = "whose install job and republish gate no Release has run. No session holds either;\n"
_GAP16_NEW = _GAP16_OLD + (
    "    - v1.15.19: juniper-observability 0.4.3 has been on PyPI since 2026-11-27T21:34:02Z, and PyPI serves TestPyPI's files (wheel `4817790d…`, sdist `14c6c7db…`; ml#2695's `…REMAINING-TASKS.md`), so the 0.4.3 re-read filed under gap 16 is done; gap 16 itself, which `…REMAINING-TASKS.md` §4 states as the check of the first Release through a swept publisher, is not (that file records the 0.4.3 equality under R14).\n"
)

# --- Section 6: the template sweep's items -----------------------------------------------------------------------------
_R41_OLD = "once all of their `tmp/` is archived, which is not done (R41).\n"
_R41_NEW = _R41_OLD + (
    "    - v1.15.19: and this record's session's own, " + _ME + ": its `tmp/` holds v1.15.18's and v1.15.19's landing evidence (`tmp/v1_15_18/`, "
    "`tmp/v1_15_19/`, `tmp/fix-pass-12-equivalence/`, `tmp/plan-pr/` and the landed tools' `tmp/publish-port-*/` runs), to archive before it is removed, with a copy that keeps links as links "
    "(`cp -a`): the review's `tmp/v1_15_19/review2/` keeps four dangling symlinks of its own tests.\n"
)

# --- Validation record -------------------------------------------------------------------------------------------------
_VAL_OLD = "counts 0 problems in the plan before and after.\n- **Gate severity, from round 9.**"
_VAL_NEW = (
    "counts 0 problems in the plan before and after.\n"
    "  - v1.15.19 is a record of fix pass 12 (2026-11-29). No round checks it (Overtoad ruling 2026-10-24). Its facts were read on 2026-11-29: the alerts, "
    "their instances and the analyses from `gh`'s code-scanning API, and the Overtoad's choice and ruling from this session's transcript, each dated by "
    "its first timestamped entry (01:57:01Z and 10:40:30Z).\n"
    "    - Round 1, one independent Opus agent of this record's session, read the change, its proof and this text before the PR: 1 BLOCKER, 2 MAJOR, "
    "8 MINOR and 9 NIT.\n"
    "      - The BLOCKER: this session's handoff still listed juniper-observability 0.4.3's `pypi` gate as open, though PyPI had served 0.4.3 since "
    "2026-11-27. The MAJORs: the proof's expected diff for the probes named a place, not the statement, so a mutant that broke `suite()` passed it; and "
    "the record presented the session's reading of the stopping rule as settled, which the Overtoad had not ruled on.\n"
    "      - Each was re-checked at its source and applied, but n1 (deferred to fix pass 13: " + _TNOTE + "), n5 (its brief stays as the reviewer read it) and n6 "
    "(an auto-memory line, due after the merge).\n"
    "    - Round 2, a second agent, read the corrections: 0 BLOCKER, 1 MAJOR, 8 MINOR and 6 NIT. The MAJOR: the corrected text said a run directory copies "
    "with any tool, while each kept a dangling symlink; the proof now removes it too. Each was re-checked and applied, R2-M1 by its alternative.\n"
    "    - Both rounds are archived, briefs, findings and fixes, in " + _REVIEW + ".\n"
    "    - Gates on the final files, each passing:\n"
    "      - the CodeQL prescreen (0 predicted alerts in the four `.py` files) and the helpers check (`util/ad-hoc/2026-11-26_flood4_s16_helpers_check.py`, "
    "the scripts given as arguments: 0 problems); flake8 (0 for B914, F and E9 in all four, and 0 for E2 and B in the two new ones; the two changed "
    "ones keep the eight E203s their landed copies had); `bash -n` and shellcheck;\n"
    "      - the tmp- and home-path literal gates, on the named files and, with the new files staged, on the whole scope; `pre-commit run --files` (exit 0, "
    "no file changed), which reaches neither `reports/` nor `prompts/`, both excluded by its configuration, so the handoff was checked by hand (no "
    "trailing space, a final newline); and the doc-link check as CI runs it;\n"
    "      - on a probe commit, the symbol-loss and docs-deletion screens (no unwaived finding) and the markdown-structure delta (0 regressions).\n"
    "- **Gate severity, from round 9.**"
)

# --- Changed by this plan ----------------------------------------------------------------------------------------------
_CREATED_OLD = "(ml#2658) and `…18-of-18-plan-v1-15-18-next.md` (ml#2676).\n"
_CREATED_NEW = _CREATED_OLD + (
    "  - with v1.15.19's PR: `util/ad-hoc/2026-11-29_consolidated_plan_v1_15_19_fix_pass_12.py` (the writer) and " + _PROOF + " (the proof); its review, "
    + _REVIEW + " (both rounds' briefs, findings and fixes);\n"
    "    - and this record's session's handoff " + _HANDOFF + ", which supersedes "
    "`HO/HANDOFF_2026-11-27_one-artifact-sweep-plan-v1-15-18-landed-overtoad-decisions-and-worktree-archive-next.md` (ml#2687, the same session's handoff of 2026-11-27, landed by its own PR).\n"
    "- **Modified** (v1.15.19's PR): " + _CHECKER + " (fix pass 12: `a452db3d…` → `859a20c7…`), " + _PROBES + " (`bc697f2b…` → `9f7e4add…`), "
    + _PR_HEAD + " (its pin and header) and " + _ALL_MAINS + " (its header).\n"
)

_OUTSIDE_OLD = "`tmp/publish-port-apply-install-pin/20261126T221123Z/`.\n"
_OUTSIDE_NEW = _OUTSIDE_OLD + (
    "  - by v1.15.19's session (2026-11-29), in its worktree `juniper-ml/.claude/worktrees/purring-hugging-hippo/` (gitignored `tmp/`, kept under the "
    "2026-10-26 retention rule; to archive before that worktree is removed):\n"
    "    - `tmp/v1_15_19/`: the reviewed files' copies (`orig/`, `as_reviewed/`), the mutation driver and its runs, both done-check outputs, the review's "
    "own scripts, outputs and mutants (`review/`), and the 91 untracked copies moved aside to fast-forward to `main` (`pre-ff-untracked/`), each first "
    "proved byte-identical to `origin/main`'s blob;\n"
    "    - the landed tools' runs: `tmp/fix-pass-12-equivalence/`, `tmp/publish-port-verify-all-mains/20261129T020712Z/` and `…20261129T020731Z/`, and "
    "`tmp/publish-port-check-pr-head/juniper-cascor-client-207/20261129T020759Z/`;\n"
    "    - and, unrecorded until now, `tmp/plan-pr/` (v1.15.18's landing gate's tracked-file list) and `tmp/publish-port-verify-all-mains/20261127T001810Z/` "
    "(the done-check of 2026-11-27 00:18Z, after #2685 merged).\n"
)

_MEMORY_OLD = "2026-11-15-parent-agents-md-backup/` (new).\n"
_MEMORY_NEW = _MEMORY_OLD + (
    "  - by v1.15.18's and v1.15.19's session, `d769e173`, recorded with v1.15.19: `reference_commit_pr_mechanics_hub.md` (four bullets appended, "
    "2026-11-27 00:01:58Z) and `reference_codeql_unused_global_cascor.md` (a paragraph appended at 00:40:33Z: the prescreen's two blind spots and the PR "
    "analyses that read 0); it did not change `MEMORY.md`.\n"
)

PLAN_EDITS = [
    (_DATE_OLD, _DATE_NEW),
    (_VERSION_OLD, _VERSION_NEW),
    (_STATUS_ANCHOR, _STATUS_NEW),
    (_HOWTO_OLD, _HOWTO_NEW),
    (_REMAINS_ANCHOR, _FIX12_NEW),
    (_GAP16_OLD, _GAP16_NEW),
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
