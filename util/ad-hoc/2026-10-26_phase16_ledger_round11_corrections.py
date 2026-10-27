#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-26
# Status      : ad-hoc — one review round's correction pass; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Round 11's corrections to the canopy E2E ledger's Phase 16 (the port), replayable from the frozen commit ``6a098df8``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it (round 11's
reports: ``reports/e2e-canopy-2026-09-02/consensus/2026-10-26_validator_reports_phase16_port_round11.md``). Every
figure, quote and source line was re-derived by the orchestrator before use:
- ``util/kill_all_pythons.bash:4`` (``sudo kill -9`` on every ``python`` ``ps aux`` lists); the stack's port kills
  (``:599-602``) and ``*.pid`` deletion (``:608``);
- ``util/ad-hoc/2026-08-10_ea_finish_cells.bash:16`` (its usage line's ``/tmp/ea_finish.log``); the 2026-10-10
  wrappers' ``POST /api/train/stop`` (``util/ad-hoc/2026-10-10_pacer_demo_training_census_pair.bash:59``, ``:65``;
  ``…_pacer_demo_full_mode_cadence_pair.bash:82``);
- the parent's A9 (``:357``), h1025's ``agile-napping-popcorn`` (``:164-166``) and h1021's turing trees (``:119-120``);
- juniper-doc-tools' CLI root (``cli.py:91``, ``:95``), which the hook reaches instead of ``check_doc_links.py:437-438``;
- #2360's moves, by its head's text: the stack's ``:86-88`` at ``:93-95`` and ``:362`` at ``:378``, the reaper's
  protection loop at ``:140-144`` (iterating ``PROTECTED_ROOTS``) and its legacy roots at ``:112-115``;
- the G-TMP split at ``6a098df8`` by token type, with #2360's matcher: 217 lines in nine of this branch's 20 round
  passes, 206 inside string tokens other than a module docstring, 10 in docstrings, 1 in a comment.

Not part of this pass: the pre-commit helper's link-check citation; round 11's 21 archived probes, two of them
rewritten for gate G5 (one by the tool, one by hand); round 10's three orchestrator scripts, archived in this round,
one edited by the CodeQL fixer and one by hand; this pass; and round 11's report archive and briefs. Run from the
juniper-ml worktree root on a tree whose files equal ``6a098df8``'s:

    python3 util/ad-hoc/2026-10-26_phase16_ledger_round11_corrections.py [--check]

``--check`` reports whether every substitution matches once, in order, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
H_1025 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"
H_PARENT = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md"
H_1021 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md"
H_R10 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-26_canopy-phase16-round10-next.md"
PR_DRAFT = "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md"
ARCHIVE_RUNS = "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md"

