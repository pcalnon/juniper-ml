#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-27
# Status      : ad-hoc — one review round's correction pass; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Round 12's corrections to the canopy E2E ledger's Phase 16 (the port), replayable from the frozen commit ``4dcd0cd7``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it (round 12's
reports: ``reports/e2e-canopy-2026-09-02/consensus/2026-10-27_validator_reports_phase16_port_round12.md``). Every
figure, quote and source line was re-derived by the orchestrator before use:
- the stack, at this branch's ``f694a450`` text: ``PROJECT_DIR`` from the script's own location (``:79-88``), its run
  directory (``:115-117``), the data venv's rebuild and editable install (``:361-368``), the pid files (``:380``,
  ``:412``, ``:522``), ``wait_for_health`` taking any 200 (``:231-244``), ``stop_port``'s ``kill`` with no wait
  (``:538``), the ``:8211`` pre-check (``:556-560``), the failed bring-up's ``do_down`` (``:572-576``), ``do_down``'s
  four port stops (``:596-602``), its removal of ``data/``, the data venv and ``*.pid`` (``:607-608``) and of the
  canopy primary's ``src/snapshots/snapshot_*.h5`` (``:623``); ``RECURRENCE_PORT`` 8211, the optional fourth leg
  (``:103-105``);
- the leg launcher's log, ``$RUN_DIR/canopy-$PORT.log`` (``:64``), written through ``>"$LOG"`` (``:113``), and its
  ``down``, which kills by the pid file and touches nothing else (``:133-155``);
- canopy at ``25c5c887`` (Lane 16P-R12B's extractions, each matching that commit's blob id): ``/api/train/stop``
  answers ``{"status": "stopped"}``, or 409 (``src/main.py:3794-3812``), and its auth is open while no API key is
  configured (``src/security.py:589-591``);
- the parent's C1 (``:483-487``), its commands (``:579-587``), A9 (``:357-362``), O13 (``:534-540``) and § Lane C's
  W5 harvest (``:476-481``); h1021's item 9 (``:119-128``); h1025's lines as each lane cites them; every one of C1's
  four worktrees and ``agile-napping-popcorn`` exists and none is locked (``git worktree list --porcelain``);
- round 11's ``p06``: its ``from pathlib import Path`` at ``:44``, inside ``CHILD`` (``:42-55``), with ``BASE`` at
  ``:22`` using ``Path``; the G5 tool's line-regex insertion (``:61-62``, ``:90-98`` before this round);
- round 11's records: ``r11_precommit.txt`` (the link check "Skipped"), ``r11_linkcheck.txt`` (1,664 files),
  ``r11_pr_paths.txt`` (723 paths); round 10's pass docstring (``:18-19``, ``:39-40``); the report extractor's
  ``(not resumed)``, its label for a transcript with no later round's brief (``…_by_round.py:153``);
- #2360: ``96c54b9f``'s parents ``edb1d0fe`` and ``ff6cc37d``, committed by GitHub at 2026-10-27 19:20:49Z, verified;
  its convention doc's §4.6 (``:159-160``) and its CHANGELOG entry (``:18``) at that head; BEHIND since
  juniper-ml#2376 merged (2026-10-28 01:21:06Z, ``efab1e08``), its auto-merge armed since 19:19:55Z;
- ``main``'s CI: failed on ``ff6cc37d`` (run 40567581970), passed on ``efab1e08`` (run 40614515606);
- the merges since the launch: slacker#1, data-client#244, data#494, canopy#774, juniper-cascor-worker#219
  (2026-10-28 01:27:55Z, ``a3fdc71b``) and #217 (01:32:00Z, ``ef250661``).