SUBS = [
    # ==== Ledger, "Who, and from what": every cited line #2360 moves. Lane 16P-R11A MINOR 1; Lane 16P-R11B MINOR 4.
    (
        LEDGER,
        """moves or rewrites each one cited in `util/reap_pytest_orphans.bash` (`:88` → `:110`, `:161` → `:196`;
    `:89` rewritten, adding the checkout's `tmp/juniper-e2e` and the legacy `/tmp/juniper-e2e` to its roots),
    `util/isolated_stack.bash` (`:557-576` → `:573-592`, `:599-602` → `:615-618`, `:608` → `:624`; `:115` rewritten)
    and `util/ad-hoc/2026-09-04_canopy_verify_instance.bash` (`:53` rewritten; every later line +12) (round 10, Lane
    16P-R10B).""",
        """moves or rewrites each one cited in `util/reap_pytest_orphans.bash` (`:88` → `:110`, `:103` → `:130`,
    `:113-117` → `:140-144` with `:113` rewritten, `:161` → `:196`; `:89` rewritten, adding the checkout's
    `tmp/juniper-e2e`, the legacy `/tmp/juniper-e2e` and, when `TMPDIR` is set, `$TMPDIR/juniper-e2e` to its roots),
    `util/isolated_stack.bash` (`:86-88` → `:93-95`, `:116` → `:130`, and every cited line from `:361` on +16, among
    them `:379` → `:395`, `:521` → `:537`, `:556-560` → `:572-576`, `:572-576` → `:588-592`, `:599-602` → `:615-618`
    and `:608` → `:624`; `:115` and part of `:355-360` rewritten) and
    `util/ad-hoc/2026-09-04_canopy_verify_instance.bash` (`:53` rewritten; every later line +12) (rounds 10 and 11,
    Lanes 16P-R10B, 16P-R11A and 16P-R11B).""",
    ),
    # ==== Ledger, item 29: the TMPDIR fallback's order. Lane 16P-R11B NIT 1.
    (
        LEDGER,
        """(Python skips a `TMPDIR` it cannot write and
    uses `/tmp`,""",
        """(Python skips a `TMPDIR` it cannot write and
    tries `TEMP` and `TMP`, then `/tmp`,""",
    ),
    # ==== Ledger, item 29: where the restart runs from, and the old stdout log. Lane 16P-R11A NIT 5; Lane 16P-R11B
    # NIT 5.
    (
        LEDGER,
        """    item 35 uses it, from its worktree: first its `down` with
    `CANOPY_VERIFY_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10`, which kills by the guard's pid""",
        """    item 35 uses it, serving its worktree, with the commands below run from a juniper-ml checkout's root: first copy
    its 2026-10-10 stdout log, `/tmp/juniper-e2e/canopy-<port>.log`, to the experiment root or a repository's `tmp/`
    (`/tmp` ages it out; the owner's rulings let log copies live in `tmp/`), then its `down` with
    `CANOPY_VERIFY_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10`, which kills by the guard's pid""",
    ),
    # ==== Ledger, item 29: how a demo leg's training is stopped. Lane 16P-R11B MINOR 5.
    (
        LEDGER,
        """A demo leg starts its simulated training at launch (`:92-96`): stop it
    unless the drive needs it (the README's `:111-113`).""",
        """A demo leg starts its simulated training at launch (`:92-96`): unless the
    drive needs it, stop it with `curl -s --max-time 10 -X POST http://127.0.0.1:<port>/api/train/stop`, as the
    2026-10-10 wrappers did (`util/ad-hoc/2026-10-10_pacer_demo_training_census_pair.bash:59`, `:65`; the README's
    `:111-113`) (round 11, Lane 16P-R11B).""",
    ),
    # ==== Ledger, item 29: the caller's own /tmp log. Lane 16P-R11B NIT 6.
    (
        LEDGER,
        """    (`:50-52`) and takes its cells as arguments (`:35-36`) (round 10, Lanes 16P-R10A and 16P-R10B).""",
        """    (`:50-52`) and takes its cells as arguments (`:35-36`); its usage line sends the output to `/tmp/ea_finish.log`
    (`:16`), so send it under a repository's `tmp/` instead (rounds 10 and 11, Lanes 16P-R10A, 16P-R10B and 16P-R11B).""",
    ),
    # ==== Ledger, item 29: the kill rule's exception, narrowed and moved after the list. Lane 16P-R11B MAJOR 1; Lane
    # 16P-R11A NIT 2.
    (
        LEDGER,
        """leg is up, run nothing that kills by pattern or by port, which no guard stops, except the owner's own stop or
    restart of the trio under O13: `util/kill_all_pythons.bash`, `util/juniper_worker_kill.bash`,""",
        """leg is up, run nothing that kills by pattern or by port, which no guard stops: `util/kill_all_pythons.bash`,
    `util/juniper_worker_kill.bash`,""",
    ),
    (
        LEDGER,
        """`:36`, `:50-70`); and point no
    stack tool's run directory at a guard directory, where `util/ad-hoc/2026-09-08_cascor_leg_swap.bash` and
    `util/ad-hoc/e2e_f039_relaunch_canopy.bash` kill the pid they find (rounds 5 to 9, Lanes 16P-R5B, 16P-R6A, 16P-R6B,
    16P-R7A, 16P-R7B, 16P-R8A, 16P-R8B and 16P-R9B);""",
        """`:36`, `:50-70`). The one exception
    is the owner's own stop or restart of the trio under O13, and only by `util/isolated_stack.bash --down` and `--up`
    on its default ports, whose port kills reach the trio's ports alone (8051, 8211, 8202 and 8101, `:599-602`), with
    `JUNIPER_E2E_RUN_DIR` a fixed directory of its own under the experiment root, never `e2e-legs-2026-10-10` (`--down`
    deletes `*.pid` there, `:608`); never by `util/kill_all_pythons.bash` (`sudo kill -9` on every `python`, `:4`, the
    legs among them) or `util/ad-hoc/e2e_f037_ab_premerge_leg.bash down` (it kills the `:8052` leg). Point no
    stack tool's run directory at a guard directory, where `util/ad-hoc/2026-09-08_cascor_leg_swap.bash` and
    `util/ad-hoc/e2e_f039_relaunch_canopy.bash` kill the pid they find (rounds 5 to 11, Lanes 16P-R5B, 16P-R6A, 16P-R6B,
    16P-R7A, 16P-R7B, 16P-R8A, 16P-R8B, 16P-R9B, 16P-R10A, 16P-R10B and 16P-R11B);""",
    ),
    # ==== Ledger, item 29: this worktree's tmp/, all of it. Lane 16P-R11B MINOR 1.
    (
        LEDGER,
        """    its gitignored `tmp/` (each round's lane scratch, `blobs/`, `r<N>_archive_{dryrun,run}.txt` and `r<N>_precommit.txt`
    from round 8 on, which the rounds' records, briefs and archived probes cite or read; the archiver copies `.py`
    probes only) is no longer used""",
        """    its gitignored `tmp/` (from round 8 on: each round's lane scratch, `blobs/`, archive-run, pre-commit, link-check,
    pass-diff and path-list outputs, and the orchestrator's own scratch, which the rounds' records, briefs and archived
    probes cite or read, the archiver copying `.py` probes only; and the `/tmp` directive's `ceiling-test/`,
    `tmp-rule-2360/` and `tmp-rulings-2026-10-26/`, which juniper-ml#2360 and its ten sibling PRs, open on 2026-10-26,
    still use; round 11, Lane 16P-R11B) is no longer used""",
    ),
    # ==== Ledger, item 35: "it can write". Lane 16P-R11B NIT 1.
    (
        LEDGER,
        """      (the owner's directive, 2026-10-26), with `TMPDIR` an existing directory outside `/tmp` and `/var/tmp` of at
      most 75 characters (its forkserver's sockets""",
        """      (the owner's directive, 2026-10-26), with `TMPDIR` an existing directory it can write, outside `/tmp` and
      `/var/tmp`, of at most 75 characters (its forkserver's sockets""",
    ),
    (
        LEDGER,
        """      (the owner's directive, 2026-10-26), each with `TMPDIR` an existing directory outside `/tmp` and `/var/tmp` of at
      most 75 characters (item 29;""",
        """      (the owner's directive, 2026-10-26), each with `TMPDIR` an existing directory it can write, outside `/tmp` and
      `/var/tmp`, of at most 75 characters (item 29;""",
    ),
    # ==== Ledger, round 10's record: the revised counting ruling, its G-TMP wording, its own gates, its probe's path.
    # Lane 16P-R11A MINORs 3 and 4, NITs 3 and 4; Lane 16P-R11B NIT 3.
    (
        LEDGER,
        """  and local Docker builds ignore it, pytest and grep/find counts do not, full-tree and log copies may live there, and a
  work arc's files there are kept""",
        """  and local Docker builds ignore it, pytest does not, and grep/find counts did not until the owner revised that ruling
  the same day, after this round's freeze, so that a counting script searches the repo with `tmp/` excluded, or `tmp/`
  alone; full-tree and log copies may live there, and a
  work arc's files there are kept""",
    ),
    (
        LEDGER,
        """    was fixed by hand: its `pass` gained a comment, and a header line says so. No probe holds a home-directory literal;
    twelve hold 14 G-TMP lines.""",
        """    was fixed by hand: its `pass` gained a comment, and a header line says so. No probe holds a home-directory literal;
    twelve hold 14 G-TMP lines. Its pre-commit run, over the PR's 694 paths, skipped the link check
    (`SKIP=juniper-check-doc-links`), and the hook's checker with its arguments and `--exclude tmp` passed on 1,660
    files, as it does on a clean extraction of `6a098df8` (recorded in round 11, Lane 16P-R11A).""",
    ),
    (
        LEDGER,
        """    - the G-TMP step: its scope and figures (222 lines in 84 files at `76d5f2c7`, 123 in seven passes, 115 inside their
      strings; 293 in 94 at `0f552d03`, 177 in eight passes, 168 inside),""",
        """    - the G-TMP step: its scope and figures (222 lines in 84 files at `76d5f2c7`, 123 in seven of the round passes, 115
      inside their strings; 293 in 94 at `0f552d03`, 177 in eight, 168 inside),""",
    ),
    (
        LEDGER,
        """  - **The orchestrator's own `/tmp` write.** A first run of its socket-path probe, with a 128-character base, made""",
        """  - **The orchestrator's own `/tmp` write.** A first run of its socket-path probe
    (`tmp/phase16-round10/orch/af_unix_bound.py`, archived in round 11 as
    `util/ad-hoc/2026-10-26_phase16_r10_o_af_unix_bound.py`), with a 128-character base, made""",
    ),
    # ==== Ledger, round 11's record.
    (
        LEDGER,
        """  - **Round 10 changed owed actions** (the removals, the G-TMP step, the `TMPDIR` bound, the leg restart and item 35's
    servers), so §4 of the consensus procedure requires round 11.""",
        """  - **Round 10 changed owed actions** (the removals, the G-TMP step, the `TMPDIR` bound, the leg restart and item 35's
    servers), so §4 of the consensus procedure requires round 11.
- **Round 11** (2026-10-26): two lanes on the frozen local commit `6a098df8`, briefed on round 10's pass and what came
  with it, and on what had happened since that freeze: the owner's `tmp/` rulings carried out as signed commits on the
  eleven `/tmp` PRs, juniper-ml#2360 reported DIRTY, and the owner's merge approval
  (`reports/e2e-canopy-2026-09-02/drafts/lane16PR11_common_brief.md` and `lane16PR11{A,B}_phase16_port_brief.md`).
  Both lanes stopped on a session limit and were resumed by a message that added the owner's revised ruling: a
  counting script searches the repo with `tmp/` excluded, or `tmp/` alone, both only for a stated edge case. The
  reports, verbatim (each lane's last text after the resumption), are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-26_validator_reports_phase16_port_round11.md`.
  - **Lane 16P-R11A** (replay and re-derivation of round 10's pass, records, probes and docstring change):
    SOUND-WITH-FIXES, five MINORs and five NITs. Round 10's pass replays byte for byte, its figures re-derive, and its
    21 probes rebuild.
  - **Lane 16P-R11B** (adversarial on round 10's changes: the removals under the retention ruling, the `TMPDIR` bound,
    the leg restart's command, the reaper check, O13 and the G-TMP step): SOUND-WITH-FIXES, two MAJORs, five MINORs
    and nine NITs. Every round-10 finding was taken but the two round 10's record names; one was taken wrongly (Lane
    16P-R10A's NIT 8).
  - Their own probes are archived as `util/ad-hoc/2026-10-26_phase16_r11_{a,b}_*.py` (21 files: 14 and 7), with no
    predicted CodeQL alert. Two of lane `a`'s held a home-directory literal: `p06`'s is rewritten by
    `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`, and `p13`'s, in a dict the tool refuses, by hand,
    with a marker line. Round 10's three orchestrator scripts are archived too, as
    `util/ad-hoc/2026-10-26_phase16_r10_o_*.py` (Lane 16P-R11B's MINOR 1), their two unused imports fixed, one by hand.
  - **What round 11 changed** (`util/ad-hoc/2026-10-26_phase16_ledger_round11_corrections.py`; each re-derived by the
    orchestrator before it was applied):
    - the kill rule: no exception before its list of killers; the owner's stop or restart of the trio only by the
      stack's `--down` and `--up` on its default ports, with a run directory of its own, never the legs' guard
      directory, and never by `util/kill_all_pythons.bash` or `e2e_f037_ab_premerge_leg.bash down`, in item 29,
      h1025's rule, O13 and the PR body draft (Lane 16P-R11B's MAJOR 1);
    - the copy-first condition in every removal step: the parent's A9, `agile-napping-popcorn` and turing's trees in
      h1021's item 9 (Lane 16P-R11B's MAJOR 2); and this worktree's `tmp/` inventory, with the `/tmp` arc's
      directories (Lane 16P-R11B's MINOR 1);
    - the G-TMP step: the passes its figures count, named, and `6a098df8`'s figures (347 lines in 107 files, 217 in
      nine passes: 206 inside their strings, 10 in their docstrings, 1 in a comment); #2360's merge state read too; its
      baseline regenerated on a fresh checkout once `main` is merged into it, by `update-branch` or, while it is DIRTY,
      by a signed merge resolving its conflict, with its convention doc's §4.6 figures; and Order A's diff may lower
      entries for files `main` cleaned (Lane 16P-R11A's MINORs 3 and 5, Lane 16P-R11B's MINOR 3 and NIT 9);
    - the line pin: every cited line #2360 moves (Lane 16P-R11A's MINOR 1, Lane 16P-R11B's MINOR 4);
    - the leg restart: its commands run from a juniper-ml checkout's root, the 2026-10-10 stdout log copied out first,
      and a demo leg's training stopped by `POST /api/train/stop`, as the 2026-10-10 wrappers did (Lane 16P-R11A's NIT
      5, Lane 16P-R11B's MINOR 5 and NIT 5);
    - the `TMPDIR` bound's words everywhere: "it can write", `TEMP` and `TMP` before `/tmp`, and "on the Linux host" in
      A1 (Lane 16P-R11B's NIT 1);
    - h1025's message to turing about h1021's item 9 and the unversioned rulings (Lane 16P-R11B's MINOR 2); the link
      check's citation, `cli.py:91`, `:95` (Lane 16P-R11A's MINOR 2); `ea_finish_cells.bash`'s output under `/tmp`
      (Lane 16P-R11B's NIT 6); the PR body draft's one pass per invocation (NIT 7); round 10's record: its pre-commit
      run and link check, its probe's path, its G-TMP wording and the owner's revised counting ruling (Lane
      16P-R11A's MINORs 3 and 4, NITs 3 and 4; Lane 16P-R11B's NIT 3); the round-10 handoff's banner (Lane
      16P-R11B's NITs 3 and 4); two attribution tags (Lane 16P-R11A's NIT 2); and h1025's three over-long lines (Lane
      16P-R11B's NIT 2);
    - outside the pass: the pre-commit helper's link-check citation (Lane 16P-R11A's MINOR 2), and round 10's three
      orchestrator scripts archived (Lane 16P-R11B's MINOR 1).
  - **Recorded, not changed:** round 10's pass docstring's slips (Lane 16P-R11A's NIT 1): "a 76- or 77-character
    `TMPDIR`" is 76 to 79; `literal_lines` is at `:125-133`; each verify worktree's three logs are two legs'; and only
    `b_p04`'s marker names its literal. The pass replays unchanged. The `TMPDIR` correction reached juniper-ml#2360 as
    `8563b535` (Lane 16P-R11B's NIT 8).
  - **Not taken:** none.
  - **Unresolved dissent.** Unchanged: F-CANOPY-067's (Phase 13, Lane 13-B), as round 2's record states it.
  - **Round 11 changed owed actions** (the kill rule's exception and the removal steps), so §4 of the consensus
    procedure requires round 12.""",
    ),
    # ==== h1025: the goal statement's wrap. Lane 16P-R11B NIT 2.
    (
        H_1025,
        """3. Run item 35's drives on legs here, restarting each 2026-10-10 leg first as item 29's Legs bullet says, F-CANOPY-073's""",
        """3. Run item 35's drives on legs here, restarting each 2026-10-10 leg first as item 29's Legs bullet says,
   F-CANOPY-073's""",
    ),
    # ==== h1025: the recipe's link-check citation. Lane 16P-R11A MINOR 2.
    (
        H_1025,
        """(`pass_filenames: false`, `:285`;
   `juniper-doc-tools/juniper_doc_tools/check_doc_links.py:191`, `:437-438`)""",
        """(`pass_filenames: false`, `:285`;
   `juniper-doc-tools/juniper_doc_tools/cli.py:91`, `:95`; `check_doc_links.py:191`)""",
    ),
    # ==== h1025: the G-TMP step. Lane 16P-R11A MINORs 3 and 5; Lane 16P-R11B MINOR 3 and NIT 9.
    (
        H_1025,
        """     such lines in 84 files under `util/ad-hoc/`, 123 of them in the seven round passes (115 inside their substitution
     strings, 8 in their docstrings), and at `0f552d03` 293 in 94 files, 177 in the eight passes (168 inside their
     strings, 9 in their docstrings); each round's pass and probes add more, so recount on the final tree.""",
        """     such lines in 84 files under `util/ad-hoc/`, 123 of them in seven of the round passes (Phase 16's rounds 4 to 8
     and the 2026-10-10 passes of rounds 2 and 4; 115 inside their substitution strings, 8 in their docstrings), at
     `0f552d03` 293 in 94 files, 177 in eight (the same and Phase 16's round 9; 168 and 9), and at `6a098df8` 347 in
     107, 217 in nine (206 inside their strings, 10 in their docstrings, 1 in a comment of round 10's pass); each
     round's pass and probes add more, so recount on the final tree.""",
    ),
    (
        H_1025,
        """(`gh pr view 2360 --repo pcalnon/juniper-ml --json state,mergedAt`) before the push, before each""",
        """(`gh pr view 2360 --repo pcalnon/juniper-ml --json state,mergedAt,mergeStateStatus`) before the push, before each""",
    ),
    (
        H_1025,
        """If it has not merged, land first, and tell the owner that #2360 must regenerate its baseline
     (`python3 util/tmp_path_literal_check.py --update-baseline`) on its own tree after its `update-branch` has brought
     these files in, or its whole-scope step and baseline test (`tests/test_tmp_path_literal_check.py:503-506`) fail on
     them.""",
        """If it has not merged, land first (the owner's order, 2026-10-26: #2360 merges last), and tell the owner that #2360
     must regenerate its baseline (`python3 util/tmp_path_literal_check.py --update-baseline`) on a fresh checkout of
     its head once `main`, with these files, has been merged into it (by `update-branch`, or, while GitHub reports
     #2360 DIRTY, as it has since 2026-10-26, by a signed merge of `main` that resolves its conflict, in files this
     branch does not touch), never in a worktree still at an older head, and update its convention doc's §4.6
     figures; else its whole-scope step and baseline test (`tests/test_tmp_path_literal_check.py:503-506`) fail on
     them.""",
    ),
    (
        H_1025,
        """check that its diff only adds this branch's files, push that one file""",
        """check that its diff only adds this branch's files (it may also lower entries for files `main` has cleaned, which is
     harmless), push that one file""",
    ),
    # ==== h1025: the turing message, and the removals. Lane 16P-R11B MINOR 2 and MAJOR 2.
    (
        H_1025,
        """h1021's item 9 now removes
       `sequential-coalescing-boot` with `git worktree remove` alone and keeps its branch until O2; the parent's""",
        """h1021's item 9 now removes
       `sequential-coalescing-boot` with `git worktree remove` alone, only after copying any work-arc file in its ignored
       `tmp/` or `logs/` to a non-temporary directory, and keeps its branch until O2; the owner's 2026-10-26 `tmp/`
       rulings (retention, and counting scripts that exclude `tmp/` or search only it) are in the Linux host's
       `Juniper/AGENTS.md`, which turing cannot see; the parent's""",
    ),
    (
        H_1025,
        """   - **juniper-ml:** the worktree `agile-napping-popcorn`, once its staged copies are confirmed to be what #2196
     merged, with `git worktree remove`,""",
        """   - **juniper-ml:** the worktree `agile-napping-popcorn`, once its staged copies are confirmed to be what #2196
     merged and any work-arc file in its ignored `tmp/` or `logs/` is copied to a non-temporary directory (the owner's
     ruling of 2026-10-26; `git worktree remove` refuses a tree with staged changes unless forced) (round 11, Lane
     16P-R11B), with `git worktree remove`,""",
    ),
    # ==== h1025, Legs: where the restart runs from, the old stdout log, "it can write", the demo stop. Lane 16P-R11A
    # NIT 5; Lane 16P-R11B MINOR 5, NITs 1 and 5.
    (
        H_1025,
        """Restart a leg before item 35 uses it, from its
     worktree: first its `down` with""",
        """Restart a leg before item 35 uses it, serving its
     worktree, with the commands below run from a juniper-ml checkout's root: first copy its 2026-10-10 stdout log,
     `/tmp/juniper-e2e/canopy-<port>.log`, to the experiment root or a repository's `tmp/` (`/tmp` ages it out), then its
     `down` with""",
    ),
    (
        H_1025,
        """then, with `TMPDIR` an existing directory outside `/tmp` and `/var/tmp` of at most 75 characters (item
     29's ledger text gives why),""",
        """then, with `TMPDIR` an existing directory it can write, outside `/tmp` and `/var/tmp`, of at most 75 characters
     (item 29's ledger text gives why),""",
    ),
    (
        H_1025,
        """A demo leg starts its simulated training at launch (`:92-96`): stop it
     unless the drive needs it (the README's `:111-113`).""",
        """A demo leg starts its simulated training at launch (`:92-96`): unless the
     drive needs it, stop it with `curl -s --max-time 10 -X POST http://127.0.0.1:<port>/api/train/stop`, as the
     2026-10-10 wrappers did (`util/ad-hoc/2026-10-10_pacer_demo_training_census_pair.bash:59`, `:65`; the README's
     `:111-113`).""",
    ),
    # ==== h1025, the reaper rule: the caller's /tmp log, the kill exception narrowed, the long line, the tags. Lane
    # 16P-R11B MAJOR 1, NITs 2 and 6; Lane 16P-R11A NIT 2.
    (
        H_1025,
        """in one unattended loop (`:50-52`) and takes its cells as arguments (`:35-36`) (round 10, Lanes 16P-R10A and
     16P-R10B). Its callers are""",
        """in one unattended loop (`:50-52`) and takes its cells as arguments (`:35-36`); its usage line sends the output to
     `/tmp/ea_finish.log` (`:16`), so send it under a repository's `tmp/` instead (rounds 10 and 11, Lanes 16P-R10A,
     16P-R10B and 16P-R11B). Its callers are""",
    ),
    (
        H_1025,
        """     pattern or by port, which no guard stops, except the owner's own stop or restart of the trio under O13:
     `util/kill_all_pythons.bash` (the two skills' last resort),""",
        """     pattern or by port, which no guard stops: `util/kill_all_pythons.bash` (the two skills' last resort),""",
    ),
    (
        H_1025,
        """`:572-576`), `util/ad-hoc/e2e_f037_ab_premerge_leg.bash down`""",
        """`:572-576`),
     `util/ad-hoc/e2e_f037_ab_premerge_leg.bash down`""",
    ),
    (
        H_1025,
        """     way before any reaper run; the trio's stop or restart is the owner's (O13) (rounds 5 to 9, Lanes 16P-R5B, 16P-R6A,
     16P-R6B, 16P-R7A, 16P-R7B, 16P-R8A, 16P-R8B and 16P-R9B).""",
        """     way before any reaper run. The trio's stop or restart is the owner's (O13), and only by
     `util/isolated_stack.bash --down` and `--up` on its default ports, whose port kills reach the trio's ports alone
     (8051, 8211, 8202 and 8101, `:599-602`), with `JUNIPER_E2E_RUN_DIR` a fixed directory of its own under the
     experiment root, never `e2e-legs-2026-10-10` (`--down` deletes `*.pid` there, `:608`); never by
     `util/kill_all_pythons.bash` (`sudo kill -9` on every `python`, `:4`, the legs among them) or
     `util/ad-hoc/e2e_f037_ab_premerge_leg.bash down` (it kills the `:8052` leg) (rounds 5 to 11, Lanes 16P-R5B,
     16P-R6A, 16P-R6B, 16P-R7A, 16P-R7B, 16P-R8A, 16P-R8B, 16P-R9B, 16P-R10A, 16P-R10B and 16P-R11B).""",
    ),
    # ==== h1025, item 35: the long line, and "it can write". Lane 16P-R11B NITs 1 and 2.
    (
        H_1025,
        """     restarted leg is a new process, item 29), or `main` and a pre-#731 tree, every leg on dash 4.x: any tree before canopy#760 has a floor that admits dash 3.x, which is inert""",
        """     restarted leg is a new process, item 29), or `main` and a pre-#731 tree, every leg on dash 4.x: any tree before
     canopy#760 has a floor that admits dash 3.x, which is inert""",
    ),
    (
        H_1025,
        """     never under `/tmp` (the owner's directive, 2026-10-26), and with `TMPDIR` an existing directory outside `/tmp` and
     `/var/tmp` of at most 75 characters (item 29;""",
        """     never under `/tmp` (the owner's directive, 2026-10-26), and with `TMPDIR` an existing directory it can write,
     outside `/tmp` and `/var/tmp`, of at most 75 characters (item 29;""",
    ),
    (
        H_1025,
        """       clear of the trio's and the legs', and with `TMPDIR` an existing directory outside `/tmp` and `/var/tmp` of at
       most 75 characters (item 29);""",
        """       clear of the trio's and the legs', and with `TMPDIR` an existing directory it can write, outside `/tmp` and
       `/var/tmp`, of at most 75 characters (item 29);""",
    ),
    # ==== The parent: A9's copy-first condition, A1's TMPDIR, O13's TMPDIR and kill exception. Lane 16P-R11B MAJORs 1
    # and 2, NIT 1.
    (
        H_PARENT,
        """**A9 (cleanup, gated on A6).** juniper-ml worktrees per `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`;""",
        """**A9 (cleanup, gated on A6).** First copy each worktree's ignored `logs/` and every work-arc file in its ignored `tmp/` to a
non-temporary directory: `git worktree remove` deletes ignored files (the ledger's `:2638-2639`; the owner's ruling of 2026-10-26), a canopy
leg served from a worktree's `src/` logs into its `logs/` (canopy's tracked `src/logs` links to `../logs`), and juniper-ml's procedure
harvests nothing (its Phase 4) (round 11 of Phase 16's review). Then juniper-ml worktrees per `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`;""",
    ),
    (
        H_PARENT,
        """and run it with `TMPDIR` an existing directory outside `/tmp` and `/var/tmp` of
at most 75 characters (round 10 of Phase 16's review)).""",
        """and run it with `TMPDIR` an existing directory it can write, outside `/tmp` and
`/var/tmp`, of at most 75 characters on the Linux host (rounds 10 and 11 of Phase 16's review)).""",
    ),
    (
        H_PARENT,
        """(Python skips a `TMPDIR` it cannot write and uses `/tmp`; cascor's""",
        """(Python skips a `TMPDIR` it cannot write, then tries `TEMP` and `TMP`, then `/tmp`; cascor's""",
    ),
    (
        H_PARENT,
        """once, which runs one pass per invocation; while the trio or a leg is up, run nothing that kills by pattern or by port, except the owner's
own stop or restart of the trio under this question (`util/kill_all_pythons.bash`,""",
        """once, which runs one pass per invocation; while the trio or a leg is up, run nothing that kills by pattern or by port
(`util/kill_all_pythons.bash`,""",
    ),
    (
        H_PARENT,
        """`util/ad-hoc/e2e_f037_ab_premerge_leg.bash down`, `util/ad-hoc/e2e_canopy_leg_restart.bash`) (rounds 5 to 10 of Phase 16's review).""",
        """`util/ad-hoc/e2e_f037_ab_premerge_leg.bash down`, `util/ad-hoc/e2e_canopy_leg_restart.bash`), except the owner's own stop or restart of
the trio under this question by the stack's `--down` and `--up` on its default ports alone, which kill only on the trio's ports
(`util/isolated_stack.bash:599-602`), with a run directory of its own under the experiment root, never `e2e-legs-2026-10-10` (rounds 5
to 11 of Phase 16's review).""",
    ),
    # ==== h1021: turing's trees, copied out first. Lane 16P-R11B MAJOR 2.
    (
        H_1021,
        """and the predecessor's `-f069` and `-f028`. Keep""",
        """and the predecessor's `-f069` and `-f028`, each after its `logs/` (a canopy leg's
   logs; canopy's tracked `src/logs` links to `../logs`) is copied to a non-temporary directory, unless Phase 17's evidence
   already holds what it needs (Phase 16's ledger, its `:2638-2639`; round 11). Keep""",
    ),
    # ==== The round-10 handoff's banner: the revised counting ruling, and what its owner questions now are. Lane
    # 16P-R11B NITs 3 and 4; Lane 16P-R11A NIT 4.
    (
        H_R10,
        """> owner's rulings on `tmp/` (the doc-link checker and local Docker builds ignore it, pytest and grep/find counts do
> not, full-tree and log copies may live there, and a work arc's files there are kept until no arc or record needs
> them and they are archived as needed). The others stand.""",
        """> owner's rulings on `tmp/` (the doc-link checker and local Docker builds ignore it, pytest does not, full-tree and
> log copies may live there, and a work arc's files there are kept until no arc or record needs them and they are
> archived as needed), and the owner's later revision that a counting script deliberately searches the repo with
> `tmp/` excluded, or `tmp/` alone, both only for a stated edge case, which replaced "grep/find counts include
> `tmp/`". The others stand, except its O13 question and its worktree-removal condition, which the parent's O13 and
> the ledger's item 29 supersede (round 11, Lanes 16P-R11A and 16P-R11B).""",
    ),
    # ==== The PR body draft: "it can write", the kill exception, one pass per invocation. Lane 16P-R11B MAJOR 1,
    # NITs 1 and 7.
    (
        PR_DRAFT,
        """with an existing `TMPDIR` outside `/tmp` and `/var/tmp` of at most 75 characters""",
        """with an existing `TMPDIR` it can write, outside `/tmp` and `/var/tmp`, of at most 75 characters""",
    ),
    (
        PR_DRAFT,
        """Nothing that kills by pattern or by port runs while the trio or a leg is up.""",
        """Nothing that kills by pattern or by port runs while the trio or a leg is up,
  except the owner's stop or restart of the trio through the stack's own `--down` and `--up` on its default ports, which reach only the trio's ports (O13).""",
    ),
    (
        PR_DRAFT,
        """repeated before each pass of a caller that reaps more than once.""",
        """repeated before each pass of a caller that reaps more than once, which runs one pass per invocation.""",
    ),
    # ==== The probe-archive record: round 11's run, and round 10's orchestrator scripts. Lane 16P-R11B MINOR 1.
    (
        ARCHIVE_RUNS,
        """- **G5:** no probe holds a home-directory literal (0 lines in 21 files).
- **Markers:** no probe holds a whole `detect-private-key` marker.""",
        """- **G5:** no probe holds a home-directory literal (0 lines in 21 files).
- **Markers:** no probe holds a whole `detect-private-key` marker.

## Round 11 (archived 2026-10-26)

- **Lanes:** `a` = Lane 16P-R11A, `b` = Lane 16P-R11B.
- **Blob listings:** round 10's, and juniper-ml `6a098df8`.
- **Excludes:**
  - lane `a`: `replay/*`, `want/*`, `mut/*`, `mutA/*`, `mutB/*`, `mutC/*`, `tars/*`, `full6a/*`, `arch_p16/*`,
    `rebuild_r10/*`, `tools/*`, `dl2360/*`, and its copies `pass_r10.py`, `triage_6a.py`, `precommit_helper_6a.py`,
    `check_doc_links_6a.py`, `doc_tools_cli_6a.py`, `restart_leg_preserving_env_6a.py`, `g5_rewrite_6a.py`,
    `archiver_6a.py`, `fixer_6a.py`, `prescreen_6a.py`;
  - lane `b`: `f/*`, `dl2360/*`.
- **Printed:** `TOTAL archive=21 left-out-copies=0 excluded=3164 refused=0`, of 3,185 files, as its dry run had.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 3,164 excluded, 3,155
  are copies the listings recognise, and 9 are lane `a`'s reconstructions (`rebuild_r10/`) of round 10's nine edited
  probes as they were before their edits.
- **Fixed:** no predicted alert.
- **Rewritten for G5:** two of lane `a`'s probes: `p06`, whose scratch base is a home-directory path, by
  `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py` (1 assignment, with its marker line); and `p13`, whose
  literal is a `TMPDIR` value in a dict the tool refuses, by hand, with a marker line that gives the archived text.
- **Markers:** no probe holds a whole `detect-private-key` marker.
- **Round 10's orchestrator scripts**, archived in round 11 (Lane 16P-R11B's MINOR 1) by the same wrapper, as round
  10's lane `o`, with its outputs kept in round 11's scratch (`r10_archive_{dryrun,run}.txt`): `gtmp_exposure.py`,
  `gtmp_whole_scope_vs_baseline.py` and `af_unix_bound.py` from `tmp/phase16-round10/orch/`, excluding `dl2360/*`
  (#2360's files, downloaded), as `util/ad-hoc/2026-10-26_phase16_r10_o_*.py`. It printed `TOTAL archive=3
  left-out-copies=0 excluded=2 refused=0`. Their two unused imports are fixed, one by the fixer and one, in
  `af_unix_bound.py`, by hand (a form the fixer refuses), with a header line that also notes that its docstring's "76
  characters" should read 80.""",
    ),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    subs = list(SUBS)
    texts = {}
    # Each substitution must match exactly once in its file both before the pass and at its own turn, so one that
    # an earlier substitution overlapped stops the pass instead of silently changing nothing.
    for path, old, _new in subs:
        texts.setdefault(path, Path(path).read_text(encoding="utf-8"))
        n = texts[path].count(old)
        if n != 1:
            raise SystemExit(f"{path}: expected one match in the original, found {n}: {old[:100]!r}")
    for k, (path, old, new) in enumerate(subs):
        n = texts[path].count(old)
        if n != 1:
            raise SystemExit(f"{path}: substitution {k} expected one match at its turn, found {n}: {old[:100]!r}")
        texts[path] = texts[path].replace(old, new, 1)
    per = {}
    for path, _o, _n in subs:
        per[path] = per.get(path, 0) + 1
    if args.check:
        print(f"all {len(subs)} substitutions match once, in order: " + ", ".join(f"{p} {n}" for p, n in per.items()))
        return 0
    for path, text in texts.items():
        Path(path).write_text(text, encoding="utf-8")
    print(f"applied {len(subs)} substitutions to {len(texts)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