Not part of this pass: the G5 tool's insertion point, found by ``ast`` since this round, with its self-test (9 of 9),
and round 11's ``p06``'s import moved to module level by hand (Lane 16P-R12A's MAJOR 1); the SUPERSEDED banners on
the two round-12 handoffs, new to the tree; round 12's 27 archived lane probes and the orchestrator's three scripts;
this pass; and round 12's report archive and briefs. Run from the juniper-ml worktree root on a tree whose files equal
``4dcd0cd7``'s:

    python3 util/ad-hoc/2026-10-27_phase16_ledger_round12_corrections.py [--check]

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
R11_REPORTS = "reports/e2e-canopy-2026-09-02/consensus/2026-10-26_validator_reports_phase16_port_round11.md"

SUBS = [
    # ==== Ledger, round 11's record: the counting ruling's "both". Lane 16P-R12B NIT 1.
    (
        LEDGER,
        """counting script searches the repo with `tmp/` excluded, or `tmp/` alone, both only for a stated edge case. The""",
        """counting script searches the repo with `tmp/` excluded, or `tmp/` alone, or, only for a stated edge case that
  needs both, both. The""",
    ),
    # ==== Ledger, round 11's record: its pre-commit run and link check. Lane 16P-R12A MINOR 5.
    (
        LEDGER,
        """    `util/ad-hoc/2026-10-26_phase16_r10_o_*.py` (Lane 16P-R11B's MINOR 1), their two unused imports fixed, one by hand.""",
        """    `util/ad-hoc/2026-10-26_phase16_r10_o_*.py` (Lane 16P-R11B's MINOR 1), their two unused imports fixed, one by hand.
    Its pre-commit run, over the PR's 723 paths, skipped the link check (`SKIP=juniper-check-doc-links`), and the
    hook's checker with its arguments and `--exclude tmp` passed on 1,664 files, as it does on a clean extraction of
    `4dcd0cd7`; one probe holds 1 G-TMP line (`a_p06:59`) (recorded in round 12, Lane 16P-R12A).""",
    ),
    # ==== Ledger, round 11's record: C1 was not among the removal steps. Lane 16P-R12A MAJOR 2; Lane 16P-R12B MAJOR 2.
    (
        LEDGER,
        """    - the copy-first condition in every removal step: the parent's A9, `agile-napping-popcorn` and turing's trees in""",
        """    - the copy-first condition in three removal steps: the parent's A9, `agile-napping-popcorn` and turing's trees in""",
    ),
    # ==== Ledger, round 11's record: the banner's credit. Lane 16P-R12A NIT 4.
    (
        LEDGER,
        """the round-10 handoff's banner (Lane
      16P-R11B's NITs 3 and 4); two attribution tags (Lane 16P-R11A's NIT 2); and h1025's three over-long lines (Lane
      16P-R11B's NIT 2);""",
        """the round-10 handoff's banner (Lane
      16P-R11A's NIT 4, Lane 16P-R11B's NITs 3 and 4); two attribution tags (Lane 16P-R11A's NIT 2); and h1025's
      three over-long lines (Lane 16P-R11B's NIT 2);""",
    ),
    # ==== Ledger, round 11's record: what "Recorded, not changed" and "Not taken" left out. Lane 16P-R12A NIT 1 and
    # MINOR 1; Lane 16P-R12B NIT 6, MINORs 4 and 5.
    (
        LEDGER,
        """    `8563b535` (Lane 16P-R11B's NIT 8).
  - **Not taken:** none.""",
        """    `8563b535` (Lane 16P-R11B's NIT 8). Two more of that docstring's slips, which Lane 16P-R11A's MINOR 2 asked be
    noted: "the checker's root search (`check_doc_links.py:437-438`)", which the hook never reaches (it starts at
    `cli.py:91`, `:95`), and "123 in the seven round passes" and "177 in the eight passes", which are seven and eight
    of the passes, not all of them (recorded in round 12, Lane 16P-R12A's NIT 1, Lane 16P-R12B's NIT 6).
  - **Not taken:** none meant, but two were taken in part, as round 12 found: Lane 16P-R11B's MINOR 1 reached the
    ledger's copy of this worktree's `tmp/` inventory and not h1025's (Lane 16P-R12A's MINOR 1, Lane 16P-R12B's
    MINOR 4), and its MAJOR 2 left `agile-napping-popcorn`'s staged tree to a `git worktree remove` that refuses it
    (Lane 16P-R12B's MINOR 5).""",
    ),
    # ==== Ledger, round 12's record. All findings; the facts since the launch.
    (
        LEDGER,
        """  - **Round 11 changed owed actions** (the kill rule's exception and the removal steps), so §4 of the consensus
    procedure requires round 12.""",
        """  - **Round 11 changed owed actions** (the kill rule's exception and the removal steps), so §4 of the consensus
    procedure requires round 12.
- **Round 12** (2026-10-27): two lanes on the frozen local commit `4dcd0cd7`, briefed on round 11's pass and what came
  with it, and on what had happened since that freeze, as observed at launch (22:33Z): juniper-ml#2360 no longer DIRTY
  after GitHub's own merge of `main` into it (`96c54b9f`), with its auto-merge armed; `main` red on five duplicati
  tests; and five of the ten sibling `/tmp` PRs merged
  (`reports/e2e-canopy-2026-09-02/drafts/lane16PR12_common_brief.md`, whose "Since the freeze" section was rewritten
  at launch, and `lane16PR12{A,B}_phase16_port_brief.md`, Lane B's item 4 rewritten at launch). Neither lane was
  resumed. The reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-27_validator_reports_phase16_port_round12.md`. The round ran from
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-26_canopy-phase16-round12-next.md`, and its pass from
  `HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md`, both now SUPERSEDED by h1025.
  - **Lane 16P-R12A** (replay and re-derivation of round 11's pass, records, probes and archived orchestrator
    scripts): SOUND-WITH-FIXES, two MAJORs, five MINORs and six NITs. Round 11's pass replays byte for byte, its
    figures re-derive, and the line pin holds at #2360's head.
  - **Lane 16P-R12B** (adversarial on round 11's changes: the kill rule's narrowed exception, copy-first removals, the
    G-TMP step under a DIRTY #2360, the leg restart): SOUND-WITH-FIXES, four MAJORs, six MINORs and eight NITs. Every
    round-11 finding was taken, two of them in part.
  - Their own probes are archived as `util/ad-hoc/2026-10-27_phase16_r12_{a,b}_*.py` (27 files: 14 and 13), and three
    of the orchestrator's own scripts as `…_r12_o_*.py`, with no predicted CodeQL alert and no home-directory literal;
    three of the 30 hold 4 G-TMP lines. Lane `a`'s canary, a deliberate prescreen control, is left out.
  - **Since the launch** (read by the orchestrator, 2026-10-27 and 2026-10-28 UTC):
    - the other five sibling `/tmp` PRs merged: slacker#1 (22:42:04Z), data-client#244 (22:44:36Z), data#494
      (22:46:56Z), canopy#774 (22:58:56Z), and juniper-cascor-worker#217 (2026-10-28 01:32:00Z, `ef250661`), once
      juniper-cascor-worker#219 had merged (01:27:55Z, `a3fdc71b`): pytest 9.2.0 (PyPI 2026-10-27 21:30:19Z) aborted
      worker's suite at configure, and #219 sets `asyncio_default_fixture_loop_scope`;
    - juniper-ml#2376 merged (2026-10-28 01:21:06Z, `efab1e08`): the duplicati lane fixture stages on a disk-backed
      root, and `main`'s CI passes again on `efab1e08`, after failing from `ff6cc37d` on the runner image ubuntu-26.04
      `20261012.163.1`, whose temp directory is tmpfs;
    - #2360 is BEHIND since #2376 merged, so `main`'s strict ruleset holds it; in the orchestrator's session the owner
      chose to leave its auto-merge armed, and approved juniper-cascor-worker#219's merge.
  - **What round 12 changed** (`util/ad-hoc/2026-10-27_phase16_ledger_round12_corrections.py`; each re-derived by the
    orchestrator before it was applied):
    - the trio's stop or restart: from the juniper-ml primary checkout, with the trio's own guard directory as the run
      directory, so that `--down` retires the trio's guards and `--up` writes them again; `--up` only once the trio's
      ports are free; what else `--down` deletes; and the stack's four ports, 8211 its optional recurrence leg's, not
      the trio's, in item 29, h1025's rule, O13, the PR body draft and h1025's verification line (Lane 16P-R12B's
      MAJOR 1, Lane 16P-R12A's MINOR 3);
    - the copy-first step in the parent's C1, its § Verification and A9's join (Lane 16P-R12A's MAJOR 2, Lane
      16P-R12B's MAJOR 2); where to copy and how to check, in A9, with a pointer from item 29, h1025 and h1021 (Lane
      16P-R12B's MINOR 6); and `agile-napping-popcorn`'s `--force` (Lane 16P-R12A's NIT 3, Lane 16P-R12B's MINOR 5);
    - the G-TMP step: #2360's `autoMergeRequest` read, its armed auto-merge and the owner's choice, its BEHIND hold,
      the end of its DIRTY state and GitHub's own merge as the only signed merge, and the figures its regeneration
      makes stale, in its convention doc's §4.6 and its CHANGELOG entry (Lane 16P-R12A's MINOR 4, Lane 16P-R12B's
      MAJOR 3 and MINOR 1); and a red duplicati test after `wait_for_checks.py` read as `main`'s, which #2376 fixed
      (Lane 16P-R12B's MINOR 2);
    - the leg restart: the 2026-10-10 stdout log copied after the `down`, to a name the `up` cannot truncate, its size
      checked, and the `up` in the same run directory; the demo stop's answer and its auth (Lane 16P-R12A's NIT 2,
      Lane 16P-R12B's MINOR 3 and NITs 4 and 5);
    - the G5 totals, 85 probes, 83 by the tool and 2 by hand, in h1025 and the PR body draft (Lane 16P-R12B's MAJOR
      4), and round 11's archive record of `p06` (Lane 16P-R12A's MAJOR 1);
    - h1025's copy of this worktree's `tmp/` inventory, with the siblings' merges (Lane 16P-R12A's MINOR 1, Lane
      16P-R12B's MINOR 4); h1025's message to turing, with h1021's copy-first step for turing's trees and #2360's
      convention doc (Lane 16P-R12A's MINOR 2, Lane 16P-R12B's NIT 7); round 11's record: its pre-commit run and link
      check, "three removal steps", the banner's credit, "Recorded, not changed" and "Not taken" (Lane 16P-R12A's
      MINOR 5 and NITs 1 and 4, Lane 16P-R12B's MAJOR 2 and NIT 6); the counting ruling's "both" (Lane 16P-R12B's
      NIT 1); two attribution tags (Lane 16P-R12B's NIT 2); sixteen over-long lines (Lane 16P-R12A's NIT 6, Lane
      16P-R12B's NIT 3); a note on round 11's report archive's "(not resumed)" label (Lane 16P-R12A's NIT 5); and both
      round-12 handoffs in h1025's Supersedes line, recipe and Changed list and in the PR body draft's Files (Lane
      16P-R12B's NIT 8);
    - outside the pass: the G5 tool's insertion point found by `ast`, with a self-test case for an import inside a
      string (9 of 9), and round 11's `p06`'s import moved to module level by hand, after which all 83 files carrying
      the tool's marker rebuild exactly (Lane 16P-R12A's MAJOR 1); the SUPERSEDED banners on both round-12 handoffs;
      and round 12's probes and three of the orchestrator's scripts archived.
  - **Recorded, not changed:** Lane 16P-R12B's MAJOR 4 counts 85 files carrying the tool's marker, among them round
    9's `b_p04`. That probe carries its own hand marker instead: the 85 are the 83 rewritten probes, the tool, and
    round 9's `a_p06`, which quotes the marker. Its totals stand. Its NIT 8 has round 11 run "from this step" of h1025;
    it ran from `HANDOFF_2026-10-26_canopy-phase16-round10-next.md`, as the recipe now says.
  - **Not taken:** Lane 16P-R12B's MAJOR 3's "before the push, ask the owner whether to disarm it": the owner has
    answered (leave it armed), and the text records that instead. Its NIT 8's archive of
    `tmp/phase16-round11/make_r12_common_brief.py`, which it asks for only if round 12's record rests on it: it does
    not, since the brief it wrote lands itself.
  - **Unresolved dissent.** Unchanged: F-CANOPY-067's (Phase 13, Lane 13-B), as round 2's record states it.
  - **Round 12 changed owed actions** (the trio's stop and restart, the C1 removals and the G-TMP step), so §4 of the
    consensus procedure requires round 13.""",
    ),
    # ==== Ledger, item 29: where to copy the canopy verify worktrees' logs. Lane 16P-R12B MINOR 6.
    (
        LEDGER,
        """    are stopped. First copy each worktree's ignored `logs/` to a non-temporary directory: it holds the legs' own
    canopy logs since 2026-10-10 (`src/logs` links to `../logs`, which canopy's `.gitignore:14` ignores), and
    `git worktree remove` deletes ignored files (this ledger's `:2638-2639`) (round 10, Lane 16P-R10B). Then remove each""",
        """    are stopped. First copy each worktree's ignored `logs/` to a non-temporary directory (where and how: the parent's
    A9; round 12, Lane 16P-R12B): it holds the legs' own canopy logs since 2026-10-10 (`src/logs` links to `../logs`,
    which canopy's `.gitignore:14` ignores), and `git worktree remove` deletes ignored files (this ledger's
    `:2638-2639`) (round 10, Lane 16P-R10B). Then remove each""",
    ),
    # ==== Ledger, item 29: an over-long line. Lane 16P-R12A NIT 6; Lane 16P-R12B NIT 3.
    (
        LEDGER,
        """    tries `TEMP` and `TMP`, then `/tmp`, `tempfile.py:164-174`, `:197-221`; cascor's forkserver socket, `<TMPDIR>/pymp-XXXXXXXX/sock-` and 12
    hex characters, is `len(TMPDIR) + 32` long and binds only up to 107, so from 76 characters the forkserver cannot
    start and from 80 Python moves it to `/tmp`, `multiprocessing/connection.py:82-83`, `util.py:179-183`): truncating""",
        """    tries `TEMP` and `TMP`, then `/tmp`, `tempfile.py:164-174`, `:197-221`; cascor's forkserver socket,
    `<TMPDIR>/pymp-XXXXXXXX/sock-` and 12 hex characters, is `len(TMPDIR) + 32` long and binds only up to 107, so from
    76 characters the forkserver cannot start and from 80 Python moves it to `/tmp`,
    `multiprocessing/connection.py:82-83`, `util.py:179-183`): truncating""",
    ),
    # ==== Ledger, item 29: the leg restart's log copy after the `down`, and its `up` in the same run directory. Lane
    # 16P-R12A NIT 2; Lane 16P-R12B MINOR 3 and NIT 4.
    (
        LEDGER,
        """    item 35 uses it, serving its worktree, with the commands below run from a juniper-ml checkout's root: first copy
    its 2026-10-10 stdout log, `/tmp/juniper-e2e/canopy-<port>.log`, to the experiment root or a repository's `tmp/`
    (`/tmp` ages it out; the owner's rulings let log copies live in `tmp/`), then its `down` with
    `CANOPY_VERIFY_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10`, which kills by the guard's pid
    and deletes the guard file (the launcher's `:136-154`; an `up` exits 0 as "already up" while the guard's pid lives,
    `:67-70`, and an `up` elsewhere takes the old leg's health answer for its own, `:122-127`); then, with such a
    `TMPDIR`, its `up` in that directory with the 2026-10-10 launch's recorded settings and no others""",
        """    item 35 uses it, serving its worktree, with the commands below run from a juniper-ml checkout's root: first its
    `down` with
    `CANOPY_VERIFY_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10`, which kills by the guard's pid
    and deletes the guard file (the launcher's `:136-154`; an `up` exits 0 as "already up" while the guard's pid lives,
    `:67-70`, and an `up` elsewhere takes the old leg's health answer for its own, `:122-127`); then copy its
    2026-10-10 stdout log, `/tmp/juniper-e2e/canopy-<port>.log`, which the `down` leaves in place and `/tmp` ages out,
    to `$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.2026-10-10-stdout.log` or a
    repository's `tmp/` (the owner's rulings let log copies live there), never as `canopy-<port>.log` in the run
    directory, which the `up` truncates (`:64`, `:113`), and check the copy's size against the source (round 12,
    Lanes 16P-R12A and 16P-R12B); then, with such a `TMPDIR`, its `up` in the same run directory with the 2026-10-10
    launch's recorded settings and no others""",
    ),
    # ==== Ledger, item 29: the demo stop's answer and auth, and the restart's attribution. Lane 16P-R12B NITs 5 and 2.
    (
        LEDGER,
        """    `:111-113`) (round 11, Lane 16P-R11B). Stopping a leg only once its drives are done keeps its log
    under `/tmp` while they run, which needs the owner's leave (O13 asks it) (rounds 9 and 10, Lanes 16P-R9A, 16P-R9B,
    16P-R10A and 16P-R10B).""",
        """    `:111-113`) (round 11, Lane 16P-R11B); it answers `{"status": "stopped"}`, or 409 when the stop is refused
    (canopy's `src/main.py:3794-3812` at `25c5c887`), and, sent without `X-API-Key` as above, succeeds only while the
    leg has no API key configured (`src/security.py:589-591`) (round 12, Lane 16P-R12B). Stopping a leg only once its
    drives are done keeps its log under `/tmp` while they run, which needs the owner's leave (O13 asks it) (rounds 9 to
    11, Lanes 16P-R9A, 16P-R9B, 16P-R10A, 16P-R10B, 16P-R11A and 16P-R11B).""",
    ),
    # ==== Ledger, item 29: an over-long line. Lane 16P-R12A NIT 6; Lane 16P-R12B NIT 3.
    (
        LEDGER,
        """    (`:16`), so send it under a repository's `tmp/` instead (rounds 10 and 11, Lanes 16P-R10A, 16P-R10B and 16P-R11B). While the trio or a
    leg is up, run nothing that kills by pattern or by port, which no guard stops: `util/kill_all_pythons.bash`,
    `util/juniper_worker_kill.bash`,""",
        """    (`:16`), so send it under a repository's `tmp/` instead (rounds 10 and 11, Lanes 16P-R10A, 16P-R10B and
    16P-R11B). While the trio or a leg is up, run nothing that kills by pattern or by port, which no guard stops:
    `util/kill_all_pythons.bash`, `util/juniper_worker_kill.bash`,""",
    ),
    # ==== Ledger, item 29: the trio's stop or restart, by the stack, from the primary checkout, with the trio's guard
    # directory as its run directory; 8211 is not the trio's. Lane 16P-R12B MAJOR 1; Lane 16P-R12A MINOR 3.
    (
        LEDGER,
        """    `util/ad-hoc/e2e_canopy_leg_restart.bash` (it stops the `:8051` listener by default, `:36`, `:50-70`). The one exception
    is the owner's own stop or restart of the trio under O13, and only by `util/isolated_stack.bash --down` and `--up`
    on its default ports, whose port kills reach the trio's ports alone (8051, 8211, 8202 and 8101, `:599-602`), with
    `JUNIPER_E2E_RUN_DIR` a fixed directory of its own under the experiment root, never `e2e-legs-2026-10-10` (`--down`
    deletes `*.pid` there, `:608`); never by `util/kill_all_pythons.bash` (`sudo kill -9` on every `python`, `:4`, the""",
        """    `util/ad-hoc/e2e_canopy_leg_restart.bash` (it stops the `:8051` listener by default, `:36`, `:50-70`). The one
    exception is the owner's own stop or restart of the trio under O13, and only by `util/isolated_stack.bash --down`
    and `--up` on its default ports, whose port kills reach only the stack's four ports, the trio's 8051, 8202 and 8101
    and its optional recurrence leg's 8211, which `--down` stops whatever holds it (`:596-602`; check `ss -ltnpH` for
    `:8211` first, `:556-557`), run from the juniper-ml primary checkout, with
    `JUNIPER_E2E_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-trio-2026-09-22`, the trio's own guard directory,
    never `e2e-legs-2026-10-10`: `--down` kills by port first (`:599-602`), then deletes `data/`, the data venv and
    `*.pid` there (`:607-608`), retiring the trio's three guards, and `--up` builds a new data venv there, starts the
    data service in it with an empty store and writes the new pids under the same names (`:361-380`, `:412`, `:522`),
    so the guards follow the trio (from a worktree under `.claude/worktrees/` the stack takes the wrong ecosystem root,
    `:79-88`, finds no juniper-data, `:368`, and a failed `--up` leaves the trio down, `:572-576`); run `--up` only
    once `ss -ltnH` shows 8051, 8202 and 8101 free, since `--down` signals without waiting (`:538`) and `--up` checks
    no port and takes any listener's health answer for its own (`:231-244`, `:556-560`); `--down` also deletes the
    canopy primary's `src/snapshots/snapshot_*.h5` (`:623`) (round 12, Lanes 16P-R12A and 16P-R12B); never by
    `util/kill_all_pythons.bash` (`sudo kill -9` on every `python`, `:4`, the""",
    ),
    # ==== Ledger, item 29: this worktree's tmp/ inventory, after the siblings' merges. Lane 16P-R12A MINOR 4; NIT 6.
    (
        LEDGER,
        """    `tmp-rule-2360/` and `tmp-rulings-2026-10-26/`, which juniper-ml#2360 and its ten sibling PRs, open on 2026-10-26,
    still use; round 11, Lane 16P-R11B) is no longer used by this or any other work arc and no longer needed for documentation or reference,""",
        """    `tmp-rule-2360/` and `tmp-rulings-2026-10-26/`, which juniper-ml#2360 and its ten sibling PRs, open on 2026-10-26,
    used: the ten merged by 2026-10-28 01:32Z, and #2360 still uses them; rounds 11 and 12, Lanes 16P-R11B and
    16P-R12A) is no longer used by this or any other work arc and no longer needed for documentation or reference,""",
    ),
    # ==== Ledger, item 35: two over-long lines. Lane 16P-R12A NIT 6; Lane 16P-R12B NIT 3.
    (
        LEDGER,
        """      `/var/tmp`, of at most 75 characters (its forkserver's sockets and its data venv's builds follow `TMPDIR`, not the run directory:
      item 29; round 10, Lane 16P-R10B), with ports clear of the trio's and the legs' (8051 to 8053, 8058, 8059, 8101
      and 8202), since `--down` and a failed `--up` kill by port: the pid files the stack writes there (`:380`, `:412`,""",
        """      `/var/tmp`, of at most 75 characters (its forkserver's sockets and its data venv's builds follow `TMPDIR`, not
      the run directory: item 29; round 10, Lane 16P-R10B), with ports clear of the trio's and the legs' (8051 to
      8053, 8058, 8059, 8101 and 8202), since `--down` and a failed `--up` kill by port: the pid files the stack writes
      there (`:380`, `:412`,""",
    ),
    (
        LEDGER,
        """      `/var/tmp`, of at most 75 characters (item 29; a cascor's forkserver and a data venv's builds follow it, a canopy leg's own source
      writes nothing through it) (round 10, Lanes 16P-R10A and 16P-R10B). The service-mode legs `:8052` and `:8053` read the trio's data service,
      whose venv has aged out (item 29): fix before each run whether the drive needs juniper-data. If it does, run it on""",
        """      `/var/tmp`, of at most 75 characters (item 29; a cascor's forkserver and a data venv's builds follow it, a
      canopy leg's own source writes nothing through it) (round 10, Lanes 16P-R10A and 16P-R10B). The service-mode
      legs `:8052` and `:8053` read the trio's data service, whose venv has aged out (item 29): fix before each run
      whether the drive needs juniper-data. If it does, run it on""",
    ),
    # ==== h1025, Supersedes: both round-12 handoffs. Lane 16P-R12B NIT 8; the predecessors' steps.
    (
        H_1025,
        """which both now carry a PORTED banner, and the four round handoffs, `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`,
`HANDOFF_2026-10-25_canopy-phase16-round6-next.md`, `HANDOFF_2026-10-26_canopy-phase16-round8-next.md` and
`HANDOFF_2026-10-26_canopy-phase16-round10-next.md`, which each carry a SUPERSEDED banner.""",
        """which both now carry a PORTED banner, and the six round handoffs, `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`,
`HANDOFF_2026-10-25_canopy-phase16-round6-next.md`, `HANDOFF_2026-10-26_canopy-phase16-round8-next.md`,
`HANDOFF_2026-10-26_canopy-phase16-round10-next.md`, `HANDOFF_2026-10-26_canopy-phase16-round12-next.md` and
`HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md`, which each carry a SUPERSEDED banner.""",
    ),
    # ==== h1025, the G5 totals. Lane 16P-R12B MAJOR 4; Lane 16P-R12A MAJOR 1.
    (
        H_1025,
        """- **Gate G5, decision D12.** It refused 70 archived probes, and six of round 8's and seven of round 9's, which are
  now rewritten to `Path.home()` (one of round 9's by hand) by
  `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`. The tool's rewrites are reversible by its
  `--reverse`, and the hand edit by its marker line; each is recorded.""",
        """- **Gate G5, decision D12.** It refused 70 archived probes, and six of round 8's, seven of round 9's and two of round
  11's, which are now rewritten to `Path.home()` (one of round 9's and one of round 11's by hand) by
  `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`. The tool's rewrites are reversible by its
  `--reverse`, and the two hand edits by their marker lines; each is recorded. Since round 12 the tool places the
  import it adds after the module's last top-level import as `ast` finds it (round 12, Lanes 16P-R12A and 16P-R12B).""",
    ),
    # ==== h1025, the round recipe: rounds 11 and 12, and an over-long line. Lane 16P-R12B NIT 8; Lane 16P-R12A NIT 6.
    (
        H_1025,
        """   `juniper-doc-tools/juniper_doc_tools/cli.py:91`, `:95`; `check_doc_links.py:191`), so the lanes' scratch under `tmp/` fails
   it (rounds 9 and 10, Lanes 16P-R9A, 16P-R9B and 16P-R10A). A round that writes its own round handoff gives it a
   SUPERSEDED banner and names it in this file's Supersedes line and Changed list, the PR body draft's Files, and its
   round's ledger record (rounds 4 and 5 ran from `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`, rounds 6 and 7
   from `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`, round 8 from
   `HANDOFF_2026-10-26_canopy-phase16-round8-next.md`, round 9 from this step, and round 10 from
   `HANDOFF_2026-10-26_canopy-phase16-round10-next.md`) (round 10, Lane 16P-R10B).""",
        """   `juniper-doc-tools/juniper_doc_tools/cli.py:91`, `:95`; `check_doc_links.py:191`), so the lanes' scratch under
   `tmp/` fails it (rounds 9 and 10, Lanes 16P-R9A, 16P-R9B and 16P-R10A). A round that writes its own round handoff
   gives it a SUPERSEDED banner and names it in this file's Supersedes line and Changed list, the PR body draft's
   Files, and its round's ledger record (rounds 4 and 5 ran from `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`,
   rounds 6 and 7 from `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`, round 8 from
   `HANDOFF_2026-10-26_canopy-phase16-round8-next.md`, round 9 from this step, rounds 10 and 11 from
   `HANDOFF_2026-10-26_canopy-phase16-round10-next.md`, and round 12 from
   `HANDOFF_2026-10-26_canopy-phase16-round12-next.md`, its pass from
   `HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md`) (rounds 10 and 12, Lanes 16P-R10B and
   16P-R12B).""",
    ),
    # ==== h1025, the G-TMP step: #2360's state, its armed auto-merge, the owner's choice, its BEHIND hold, and the end
    # of its DIRTY state; the figures its regeneration makes stale. Lane 16P-R12A MINOR 4; Lane 16P-R12B MAJOR 3 and
    # MINOR 1; NIT 6.
    (
        H_1025,
        """     round's pass and probes add more, so recount on the final tree. Read its
     state (`gh pr view 2360 --repo pcalnon/juniper-ml --json state,mergedAt,mergeStateStatus`) before the push, before each
     `update-branch` and before the merge: `main` is strict, so #2360 merging at any point first makes this PR update
     again. If it has not merged, land first (the owner's order, 2026-10-26: #2360 merges last), and tell the owner that #2360
     must regenerate its baseline (`python3 util/tmp_path_literal_check.py --update-baseline`) on a fresh checkout of
     its head once `main`, with these files, has been merged into it (by `update-branch`, or, while GitHub reports
     #2360 DIRTY, as it has since 2026-10-26, by a signed merge of `main` that resolves its conflict, in files this
     branch does not touch), never in a worktree still at an older head, and update its convention doc's §4.6
     figures; else its whole-scope step and baseline test (`tests/test_tmp_path_literal_check.py:503-506`) fail on""",
        """     round's pass and probes add more, so recount on the final tree. Read its state
     (`gh pr view 2360 --repo pcalnon/juniper-ml --json state,mergedAt,mergeStateStatus,autoMergeRequest`) before the
     push, before each `update-branch` and before the merge: `main` is strict, so #2360 merging at any point first
     makes this PR update again. If it has not merged, land first (the owner's order, 2026-10-26, repeated on
     2026-10-27: #2360 merges last). Its auto-merge (squash) has been armed since 2026-10-27 19:19:55Z, and the owner
     chose on 2026-10-27 to leave it armed: it is held only while it is BEHIND, as it has been since juniper-ml#2376
     merged (2026-10-28 01:21:06Z), since `main`'s strict ruleset holds a BEHIND PR. So run no `update-branch` on it
     before this PR has merged; the owner's PR sweeper may, and if #2360 merges first, follow "If it has merged" below
     (round 12, Lanes 16P-R12A and 16P-R12B). Tell the owner that #2360
     must regenerate its baseline (`python3 util/tmp_path_literal_check.py --update-baseline`) on a fresh checkout of
     its head once `main`, with these files, has been merged into it (by `update-branch`; GitHub reported it DIRTY
     from 2026-10-26 until its own merge of `main` at `ff6cc37d`, `96c54b9f`, at 2026-10-27 19:20:49Z, and if it is
     DIRTY again, by such a merge again: `createCommitOnBranch` makes single-parent commits only), never in a worktree
     still at an older head, and update the baseline's figures in its convention doc's §4.6 ("314 files and 452
     lines; 289 … 260 …") and in its CHANGELOG entry ("314 files, 452 lines"); else its whole-scope step and baseline
     test (`tests/test_tmp_path_literal_check.py:503-506`) fail on""",
    ),
    # ==== h1025, the G-TMP step: an over-long line. Lane 16P-R12A NIT 6; Lane 16P-R12B NIT 3.
    (
        H_1025,
        """     head, check that its diff only adds this branch's files (it may also lower entries for files `main` has cleaned, which is
     harmless), push that one file as a further signed commit, and add it""",
        """     head, check that its diff only adds this branch's files (it may also lower entries for files `main` has cleaned,
     which is harmless), push that one file as a further signed commit, and add it""",
    ),
    # ==== h1025, the message to turing: h1021's copy-first step for turing's trees, and where turing can read the
    # rulings. Lane 16P-R12A MINOR 2; Lane 16P-R12B NIT 7; NIT 6.
    (
        H_1025,
        """       `sequential-coalescing-boot` with `git worktree remove` alone, only after copying any work-arc file in its ignored
       `tmp/` or `logs/` to a non-temporary directory, and keeps its branch until O2; the owner's 2026-10-26 `tmp/`
       rulings (retention, and counting scripts that exclude `tmp/` or search only it) are in the Linux host's
       `Juniper/AGENTS.md`, which turing cannot see; the parent's""",
        """       `sequential-coalescing-boot` with `git worktree remove` alone, only after copying any work-arc file in its
       ignored `tmp/` or `logs/` to a non-temporary directory, and keeps its branch until O2, and removes the trees
       `…/trees/juniper-canopy-item34`, `-f065`, `-f069` and `-f028` only after copying each one's `logs/` to a
       non-temporary directory, unless Phase 17's evidence already holds what it needs; the owner's 2026-10-26 `tmp/`
       rulings (retention, and counting scripts that exclude `tmp/` or search only it) are in the Linux host's
       `Juniper/AGENTS.md`, which turing cannot see, and in §1 of juniper-ml#2360's
       `notes/JUNIPER_2026-10-26_JUNIPER-ECOSYSTEM_REPO-TMP-DIRECTORY-CONVENTION.md`, which it can read on GitHub
       (round 12, Lanes 16P-R12A and 16P-R12B); the parent's""",
    ),
    # ==== h1025, after `wait_for_checks.py`: a red duplicati test is `main`'s, fixed by #2376. Lane 16P-R12B MINOR 2;
    # Lane 16P-R12A MINOR 4.
    (
        H_1025,
        """   - Then run `python3 util/wait_for_checks.py --pr N`; list the unresolved review threads, since a CodeQL thread
     blocks the merge""",
        """   - Then run `python3 util/wait_for_checks.py --pr N`. If Regression Tests fail only in
     `tests/test_duplicati_scheduled_backup.py`, on "… is tmpfs (RAM-backed)", the run's tree predates juniper-ml#2376
     (`efab1e08`, 2026-10-28), which fixed that fixture after `main` had failed on it from `ff6cc37d` on the runner
     image ubuntu-26.04 `20261012.163.1`: bring the PR up to date, and change neither the test nor the script here
     (round 12, Lanes 16P-R12A and 16P-R12B). List the unresolved review threads, since a CodeQL thread
     blocks the merge""",
    ),
    # ==== h1025, item 29: where to copy the verify worktrees' logs. Lane 16P-R12B MINOR 6.
    (
        H_1025,
        """     worktree remove` deletes it, so copy it to a non-temporary directory first (the ledger's own rule, its
     `:2638-2639`; round 10, Lane 16P-R10B). Remove each with""",
        """     worktree remove` deletes it, so copy it to a non-temporary directory first (where and how: the parent's A9; the
     ledger's own rule, its `:2638-2639`; rounds 10 and 12, Lanes 16P-R10B and 16P-R12B). Remove each with""",
    ),
    # ==== h1025, item 29: `agile-napping-popcorn` needs `--force`; where to copy. Lane 16P-R12A NIT 3; Lane 16P-R12B
    # MINORs 5 and 6.
    (
        H_1025,
        """     merged and any work-arc file in its ignored `tmp/` or `logs/` is copied to a non-temporary directory (the owner's
     ruling of 2026-10-26; `git worktree remove` refuses a tree with staged changes unless forced) (round 11, Lane
     16P-R11B), with `git worktree remove`, from the main checkout by a session started there, or by the owner (its""",
        """     merged and any work-arc file in its ignored `tmp/` or `logs/` is copied to a non-temporary directory (where and
     how: the parent's A9; the owner's ruling of 2026-10-26) (round 11, Lane 16P-R11B), with
     `git worktree remove --force` (without it the command refuses the staged tree; it also deletes the untracked and
     ignored files, hence the copy first; the tree is not locked, so one `--force` suffices) (round 12, Lanes
     16P-R12A and 16P-R12B), from the main checkout by a session started there, or by the owner (its""",
    ),
    # ==== h1025, item 29: this worktree's tmp/ inventory, as the ledger's. Lane 16P-R12A MINOR 1; Lane 16P-R12B
    # MINOR 4.
    (
        H_1025,
        """   - **This worktree,** after the merge, and only once each file under its gitignored `tmp/` (each round's lane
     scratch, `blobs/`, `r<N>_archive_{dryrun,run}.txt` and `r<N>_precommit.txt` from round 8 on, which the rounds'
     records, briefs and archived probes cite or read) is no longer used by this or any other work arc and no longer""",
        """   - **This worktree,** after the merge, and only once each file under its gitignored `tmp/` (from round 8 on: each
     round's lane scratch, `blobs/`, archive-run, pre-commit, link-check, pass-diff and path-list outputs, and the
     orchestrator's own scratch, which the rounds' records, briefs and archived probes cite or read, the archiver
     copying `.py` probes only; and the `/tmp` directive's `ceiling-test/`, `tmp-rule-2360/` and
     `tmp-rulings-2026-10-26/`, which juniper-ml#2360 and its ten sibling PRs, open on 2026-10-26, used: the ten
     merged by 2026-10-28 01:32Z, and #2360 still uses them; rounds 11 and 12, Lanes 16P-R11B, 16P-R12A and 16P-R12B)
     is no longer used by this or any other work arc and no longer""",
    ),
    # ==== h1025, item 29: the leg restart's log copy after the `down`; the `up` in the same run directory. Lane
    # 16P-R12A NIT 2; Lane 16P-R12B MINOR 3 and NIT 4; NIT 6.
    (
        H_1025,
        """     worktree, with the commands below run from a juniper-ml checkout's root: first copy its 2026-10-10 stdout log,
     `/tmp/juniper-e2e/canopy-<port>.log`, to the experiment root or a repository's `tmp/` (`/tmp` ages it out), then its
     `down` with
     `CANOPY_VERIFY_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10 bash util/ad-hoc/2026-09-04_canopy_verify_instance.bash down <port>`,
     which kills by that pid, never by port, and deletes the guard file (`:136-154`; an `up` exits 0 as "already up"
     while the guard's pid lives, `:67-70`, and an `up` elsewhere takes the old leg's health answer for its own,
     `:122-127`); then, with `TMPDIR` an existing directory it can write, outside `/tmp` and `/var/tmp`, of at most 75 characters
     (item 29's ledger text gives why), its `up` in that directory with the 2026-10-10 launch's recorded settings and no others
     (`reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md:21-26`):""",
        """     worktree, with the commands below run from a juniper-ml checkout's root: first its `down` with
     `CANOPY_VERIFY_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10 bash util/ad-hoc/2026-09-04_canopy_verify_instance.bash down <port>`,
     which kills by that pid, never by port, and deletes the guard file (`:136-154`; an `up` exits 0 as "already up"
     while the guard's pid lives, `:67-70`, and an `up` elsewhere takes the old leg's health answer for its own,
     `:122-127`); then copy its 2026-10-10 stdout log, `/tmp/juniper-e2e/canopy-<port>.log`, which the `down` leaves
     in place and `/tmp` ages out, to
     `$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.2026-10-10-stdout.log` or a
     repository's `tmp/`, never as `canopy-<port>.log` in the run directory, which the `up` truncates (`:64`, `:113`),
     and check the copy's size against the source (round 12, Lanes 16P-R12A and 16P-R12B); then, with `TMPDIR` an
     existing directory it can write, outside `/tmp` and `/var/tmp`, of at most 75 characters (item 29's ledger text
     gives why), its `up` in the same run directory with the 2026-10-10 launch's recorded settings and no others
     (`reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md:21-26`):""",
    ),
    # ==== h1025, item 29: the demo stop's answer and auth. Lane 16P-R12B NIT 5.
    (
        H_1025,
        """     `:111-113`). A restarted leg is a new process (item 35). Stopping a leg""",
        """     `:111-113`); it answers `{"status": "stopped"}`, or 409 when the stop is refused (canopy's `src/main.py:3794-3812`
     at `25c5c887`), and, sent without `X-API-Key` as above, succeeds only while the leg has no API key configured
     (`src/security.py:589-591`) (round 12, Lane 16P-R12B). A restarted leg is a new process (item 35). Stopping a leg""",
    ),
    # ==== h1025, item 29: the leg restart's attribution. Lane 16P-R12B NIT 2.
    (
        H_1025,
        """     it). After a stop, check `ss -ltnH` (rounds 4 to 10, Lanes 16P-R4B, 16P-R5A, 16P-R5B, 16P-R7B, 16P-R8A, 16P-R8B,
     16P-R9A, 16P-R9B, 16P-R10A and 16P-R10B).""",
        """     it). After a stop, check `ss -ltnH` (rounds 4 to 11, Lanes 16P-R4B, 16P-R5A, 16P-R5B, 16P-R7B, 16P-R8A, 16P-R8B,
     16P-R9A, 16P-R9B, 16P-R10A, 16P-R10B, 16P-R11A and 16P-R11B).""",
    ),
    # ==== h1025, item 29: the trio's stop or restart, as the ledger's. Lane 16P-R12B MAJOR 1; Lane 16P-R12A MINOR 3.
    (
        H_1025,
        """     `util/isolated_stack.bash --down` and `--up` on its default ports, whose port kills reach the trio's ports alone
     (8051, 8211, 8202 and 8101, `:599-602`), with `JUNIPER_E2E_RUN_DIR` a fixed directory of its own under the
     experiment root, never `e2e-legs-2026-10-10` (`--down` deletes `*.pid` there, `:608`); never by""",
        """     `util/isolated_stack.bash --down` and `--up` on its default ports, whose port kills reach only the stack's four
     ports, the trio's 8051, 8202 and 8101 and its optional recurrence leg's 8211, which `--down` stops whatever holds
     it (`:596-602`; check `ss -ltnpH` for `:8211` first, `:556-557`), run from the juniper-ml primary checkout, with
     `JUNIPER_E2E_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-trio-2026-09-22`, the trio's own guard
     directory, never `e2e-legs-2026-10-10`: `--down` kills by port first (`:599-602`), then deletes `data/`, the data
     venv and `*.pid` there (`:607-608`), retiring the trio's three guards, and `--up` builds a new data venv there,
     starts the data service in it with an empty store and writes the new pids under the same names (`:361-380`,
     `:412`, `:522`), so the guards follow the trio (from a worktree under `.claude/worktrees/` the stack takes the
     wrong ecosystem root, `:79-88`, finds no juniper-data, `:368`, and a failed `--up` leaves the trio down,
     `:572-576`); run `--up` only once `ss -ltnH` shows 8051, 8202 and 8101 free, since `--down` signals without
     waiting (`:538`) and `--up` checks no port and takes any listener's health answer for its own (`:231-244`,
     `:556-560`); `--down` also deletes the canopy primary's `src/snapshots/snapshot_*.h5` (`:623`) (round 12, Lanes
     16P-R12A and 16P-R12B); never by""",
    ),
    # ==== h1025, item 35: an over-long line. Lane 16P-R12A NIT 6; Lane 16P-R12B NIT 3.
    (
        H_1025,
        """     outside `/tmp` and `/var/tmp`, of at most 75 characters (item 29; a cascor's forkserver and a data venv's builds follow it) (rounds 7,
     8 and 10, Lanes 16P-R7B, 16P-R8A, 16P-R8B and 16P-R10B).""",
        """     outside `/tmp` and `/var/tmp`, of at most 75 characters (item 29; a cascor's forkserver and a data venv's builds
     follow it) (rounds 7, 8 and 10, Lanes 16P-R7B, 16P-R8A, 16P-R8B and 16P-R10B).""",
    ),
    # ==== h1025, the verification block: the guards after an owner's stop of the trio. Lane 16P-R12B MAJOR 1.
    (
        H_1025,
        """e2e-legs-2026-10-10/*.pid   # 7 guards, each its port's listener""",
        """e2e-legs-2026-10-10/*.pid   # 7 guards, each its port's listener (4 after an owner's stop of the trio)""",
    ),
    # ==== h1025, Changed: both round-12 handoffs. Lane 16P-R12B NIT 8.
    (
        H_1025,
        """    `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`, `HANDOFF_2026-10-26_canopy-phase16-round8-next.md` and
    `HANDOFF_2026-10-26_canopy-phase16-round10-next.md` (new; each SUPERSEDED by this file);""",
        """    `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`, `HANDOFF_2026-10-26_canopy-phase16-round8-next.md`,
    `HANDOFF_2026-10-26_canopy-phase16-round10-next.md`, `HANDOFF_2026-10-26_canopy-phase16-round12-next.md` and
    `HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md` (new; each SUPERSEDED by this file);""",
    ),
    # ==== The parent's A9: where to copy, and how to check the copy. Lane 16P-R12B MINOR 6.
    (
        H_PARENT,
        """**A9 (cleanup, gated on A6).** First copy each worktree's ignored `logs/` and every work-arc file in its ignored `tmp/` to a
non-temporary directory: `git worktree remove` deletes ignored files (the ledger's `:2638-2639`; the owner's ruling of 2026-10-26), a canopy""",
        """**A9 (cleanup, gated on A6).** First copy each worktree's ignored `logs/` and every work-arc file in its ignored `tmp/` to a
non-temporary directory, such as `~/Development/python/Juniper/backups/worktree-harvest-<YYYY-MM-DD>-<worktree>/`, as § Lane C's W5
cleanup did, and check each copy before the removal (`diff -rq <source> <copy>` prints nothing) (round 12 of Phase 16's review):
`git worktree remove` deletes ignored files (the ledger's `:2638-2639`; the owner's ruling of 2026-10-26), a canopy""",
    ),
    # ==== The parent's C1: copy first, then `--force`. Lane 16P-R12A MAJOR 2; Lane 16P-R12B MAJOR 2.
    (
        H_PARENT,
        """  `util/ad-hoc/2026-09-02_worktree_inuse_probe.py`; `--force` needed (dirty with untracked copies of merged content; also deletes caches and
  jazzy's three near-empty `logs/*.log`). Commands in § Verification. A9's juniper-ml worktrees join after A6.""",
        """  `util/ad-hoc/2026-09-02_worktree_inuse_probe.py`; `--force` needed (dirty with untracked copies of merged content); it also deletes every
  ignored file, caches and jazzy's three near-empty `logs/*.log` among them, so first copy each worktree's ignored `logs/` and every
  work-arc file in its ignored `tmp/` to a non-temporary directory, and check the copies, as A9 says (round 12 of Phase 16's review).
  Commands in § Verification. A9's juniper-ml worktrees join after A6, under A9's copy-first step.""",
    ),
    # ==== The parent's O13: the stack's four ports, the trio's guard directory as the run directory, `--up` once the
    # ports are free. Lane 16P-R12B MAJOR 1; Lane 16P-R12A MINOR 3.
    (
        H_PARENT,
        """the trio under this question by the stack's `--down` and `--up` on its default ports alone, which kill only on the trio's ports
(`util/isolated_stack.bash:599-602`), with a run directory of its own under the experiment root, never `e2e-legs-2026-10-10` (rounds 5
to 11 of Phase 16's review). O14 X8 release (C3).""",
        """the trio under this question by the stack's `--down` and `--up` on its default ports alone, which kill only on the stack's four ports,
the trio's and `:8211` (`util/isolated_stack.bash:596-602`; check `ss -ltnpH` for `:8211` first), run from the juniper-ml primary
checkout with `JUNIPER_E2E_RUN_DIR` the trio's guard directory `~/.local/state/juniper-experiments/e2e-trio-2026-09-22`, never
`e2e-legs-2026-10-10` (its `--down` then retires the trio's three guards after its port kills, and its `--up` writes the new pids under
their names, `:607-608`, `:380`, `:412`, `:522`), and `--up` only once `ss -ltnH` shows the trio's ports free (`--down` does not wait,
`:538`) (rounds 5 to 12 of Phase 16's review). O14 X8 release (C3).""",
    ),
    # ==== The parent's § Verification: C1's commands, copy first. Lane 16P-R12A MAJOR 2; Lane 16P-R12B MAJOR 2.
    (
        H_PARENT,
        """# C1, owner-run only:""",
        """# C1, owner-run only, after copying each worktree's ignored logs/ and every work-arc file in its ignored tmp/ out and checking the copies (A9):""",
    ),
    # ==== h1021's item 9: where to copy. Lane 16P-R12B MINOR 6; Lane 16P-R12B NIT 3 (an over-long line).
    (
        H_1021,
        """   logs; canopy's tracked `src/logs` links to `../logs`) is copied to a non-temporary directory, unless Phase 17's evidence
   already holds what it needs (Phase 16's ledger, its `:2638-2639`; round 11). Keep `-main-e30010c9` until item 27""",
        """   logs; canopy's tracked `src/logs` links to `../logs`) is copied to a non-temporary directory (where and how: the
   parent's A9), unless Phase 17's evidence already holds what it needs (Phase 16's ledger, its `:2638-2639`; rounds
   11 and 12). Keep `-main-e30010c9` until item 27""",
    ),
    (
        H_1021,
        """   non-temporary directory (the owner's ruling of 2026-10-26; Phase 16's round 10), never through""",
        """   non-temporary directory (where and how: the parent's A9; the owner's ruling of 2026-10-26; Phase 16's rounds 10
   and 12), never through""",
    ),
    # ==== The round-10 handoff's banner: the counting ruling's "both". Lane 16P-R12B NIT 1.
    (
        H_R10,
        """> `tmp/` excluded, or `tmp/` alone, both only for a stated edge case, which replaced "grep/find counts include
> `tmp/`". The others stand, except its O13 question and its worktree-removal condition, which the parent's O13 and
> the ledger's item 29 supersede (round 11, Lanes 16P-R11A and 16P-R11B).""",
        """> `tmp/` excluded, or `tmp/` alone, or, only for a stated edge case that needs both, both, which replaced
> "grep/find counts include `tmp/`". The others stand, except its O13 question and its worktree-removal condition,
> which the parent's O13 and the ledger's item 29 supersede (rounds 11 and 12, Lanes 16P-R11A, 16P-R11B and
> 16P-R12B).""",
    ),
    # ==== The PR body draft: the trio's stop or restart. Lane 16P-R12B MAJOR 1; Lane 16P-R12A MINOR 3.
    (
        PR_DRAFT,
        """  except the owner's stop or restart of the trio through the stack's own `--down` and `--up` on its default ports, which reach only the trio's ports (O13).""",
        """  except the owner's stop or restart of the trio through the stack's own `--down` and `--up` on its default ports, which reach only the stack's four ports, the trio's and `:8211`, run from the juniper-ml primary checkout with the trio's own guard directory as the run directory, never the legs', and `--up` only once the trio's ports are free (O13).""",
    ),
    # ==== The PR body draft: both round-12 handoffs. Lane 16P-R12B NIT 8.
    (
        PR_DRAFT,
        """`HANDOFF_2026-10-26_canopy-phase16-round8-next.md` and `HANDOFF_2026-10-26_canopy-phase16-round10-next.md` (new; each SUPERSEDED by it);""",
        """`HANDOFF_2026-10-26_canopy-phase16-round8-next.md`, `HANDOFF_2026-10-26_canopy-phase16-round10-next.md`, `HANDOFF_2026-10-26_canopy-phase16-round12-next.md` and `HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md` (new; each SUPERSEDED by it);""",
    ),
    # ==== The PR body draft: the G5 totals. Lane 16P-R12B MAJOR 4; Lane 16P-R12A MAJOR 1.
    (
        PR_DRAFT,
        """its G5 rewrite (83 probes: 70 of 2026-10-10 and 13 of rounds 8 and 9; the tool's 82 reversible by its `--reverse`, the one by hand by its marker line)""",
        """its G5 rewrite (85 probes: 70 of 2026-10-10, 13 of rounds 8 and 9 and 2 of round 11; the tool's 83 reversible by its `--reverse`, the two by hand by their marker lines; since round 12 it places the import it adds by `ast`)""",
    ),
    # ==== The probe-archive record: round 11's `p06`, as archived and as fixed. Lane 16P-R12A MAJOR 1.
    (
        ARCHIVE_RUNS,
        """  `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py` (1 assignment, with its marker line); and `p13`, whose""",
        """  `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py` (1 assignment, with its marker line, and its
  `from pathlib import Path`, which it placed inside the probe's `CHILD` string after that string's own import, so the
  probe as archived raised `NameError` at its `:22`; round 12 moved that line to module level by hand, after `:20`,
  and `--reverse` still restores the archived text: Lane 16P-R12A's MAJOR 1); and `p13`, whose""",
    ),
    # ==== The probe-archive record: round 12's run, and the orchestrator's three scripts. The handoffs' step 2.
    (
        ARCHIVE_RUNS,
        """  `af_unix_bound.py`, by hand (a form the fixer refuses), with a header line that also notes that its docstring's "76
  characters" should read 80.""",
        """  `af_unix_bound.py`, by hand (a form the fixer refuses), with a header line that also notes that its docstring's "76
  characters" should read 80.

## Round 12 (archived 2026-10-27)

- **Lanes:** `a` = Lane 16P-R12A, `b` = Lane 16P-R12B.
- **Blob listings:** round 11's, and juniper-ml `4dcd0cd7`.
- **Excludes:**
  - lane `a`: `replay/*`, `want/*`, `orig6a/*`, `src/*`, `tars/*`, `full6a/*`, `full4d/*`, `arch_all/*`, `tools/*`,
    `dl2360/*`, `canary/*` (a deliberate prescreen control), `fix/*`, its copy `pass_r11.py`, and its root `*.txt` and
    `*.md`;
  - lane `b`: `freeze/*`, `canopy/*`, `gh/*`, and its root `*.txt`.
- **Printed:** `TOTAL archive=27 left-out-copies=0 excluded=5991 refused=0`, as its dry run had.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 5,991 excluded, 5,990
  are copies the listings recognise, and 1 is lane `a`'s canary, `canary/canary_prescreen.py`, written to trip the
  prescreen on purpose.
- **Fixed:** no predicted alert.
- **G5:** no probe holds a home-directory literal (0 lines in 30 files, the orchestrator's three below included).
- **G-TMP:** 4 lines in 3 of the 30 files, by #2360's checker at its head `96c54b9f`: lane `b`'s `p06` (`:6`, its
  docstring, and `:19`, its regex text) and the orchestrator's `open_siblings.py` and `watch_siblings.py` (`:4`, each
  one's docstring).
- **Markers:** no probe holds a whole `detect-private-key` marker, and the email and secret scan finds nothing in
  the 30.
- **The orchestrator's own scripts:** three of its four `.py` scripts in `tmp/phase16-round12/`, `open_siblings.py`,
  `pytest92_exposure.py` and `watch_siblings.py`, archived by the same wrapper as round 12's lane `o`, as
  `util/ad-hoc/2026-10-27_phase16_r12_o_*.py`, from a scratch directory of their own, `tmp/phase16-round12/o/` (its
  `blobs` a link to round 12's), so that the lanes' `r12_archive_{dryrun,run}.txt` stand; its outputs are
  `o/r12_archive_{dryrun,run}.txt`. It printed `TOTAL archive=3 left-out-copies=0 excluded=6032 refused=0`, leaving
  out the lanes' directories, `dup_fix/*` and `worker_fix/*` (the sources of juniper-ml#2376 and
  juniper-cascor-worker#219, both merged), `slacker1_head/*` (slacker#1's head, extracted to re-run its tests), `o/*`,
  `orch/*`, `blobs/*` and `memory_index_update.py`. That fourth script is not archived: it edits the auto-memory
  index outside the repository, measures nothing, and no record rests on it. A first run, under a label that held the
  temp directory's path, gave each of the three a G-TMP line in its header; the three were deleted and archived again
  under the label they carry.
- **Not archived:** `tmp/phase16-round11/make_r12_common_brief.py` (Lane 16P-R12B's NIT 8): it wrote round 12's
  common brief, which lands itself and was edited by hand at launch, so no record rests on the script.
- **Round 11's `p06`**, fixed by hand in round 12 (Lane 16P-R12A's MAJOR 1): its `from pathlib import Path`, which
  the G5 tool had put inside its `CHILD` string (`:44`), now stands after `import sys` (`:21`), and `--reverse` still
  gives the archived text. The tool now finds its insertion point with `ast`, and all 83 files carrying its marker
  rebuild exactly (`rewrite(reverse(f)) == f`, by `tmp/phase16-round12/orch/g5_ast_rebuild_check.py`).""",
    ),
    # ==== Round 11's report archive: the extractor's "(not resumed)". Lane 16P-R12A NIT 5.
    (
        R11_REPORTS,
        """Briefs: reports/e2e-canopy-2026-09-02/drafts/lane16PR11_common_brief.md and lane16PR11{A,B}_phase16_port_brief.md.""",
        """Briefs: reports/e2e-canopy-2026-09-02/drafts/lane16PR11_common_brief.md and lane16PR11{A,B}_phase16_port_brief.md.

Each lane header's "(not resumed)" is the extractor's label for a transcript that holds no later round's brief (util/ad-hoc/2026-09-23_archive_consensus_reports_by_round.py:153), not a statement that the lane was never resumed (added in round 12, Lane 16P-R12A's NIT 5).""",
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
