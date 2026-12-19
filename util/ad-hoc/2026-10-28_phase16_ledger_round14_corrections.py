#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-28
# Status      : ad-hoc — one review round's correction pass; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Round 14's corrections to the canopy E2E ledger's Phase 16 (the port), replayable from the frozen commit ``c5bb0300``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it (round 14's
reports: ``reports/e2e-canopy-2026-09-02/consensus/2026-10-28_validator_reports_phase16_port_round14.md``). Every
figure, quote and source line was re-derived by the orchestrator before use:
- #2360: OPEN, DIRTY and CONFLICTING at head ``96c54b9f``, its squash auto-merge armed since 2026-10-27 19:19:55Z, its
  stored commit body saying "G-TMP whole scope PASS (2656 files, 452 lines)"; ``git merge-tree --write-tree
  --name-only 96c54b9f 9b1f4db7`` conflicting in the same three files; ``main``'s ruleset (strict) requiring 17
  contexts, among them the three Pre-commit jobs, whose whole-scope G-TMP step is ``ci.yml:169-175`` at ``96c54b9f``,
  and not "Verify AGENTS.md Last Updated", which fails on #2360 (check run 122415563626); the baseline's figures in
  its convention doc's §4.6 (``:159-160``), its CHANGELOG entry (``:18``) and ``docs/REFERENCE.md:3905``;
- #2360's convention doc §10 (``:319-321`` at ``96c54b9f``) and its PR body (``:62``, ``:69``, ``:74``), which keep the
  14 undated canopy E2E drivers and the docs that give their defaults until the stack's next relaunch; 34
  ``util/ad-hoc/`` scripts at ``c77b7be5`` naming the E2E run directory beside a system temp root, 14 undated
  ``e2e_*`` and 20 dated (``tmp/phase16-round14/orch/r14_e2e_default_census.py``); ``docs/REFERENCE.md:2148`` and
  ``:2268-2269``, unchanged from ``c77b7be5`` to ``9b1f4db7``;
- cascor 2857489's two children, 2904570 and 2904571, holding ``/tmp/juniper-e2e/logs/juniper-cascor.log`` on fds 1
  and 2 (``readlink``); the stack's ``stop_port`` signalling without waiting (``:538``), ``RECURRENCE_PORT`` (``:105``)
  and ``--down`` stopping it (``:600``), its pre-check only under ``--with-recurrence`` (``:556-560``);
- ``tmp.mount``'s ``Options=`` with ``strictatime``, and ``tmpfiles.d(5)``'s age-by default ``abcmABM``;
- the leg launcher at ``f694a450``: its ``.sha`` (``:110``), its stdout redirect to the log (``:113``) and its ``down``
  killing the guard's pid (``:143-154``); the reaper reading only ``*.pid`` (``:103``);
- canopy ``c7846b4e``'s ``src/frontend/dashboard_manager.py:6684``, ``:6695``, ``:6912`` and ``:7010``, and
  F-CANOPY-019's own "Nothing before the click warns that the staged change is about to be dropped"; canopy ``main``
  ``86e831f8`` (canopy#770, 2026-10-28 20:56:50Z), three commits past ``3f0fb949``, none touching ``src/``;
- the stack's lines mapped to #2360's head by difflib: ``:105`` → ``:112`` and ``:213-224`` → ``:227-238``;
- round 13's ``r13_precommit.txt:21`` (the link check "Skipped"), ``r13_linkcheck.txt`` (1,675 files) and
  ``r13_pr_paths.txt`` (799 paths); round 12's reports, Lane 16P-R12A's MINOR 2 on h1025's message to turing.

Not part of this pass: the G5 tool's fourth refusal, Lane 16P-R14A's tested patch, with one more self-test case (18 of
18), and its docstring and one message (Lane 16P-R14A's MINOR 2 and NIT 2), after which all 83 files carrying its
marker still rebuild exactly; the SUPERSEDED banner on ``HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md``,
new to the tree; round 14's 28 archived lane probes and the orchestrator's five scripts; this pass; and round 14's
report archive and briefs. Run from the juniper-ml worktree root on a tree whose files equal ``c5bb0300``'s:

    python3 util/ad-hoc/2026-10-28_phase16_ledger_round14_corrections.py [--check]

``--check`` reports whether every substitution matches once, in order, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
H_1025 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"
H_PARENT = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md"
PR_DRAFT = "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md"
ARCHIVE_RUNS = "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md"

R14_RECORD = """- **Round 14** (2026-10-28): two lanes on the frozen local commit `c5bb0300`, briefed on round 13's pass and what came
  with it, and on what had happened since that freeze, as observed at launch (20:57Z): juniper-ml#2360 still DIRTY,
  conflicting with `main` in the same three files, its auto-merge armed; `main` at `9b1f4db7` after three Dependabot
  bumps of workflow actions (#2356, #2355 and #2357), sharing none of the branch's 799 paths; and canopy `main` at
  `987ce3c1` (`reports/e2e-canopy-2026-09-02/drafts/lane16PR14_common_brief.md` and
  `lane16PR14{A,B}_phase16_port_brief.md`). Neither lane was resumed. The reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-28_validator_reports_phase16_port_round14.md`. The round ran from
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md`, now
  SUPERSEDED by h1025.
  - **Lane 16P-R14A** (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals
    and the archive of round 12's rebuild check): SOUND-WITH-FIXES, one MAJOR, four MINORs and three NITs. Round
    13's pass replays byte for byte, its figures re-derive, all 83 files carrying the G5 tool's marker rebuild
    exactly, and round 13's 33 archived files rebuild from their sources.
  - **Lane 16P-R14B** (adversarial on round 13's changes: the G-TMP step's signed path through a DIRTY #2360, the log
    copies, the trio's run directory per command and 8211, canopy#776): SOUND-WITH-FIXES, three MAJORs, seven
    MINORs and six NITs. The three-commit path through #2360 holds against `main` at `9b1f4db7`: it keeps both
    sides' suites, `main`'s Dependabot pins and `AGENTS.md`'s 228.
  - Their own probes are archived as `util/ad-hoc/2026-10-28_phase16_r14_{a,b}_*.py` (28 files: 21 and 7), and the
    orchestrator's five scripts as `…_r14_o_*.py`, with 4 predicted CodeQL alerts in 3 files fixed, no
    home-directory literal, and 8 G-TMP lines in 3 files, each a search string or docstring naming the E2E run
    directory. Lane `a`'s tested fix of the G5 tool, a deliberate control, is left out. Its pre-commit run, over the
    PR's 838 paths, skipped the link check (`SKIP=juniper-check-doc-links`), and the hook's checker with its
    arguments and `--exclude tmp` passed on 1,680 files.
  - **Since the launch** (read by the orchestrator, 2026-10-28): canopy `main` had moved to `86e831f8` at 20:56:50Z
    (canopy#770, a CI floor), after the orchestrator read it and before the launch time the brief gives; and
    `main`'s CI/CD Pipeline passed on `9b1f4db7`.
  - **What round 14 changed** (`util/ad-hoc/2026-10-28_phase16_ledger_round14_corrections.py`; each re-derived by the
    orchestrator before it was applied):
    - the G-TMP step: #2360's armed auto-merge lands the first head whose required checks pass, so its regenerated
      baseline goes last, after its figures in the convention doc's §4.6, `docs/REFERENCE.md` and its CHANGELOG and
      its `AGENTS.md` **Last Updated**, and the owner is asked whether to re-arm it with the new figures (Lane
      16P-R14B's MAJOR 1); the canopy E2E drivers' defaults, which #2360 keeps on purpose (its §10 and PR body), owed
      nowhere, and counted in full (Lane 16P-R14A's MAJOR 1, Lane 16P-R14B's MAJOR 2); a local merge commit unsigned
      because signing needs the owner's key (Lane 16P-R14A's NIT 3);
    - the trio's logs copied only once the old pids and cascor's two children have exited, in item 29, h1025 and O13
      (Lane 16P-R14B's MAJOR 3); "the recurrence port aside" (its MINOR 2); the guard-directory rule's two exceptions
      (its MINOR 3);
    - the legs' logs: `/tmp`'s ageing by a file's latest read, write or change, which the copy's own read restarts
      (its MINOR 5); a restarted leg's own log copied to a dated name of its own, or from `/proc/<pid>/fd/1` if gone
      (its MINOR 6); the launcher's `.sha` beside each guard (its NIT 3); the primary checkout's `tmp/` (its NIT 4);
    - canopy#776 worded alike in h1025's step 6, item 37, O18 and the PR body draft (its MINOR 4); canopy `main`'s head
      in h1025 (Lane 16P-R14A's MINOR 4, Lane 16P-R14B's MINOR 7);
    - the line pin's `:105` and `:213-224` (Lane 16P-R14A's MINOR 1); round 13's record: its pre-commit run and link
      check (its MINOR 3), and the data service's log credited to the orchestrator (Lane 16P-R14B's NIT 2); round
      11's record: Lane 16P-R12A's MINOR 2 (Lane 16P-R14A's NIT 1); the archive record's round-13 G5 refusal, bounded
      (Lane 16P-R14A's MINOR 2); the round-14 handoff in h1025's Supersedes line, recipe and Changed list and in the
      PR body draft's Files;
    - outside the pass: the G5 tool also refuses a module-level use of `Path` before the module's own
      `from pathlib import Path` (Lane 16P-R14A's MINOR 2, its tested patch), and its docstring and one message say
      its checks are wider than the failures they guard (its NIT 2); its self-test passes 18 of 18, and all 83 files
      carrying its marker still rebuild exactly; the round-14 handoff, bannered; round 14's probes and the
      orchestrator's scripts archived.
  - **Round 13's findings, as round 14 found them taken:** Lane 16P-R13B's MAJOR 1 in part (the third commit's
    baseline and the **Last Updated** date left out) and its MINOR 2 in part ("the recurrence port aside" left out)
    (Lane 16P-R14B's MINOR 1); its MINOR 7 wrongly, since #2360's §10 already keeps those defaults on purpose, and
    round 13 counted run-directory defaults only (Lane 16P-R14A's MAJOR 1, Lane 16P-R14B's MAJOR 2).
  - **Recorded, not changed:** Lane 16P-R14B's NIT 1: the PR body draft's trio clause summarises, and item 29 and O13
    carry the procedure in full. Its NITs 5 and 6 are on the round-14 handoff, which is SUPERSEDED: the commit that
    first lets #2360's checks pass lets its armed auto-merge land it, so the merge approval covers that commit, and
    `main` is `9b1f4db7`.
  - **Not taken:** none.
  - **Unresolved dissent.** Unchanged: F-CANOPY-067's (Phase 13, Lane 13-B), as round 2's record states it.
  - **Round 14 changed owed actions** (#2360's order of commits, the drivers' defaults and the trio's log copies), so
    §4 of the consensus procedure requires round 15.
"""

SUBS = [
    # ==== Ledger, round 11's record: Lane 16P-R12A's MINOR 2 named beside Lane 16P-R12B's NIT 7. Lane 16P-R14A NIT 1.
    (
        LEDGER,
        """    MINOR 2, h1025's message to turing, left incomplete (Lane 16P-R12B's NIT 7). Both lanes' NIT 5, taken as one,
    were taken wrongly in order and destination (Lane 16P-R12B's MINOR 3) (recorded in round 13, Lane 16P-R13B).""",
        """    MINOR 2, h1025's message to turing, left incomplete (Lane 16P-R12A's MINOR 2, Lane 16P-R12B's NIT 7; the first
    named in round 14, Lane 16P-R14A). Both lanes' NIT 5, taken as one, were taken wrongly in order and destination
    (Lane 16P-R12B's MINOR 3) (recorded in round 13, Lane 16P-R13B).""",
    ),
    # ==== Ledger, round 13's record: its pre-commit run and link check. Lane 16P-R14A MINOR 3.
    (
        LEDGER,
        """    `…_r12_o_g5_ast_rebuild_check.py`. Lane `a`'s canary, a deliberate prescreen control, is left out.""",
        """    `…_r12_o_g5_ast_rebuild_check.py`. Lane `a`'s canary, a deliberate prescreen control, is left out. Its
    pre-commit run, over the PR's 799 paths, skipped the link check (`SKIP=juniper-check-doc-links`), and the hook's
    checker with its arguments and `--exclude tmp` passed on 1,675 files (recorded in round 14, Lane 16P-R14A).""",
    ),
    # ==== Ledger, round 13's record: the data service's log was the orchestrator's. Lane 16P-R14B NIT 2.
    (
        LEDGER,
        """      legs, whose logs may age out from 2026-11-06; the trio's own logs copied after its `--down`, and the data
      service's deleted log before it (Lane 16P-R13B's MAJOR 2 and NIT 3);""",
        """      legs, whose logs may age out from 2026-11-06; the trio's own logs copied after its `--down` (Lane 16P-R13B's
      MAJOR 2 and NIT 3), and the data service's deleted log before it, by the orchestrator's own re-derivation (as
      round 14 found, Lane 16P-R14B);""",
    ),
    # ==== Ledger, round 14's record. All findings; the facts since the launch.
    (
        LEDGER,
        """    restart), so §4 of the consensus procedure requires round 14.
""",
        """    restart), so §4 of the consensus procedure requires round 14.
""" + R14_RECORD,
    ),
    # ==== Ledger, the line pin: the stack's `:105` and `:213-224`. Lane 16P-R14A MINOR 1.
    (
        LEDGER,
        """    `util/isolated_stack.bash` (`:79-81` → `:82-84` and `:82-88` → `:89-95`, four lines inserted between them;
    `:116` → `:130`; `:231-244` → `:245-258`; and every cited line from `:361` on +16, among""",
        """    `util/isolated_stack.bash` (`:79-81` → `:82-84` and `:82-88` → `:89-95`, four lines inserted between them;
    `:105` → `:112`; `:116` → `:130`; `:213-224` → `:227-238`; `:231-244` → `:245-258`; and every cited line from
    `:361` on +16, among""",
    ),
    (
        LEDGER,
        """    `util/ad-hoc/2026-09-04_canopy_verify_instance.bash` (`:53` rewritten; every later line +12) (rounds 10, 11 and
    13, Lanes 16P-R10B, 16P-R11A, 16P-R11B and 16P-R13A).""",
        """    `util/ad-hoc/2026-09-04_canopy_verify_instance.bash` (`:53` rewritten; every later line +12) (rounds 10, 11, 13
    and 14, Lanes 16P-R10B, 16P-R11A, 16P-R11B, 16P-R13A and 16P-R14A).""",
    ),
    # ==== Ledger, item 29: the leg log copy's destination, the primary checkout's `tmp/`. Lane 16P-R14B NIT 4.
    (
        LEDGER,
        """    to `$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.2026-10-10-stdout.log` or a
    repository's `tmp/` (the owner's rulings let log copies live there), never as `canopy-<port>.log` in the run""",
        """    to `$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.2026-10-10-stdout.log` or the
    juniper-ml primary checkout's `tmp/` (the owner's rulings let log copies live there, and `git worktree remove`
    deletes a worktree's; round 14, Lane 16P-R14B), never as `canopy-<port>.log` in the run""",
    ),
    # ==== Ledger, item 29: the launcher's `.sha` beside the guard. Lane 16P-R14B NIT 3.
    (
        LEDGER,
        """    (`:114`); check it against `ss -ltnpH`. A demo leg starts its simulated training at launch (`:92-96`): unless the""",
        """    (`:114`); check it against `ss -ltnpH`. Beside it the `up` writes `canopy-<port>.sha` (`:110`), which the reaper
    ignores, reading only `*.pid` (its `:103`) (round 14, Lane 16P-R14B). A demo leg starts its simulated training at
    launch (`:92-96`): unless the""",
    ),
    # ==== Ledger, item 29: `/tmp`'s ageing rule; a restarted leg's own log. Lane 16P-R14B MINOR 5 and MINOR 6.
    (
        LEDGER,
        """    13:53:01Z): `systemd-tmpfiles-clean` deletes a file under `/tmp` ten days after its last write, even while a leg
    holds it open (`q /tmp 1777 root root 10d`, `/usr/lib/tmpfiles.d/tmp.conf`; the data service's log went so), so
    either may go from 2026-11-06. A service leg's log, written continuously, is copied after its `down`, and a
    later `up` truncates a restarted leg's own `canopy-<port>.log`, so copy that out the same way first (round 13,
    Lane 16P-R13B).""",
        """    13:53:01Z): `systemd-tmpfiles-clean` deletes a file under `/tmp` ten days after it was last read, written or
    changed (`tmpfiles.d(5)`: its age-by defaults to all of a file's times; `/tmp` is mounted `strictatime`), here its
    last write, even while a leg holds it open (`q /tmp 1777 root root 10d`, `/usr/lib/tmpfiles.d/tmp.conf`; the data
    service's log went so), so either may go from 2026-11-06, and the copy's own read restarts the ten days. A
    service leg's log, written continuously, is copied after its `down`, and a later `up` truncates a restarted leg's
    own `canopy-<port>.log`, so copy that out first, after its `down`, to `canopy-<port>.<its start date>-stdout.log`,
    never over the 2026-10-10 copy; if a leg's `/tmp` log is gone by its last stop, copy `/proc/<pid>/fd/1`, the
    launcher's redirect (`:113`), before its `down`, as the data service's (round 13, Lane 16P-R13B; round 14, Lane
    16P-R14B).""",
    ),
    # ==== Ledger, item 29: the recurrence port aside. Lane 16P-R14B MINOR 2.
    (
        LEDGER,
        """    and `--up` on its default ports, whose port kills reach only the stack's four ports, the trio's 8051, 8202 and 8101
    and its optional recurrence leg's 8211, where `--down` signals only a pid `ss -ltnpH` shows, so one of the""",
        """    and `--up` on its default ports, the recurrence port aside, whose port kills reach only the stack's four ports,
    the trio's 8051, 8202 and 8101 and its optional recurrence leg's port, 8211 unless `JUNIPER_E2E_RECURRENCE_PORT`
    names another (round 14, Lane 16P-R14B), where `--down` signals only a pid `ss -ltnpH` shows, so one of the""",
    ),
    # ==== Ledger, item 29: the trio's logs, once every holder has exited. Lane 16P-R14B MAJOR 3.
    (
        LEDGER,
        """    data service's log, deleted from `/tmp` while it serves, from its `/proc/<pid>/fd` link, and after it the trio's
    own logs, `/tmp/juniper-e2e/logs/juniper-cascor.log` and `juniper-canopy.log` (537 MB and 10.8 MB on
    2026-10-28), which `--down` leaves for `/tmp` to age out (`:604-608`), into the trio's guard directory under dated
    names such as `juniper-cascor.2026-09-22-stdout.log`, never into its `logs/`, whose files each `--up` truncates
    (`:379`, `:411`, `:521`), checking each with `cmp -s` (round 13, Lane 16P-R13B); never by""",
        """    data service's log, deleted from `/tmp` while it serves, from its `/proc/<pid>/fd` link, and after it, once the
    three old pids and cascor's two children (its multiprocessing resource tracker and forkserver, which hold
    `juniper-cascor.log` open and listen on no port) have exited, which `--down` does not wait for (`:538`), and no
    `/proc/*/fd` link names either log, the trio's own logs, `/tmp/juniper-e2e/logs/juniper-cascor.log` and
    `juniper-canopy.log` (537 MB and 10.8 MB on 2026-10-28), which `--down` leaves for `/tmp` to age out
    (`:604-608`), into the trio's guard directory under dated names such as `juniper-cascor.2026-09-22-stdout.log`,
    never into its `logs/`, whose files each `--up` truncates (`:379`, `:411`, `:521`), checking each with `cmp -s`;
    a copy made while any of them lives can miss its shutdown output and still pass `cmp -s` (round 13, Lane
    16P-R13B; round 14, Lane 16P-R14B); never by""",
    ),
    # ==== Ledger, item 29: the guard-directory rule's two exceptions. Lane 16P-R14B MINOR 3.
    (
        LEDGER,
        """    other stack tool's run directory at a guard directory (the owner's `--down` and `--up` of the trio above are the
    one exception; round 13, Lanes 16P-R13A and 16P-R13B), where `util/ad-hoc/2026-09-08_cascor_leg_swap.bash` and""",
        """    other stack tool's run directory at a guard directory (the owner's `--down` and `--up` of the trio above, and a
    leg's `down` and `up` with `CANOPY_VERIFY_RUN_DIR` set to `e2e-legs-2026-10-10` as the leg restart above gives,
    are the two exceptions; rounds 13 and 14, Lanes 16P-R13A, 16P-R13B and 16P-R14B), where
    `util/ad-hoc/2026-09-08_cascor_leg_swap.bash` and""",
    ),
    # ==== Ledger, item 37: a re-stage after an edit or a swap. Lane 16P-R14B MINOR 4.
    (
        LEDGER,
        """      named, and an edit's re-stage is announced with no word that the staged dataset is dropped. Neither the canopy""",
        """      named, and a re-stage, after an edit or a swap, is announced with no word that the staged dataset is dropped
      (`:6912`; round 14, Lane 16P-R14B). Neither the canopy""",
    ),
    # ==== h1025, Supersedes: the round-14 handoff. The handoff's owed step.
    (
        H_1025,
        """which both now carry a PORTED banner, and the seven round handoffs, `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`,""",
        """which both now carry a PORTED banner, and the eight round handoffs, `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`,""",
    ),
    (
        H_1025,
        """`HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md` and
`HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md`, which each carry a SUPERSEDED banner.""",
        """`HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md`,
`HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md` and
`HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md`, which each carry a SUPERSEDED banner.""",
    ),
    # ==== h1025, the G5 bullet: round 14's refusal. Lane 16P-R14A MINOR 2.
    (
        H_1025,
        """  totals, Lane 16P-R12B's MAJOR 4), and since round 13 it refuses three shapes that would leave a probe raising
  `NameError` (round 13, Lane 16P-R13A).""",
        """  totals, Lane 16P-R12B's MAJOR 4), and since round 13 it refuses three shapes that would leave a probe raising
  `NameError` (round 13, Lane 16P-R13A), and since round 14 a fourth (round 14, Lane 16P-R14A).""",
    ),
    # ==== h1025, the round recipe: round 14's handoff. The handoff's owed step.
    (
        H_1025,
        """   `HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md`, and round 13 from
   `HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md`) (rounds 10 and 12, Lanes 16P-R10B and""",
        """   `HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md`, round 13 from
   `HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md`, and round 14 from
   `HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md`) (rounds 10 and 12, Lanes 16P-R10B and""",
    ),
    # ==== h1025, the G-TMP step: why a local merge commit is unsigned. Lane 16P-R14A NIT 3.
    (
        H_1025,
        """     DIRTY, never by a local merge commit, which is unsigned on this host, but either by the owner's resolution in""",
        """     DIRTY, never by a local merge commit, which a session here can only make unsigned, since signing needs the
     owner's key (round 14, Lane 16P-R14A), but either by the owner's resolution in""",
    ),
    # ==== h1025, the G-TMP step: the baseline last under the armed auto-merge; the drivers' defaults kept on purpose.
    # Lane 16P-R14B MAJOR 1; Lane 16P-R14A MAJOR 1; Lane 16P-R14B MAJOR 2.
    (
        H_1025,
        """     fails, so the armed auto-merge cannot land it) (round 13, Lane 16P-R13B), never in a worktree
     still at an older head, and update the baseline's figures in its convention doc's §4.6 ("314 files and 452
     lines; 289 … 260 …") and in its CHANGELOG entry ("314 files, 452 lines"); else its whole-scope step and baseline
     test (`tests/test_tmp_path_literal_check.py:503-506`) fail on
     them. Two stale defaults #2360 does not touch still name `/tmp/juniper-e2e`: `docs/REFERENCE.md`'s Canopy E2E
     Dataset Drivers › Environment rows for `JUNIPER_E2E_CANOPY_LOG` and `JUNIPER_E2E_RUN_DIR` (`:2268-2269` at
     `c77b7be5`) and `util/ad-hoc/e2e_seg17_topology_driver.py:122`; add them to #2360 or record them as owed in its
     convention doc (nine more `util/ad-hoc/` scripts default to it, all within #2360's baseline) (round 13, Lane
     16P-R13B). If it has merged, this PR's checks fail after `update-branch`: never append the allow pragma inside""",
        """     fails, so the armed auto-merge cannot land it) (round 13, Lane 16P-R13B), never in a worktree still
     at an older head; else its whole-scope step and baseline test (`tests/test_tmp_path_literal_check.py:503-506`)
     fail on them. Push that baseline last, as a signed commit of its own, after everything else #2360 still owes: its
     figures in the convention doc's §4.6 ("314 files and 452 lines; 289 … 260 …"), in `docs/REFERENCE.md`'s G-TMP
     entry (the same figures, `:3905` at `96c54b9f`) and in its CHANGELOG entry ("314 files, 452 lines"), and its
     `AGENTS.md` **Last Updated** set to that day's UTC date (the AGENTS.md Date Check, not a required check, fails
     without it). #2360's auto-merge (squash, armed since 2026-10-27 19:19:55Z) lands the first head whose required
     checks pass: once this PR is on `main`, every head before the regenerated baseline fails G-TMP on this PR's files,
     and the first one carrying it passes and merges at once, so nothing pushed after it reaches #2360. Its squash
     message is the body stored when it was armed ("G-TMP whole scope PASS (2656 files, 452 lines)"): ask the owner
     whether to re-arm it with the new figures (round 14, Lane 16P-R14B). #2360 keeps the canopy E2E drivers'
     `/tmp/juniper-e2e` defaults on purpose: its convention doc's §10 ("They operate the LIVE stack … Move them with
     the next relaunch of the stack") and its PR body, which leaves their documented defaults in `docs/REFERENCE.md`
     and the cheat sheet with them. So add none of them to #2360, `util/ad-hoc/e2e_seg17_topology_driver.py:122` and
     `util/ad-hoc/e2e_w3_params_driver.py:45` among them, whose defaults `docs/REFERENCE.md` gives (`:2148`,
     `:2268-2269` at `9b1f4db7`). Of 34 `util/ad-hoc/` scripts at `c77b7be5` that default a path under it, all within
     #2360's baseline, 14 are #2360's undated `e2e_*` drivers, 11 default a run directory and 23 a results file, log
     or screenshot directory, and #2360 rewrites one, the leg launcher. The trio's relaunch under O13 puts it in
     `e2e-trio-2026-09-22`, which no such default names: a driver run against it then takes `JUNIPER_E2E_CANOPY_LOG`
     and a results directory of its own, outside `/tmp`, on its command (rounds 13 and 14, Lanes 16P-R13B, 16P-R14A
     and 16P-R14B). If it has merged, this PR's checks fail after `update-branch`: never append the allow pragma inside""",
    ),
    # ==== h1025, item 29: the leg log copy's destination, the primary checkout's `tmp/`. Lane 16P-R14B NIT 4.
    (
        H_1025,
        """     `$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.2026-10-10-stdout.log` or a
     repository's `tmp/`, never as `canopy-<port>.log` in the run directory, which the `up` truncates (`:64`, `:113`),""",
        """     `$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.2026-10-10-stdout.log` or the
     juniper-ml primary checkout's `tmp/` (`git worktree remove` deletes a worktree's; round 14, Lane 16P-R14B), never
     as `canopy-<port>.log` in the run directory, which the `up` truncates (`:64`, `:113`),""",
    ),
    # ==== h1025, item 29: the launcher's `.sha` beside the guard. Lane 16P-R14B NIT 3.
    (
        H_1025,
        """     (`:114`); check it against `ss -ltnpH`. A demo leg starts its simulated training at launch (`:92-96`): unless the""",
        """     (`:114`); check it against `ss -ltnpH`. Beside it the `up` writes `canopy-<port>.sha` (`:110`), which the reaper
     ignores, reading only `*.pid` (its `:103`) (round 14, Lane 16P-R14B). A demo leg starts its simulated training at
     launch (`:92-96`): unless the""",
    ),
    # ==== h1025, item 29: `/tmp`'s ageing rule; a restarted leg's own log. Lane 16P-R14B MINOR 5 and MINOR 6.
    (
        H_1025,
        """     on 2026-10-27 (`:8058` at 12:33:36Z, `:8059` at 13:53:01Z): `systemd-tmpfiles-clean` deletes a file under `/tmp`
     ten days after its last write, even while a leg holds it open (`/usr/lib/tmpfiles.d/tmp.conf`), so either may go
     from 2026-11-06; a service leg's log, written continuously, is copied after its `down`, and a later `up`
     truncates a restarted leg's own log, so copy that out the same way first (round 13, Lane 16P-R13B). After a""",
        """     on 2026-10-27 (`:8058` at 12:33:36Z, `:8059` at 13:53:01Z): `systemd-tmpfiles-clean` deletes a file under `/tmp`
     ten days after it was last read, written or changed (`tmpfiles.d(5)`: its age-by defaults to all of a file's
     times; `/tmp` is mounted `strictatime`), here its last write, even while a leg holds it open
     (`/usr/lib/tmpfiles.d/tmp.conf`), so either may go from 2026-11-06, and the copy's own read restarts the ten days;
     a service leg's log, written continuously, is copied after its `down`, and a later `up` truncates a restarted
     leg's own log, so copy that out first, after its `down`, to `canopy-<port>.<its start date>-stdout.log`, never
     over the 2026-10-10 copy; if a leg's `/tmp` log is gone by its last stop, copy `/proc/<pid>/fd/1`, the launcher's
     redirect (`:113`), before its `down`, as the data service's (round 13, Lane 16P-R13B; round 14, Lane 16P-R14B).
     After a""",
    ),
    # ==== h1025, the kill rule: the guard-directory rule's two exceptions. Lane 16P-R14B MINOR 3.
    (
        H_1025,
        """     and point no other stack tool's run directory at a guard directory (the owner's `--down` and `--up` of the trio
     below are the one exception; round 13, Lanes 16P-R13A and 16P-R13B), where""",
        """     and point no other stack tool's run directory at a guard directory (the owner's `--down` and `--up` of the trio
     below, and a leg's `down` and `up` with `CANOPY_VERIFY_RUN_DIR` set to `e2e-legs-2026-10-10` as the Legs bullet
     gives, are the two exceptions; rounds 13 and 14, Lanes 16P-R13A, 16P-R13B and 16P-R14B), where""",
    ),
    # ==== h1025, the trio's stop or restart: the recurrence port aside. Lane 16P-R14B MINOR 2.
    (
        H_1025,
        """     `util/isolated_stack.bash --down` and `--up` on its default ports, whose port kills reach only the stack's four
     ports, the trio's 8051, 8202 and 8101 and its optional recurrence leg's 8211, where `--down` signals only a pid""",
        """     `util/isolated_stack.bash --down` and `--up` on its default ports, the recurrence port aside, whose port kills
     reach only the stack's four ports, the trio's 8051, 8202 and 8101 and its optional recurrence leg's port, 8211
     unless `JUNIPER_E2E_RECURRENCE_PORT` names another (round 14, Lane 16P-R14B), where `--down` signals only a pid""",
    ),
    # ==== h1025, the trio's stop or restart: its logs, once every holder has exited. Lane 16P-R14B MAJOR 3.
    (
        H_1025,
        """     `/proc/<pid>/fd` link, and after it the trio's own logs, `/tmp/juniper-e2e/logs/juniper-cascor.log` and
     `juniper-canopy.log` (537 MB and 10.8 MB on 2026-10-28), which `--down` leaves for `/tmp` to age out
     (`:604-608`), into the trio's guard directory under dated names such as `juniper-cascor.2026-09-22-stdout.log`,
     never into its `logs/`, whose files each `--up` truncates (`:379`, `:411`, `:521`), checking each with
     `cmp -s` (round 13, Lane 16P-R13B); never by""",
        """     `/proc/<pid>/fd` link, and after it, once the three old pids and cascor's two children (its multiprocessing
     resource tracker and forkserver, which hold `juniper-cascor.log` open and listen on no port) have exited, which
     `--down` does not wait for (`:538`), and no `/proc/*/fd` link names either log, the trio's own logs,
     `/tmp/juniper-e2e/logs/juniper-cascor.log` and `juniper-canopy.log` (537 MB and 10.8 MB on 2026-10-28), which
     `--down` leaves for `/tmp` to age out (`:604-608`), into the trio's guard directory under dated names such as
     `juniper-cascor.2026-09-22-stdout.log`, never into its `logs/`, whose files each `--up` truncates (`:379`, `:411`,
     `:521`), checking each with `cmp -s`; a copy made while any of them lives can miss its shutdown output and still
     pass `cmp -s` (round 13, Lane 16P-R13B; round 14, Lane 16P-R14B); never by""",
    ),
    # ==== h1025, step 6: canopy#776 worded as item 37 and O18 word it. Lane 16P-R14B MINOR 4.
    (
        H_1025,
        """     even after §5.6.1 point 4's swap, and an edit silently drops the staged dataset. canopy#776 (2026-10-27) has
     since fixed the swap case on canopy `main` (item 37; round 13, Lane 16P-R13B). A fix leaves point 4's ruling
     standing; an acceptance re-opens""",
        """     even after §5.6.1 point 4's swap, and an edit silently drops the staged dataset. canopy#776 (2026-10-27) has
     since made an untouched Confirm after the swap re-stage the dataset shown on canopy `main`, which meets point
     4's premise but drops the staged dataset with no word of it, as an edit does (item 37; rounds 13 and 14, Lanes
     16P-R13B and 16P-R14B). A fix leaves point 4's ruling standing; an acceptance re-opens""",
    ),
    # ==== h1025, Git state: canopy `main`'s head. Lane 16P-R14A MINOR 4; Lane 16P-R14B MINOR 7.
    (
        H_1025,
        """- **juniper-canopy.** `main` was `afed03f0` at the port, `da08414f` (canopy#764, gitleaks only) from 2026-10-25
  22:35Z, and `3f0fb949` since 2026-10-27 22:58:55Z, six commits later, canopy#776 (the restart dialog, item 37)
  among them; the canopy primary, the trio canopy's source, is still at `da08414f` (O13's to pull) (round 13, Lane
  16P-R13B). The two 2026-10-10 verify worktrees remain.""",
        """- **juniper-canopy.** `main` was `afed03f0` at the port, `da08414f` (canopy#764, gitleaks only) from 2026-10-25
  22:35Z, `3f0fb949` from 2026-10-27 22:58:55Z, six commits later, canopy#776 (the restart dialog, item 37) among
  them, and `86e831f8` since 2026-10-28 20:56:50Z, after three dependency bumps (canopy#767, #765 and #770: its
  workflows, a CI floor and one lock pin), none touching `src/`; the canopy primary, the trio canopy's source, is
  still at `da08414f` (O13's to pull) (rounds 13 and 14, Lanes 16P-R13B, 16P-R14A and 16P-R14B). The two
  2026-10-10 verify worktrees remain.""",
    ),
    # ==== h1025, Changed: the round-14 handoff. The handoff's owed step.
    (
        H_1025,
        """    `HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md` and
    `HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md` (new; each SUPERSEDED by this file);""",
        """    `HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md`,
    `HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md` and
    `HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md` (new; each SUPERSEDED by this file);""",
    ),
    # ==== The parent's O13: the recurrence port aside. Lane 16P-R14B MINOR 2.
    (
        H_PARENT,
        """the trio under this question by the stack's `--down` and `--up` on its default ports alone, which kill only on the stack's four ports,
the trio's and `:8211` (`util/isolated_stack.bash:596-602`), where `--down` signals only a pid `ss -ltnpH` shows, one of the owner's""",
        """the trio under this question by the stack's `--down` and `--up` on its default ports alone, the recurrence port aside, which kill only
on the stack's four ports, the trio's and the recurrence port, `:8211` unless set otherwise (`util/isolated_stack.bash:596-602`), where
`--down` signals only a pid `ss -ltnpH` shows, one of the owner's""",
    ),
    # ==== The parent's O13: the trio's logs, once every holder has exited. Lane 16P-R14B MAJOR 3.
    (
        H_PARENT,
        """service's log, deleted from `/tmp` while it serves, from its `/proc/<pid>/fd` link, and after it the trio's logs from
`/tmp/juniper-e2e/logs/` into that directory under dated names, never into its `logs/`, whose files each `--up` truncates, checking each
with `cmp -s` (rounds 5 to 13 of Phase 16's review). O14 X8 release (C3). O15 C1 removals. O16 whether this consolidated handoff gets its own""",
        """service's log, deleted from `/tmp` while it serves, from its `/proc/<pid>/fd` link, and after it, once the three old pids and cascor's
two children (its multiprocessing resource tracker and forkserver, which hold `juniper-cascor.log` open and listen on no port) have
exited, which `--down` does not wait for, and no `/proc/*/fd` link names either log, the trio's logs from `/tmp/juniper-e2e/logs/` into
that directory under dated names, never into its `logs/`, whose files each `--up` truncates, checking each with `cmp -s`; a copy made
while any of them lives can miss its shutdown output and still pass `cmp -s` (rounds 5 to 14 of Phase 16's review). O14 X8 release
(C3). O15 C1 removals. O16 whether this consolidated handoff gets its own""",
    ),
    # ==== The parent's O18: canopy#776 worded as item 37 words it. Lane 16P-R14B MINOR 4.
    (
        H_PARENT,
        """canopy#776 (2026-10-27) has since changed the swap on canopy `main`, so that an untouched Confirm after it re-stages the dataset shown:
re-derive both arms there before asking (item 37; round 13 of Phase 16's review).""",
        """canopy#776 (2026-10-27) has since changed the swap on canopy `main`, so that an untouched Confirm after it re-stages the dataset shown,
dropping the staged one with no word of it, as an edit does: re-derive both arms there before asking (item 37; rounds 13 and 14 of
Phase 16's review).""",
    ),
    # ==== The PR body draft: canopy#776. Lane 16P-R14B MINOR 4.
    (
        PR_DRAFT,
        """canopy#776 has since fixed its swap case on canopy `main` (item 37).""",
        """canopy#776 has since made an untouched Confirm after the swap re-stage the dataset shown on canopy `main`, meeting point 4's premise but dropping the staged dataset with no word of it (item 37).""",
    ),
    # ==== The PR body draft: the recurrence port aside; the trio's logs once every holder has exited. Lane 16P-R14B
    # MINOR 2 and MAJOR 3. The line is split in two to stay within markdownlint's 512.
    (
        PR_DRAFT,
        """  except the owner's stop or restart of the trio through the stack's own `--down` and `--up` on its default ports, which reach only the stack's four ports, the trio's and `:8211`, run from the juniper-ml primary checkout with the trio's own guard directory as the run directory, set on each command and never exported, never the legs', `--up` only once the trio's ports are free, and the trio's logs copied out of `/tmp` around the `--down` (O13).""",
        """  except the owner's stop or restart of the trio through the stack's own `--down` and `--up` on its default ports, the recurrence port aside, which reach only the stack's four ports, the trio's and the recurrence port (`:8211` unless set otherwise), run from the juniper-ml primary checkout with the trio's own guard directory as the run directory, set on each command and never exported, never the legs',
  `--up` only once the trio's ports are free, and the trio's logs copied out of `/tmp` around the `--down`, its own only once every process holding them has exited (O13).""",
    ),
    # ==== The PR body draft: the round-14 handoff. The handoff's owed step.
    (
        PR_DRAFT,
        """`HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md` and
    `HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md` (new; each SUPERSEDED by it);""",
        """`HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md`,
    `HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md` and `HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md` (new; each SUPERSEDED by it);""",
    ),
    # ==== The PR body draft: the G5 tool's fourth refusal. Lane 16P-R14A MINOR 2.
    (
        PR_DRAFT,
        """and since round 13 it refuses three shapes that would leave a probe raising `NameError`)""",
        """and since round 13 it refuses three shapes, and since round 14 four, that would leave a probe raising `NameError`)""",
    ),
    # ==== The probe-archive record: round 13's third refusal bounded; round 14's run. Lane 16P-R14A MINOR 2; the
    # handoff's step 2.
    (
        ARCHIVE_RUNS,
        """- **The G5 tool**, changed in round 13 (Lane 16P-R13A's MINOR 7): it refuses a needle line inside a multi-line
  string, `Path` imported only under another name, and a module-level use of `Path` before the module's last
  top-level import, each of which had compiled and round-tripped but raised `NameError` when run
  (`g5_shapes_probe.py`); its self-test passes 17 of 17, and all 83 files carrying its marker still rebuild exactly,
  by round 12's check.""",
        """- **The G5 tool**, changed in round 13 (Lane 16P-R13A's MINOR 7): it refuses a needle line inside a multi-line
  string, `Path` imported only under another name, and, where it adds the import, a module-level use of `Path` before
  the module's last top-level import, each of which had compiled and round-tripped but raised `NameError` when run
  (`g5_shapes_probe.py`); its self-test passes 17 of 17, and all 83 files carrying its marker still rebuild exactly,
  by round 12's check. Where a module imports `Path` itself, a use before that import still passed until round 14
  (Lane 16P-R14A's MINOR 2).

## Round 14 (archived 2026-10-28)

- **Lanes:** `a` = Lane 16P-R14A, `b` = Lane 16P-R14B.
- **Blob listings:** round 13's, and juniper-ml `c5bb0300`.
- **Excludes:**
  - lane `a`: `ext/*`, `fixtest/*` (a deliberate control: its tested fix of the G5 tool), `gitobj/*`, `gtmpcheck/*`,
    `p15_mags_66s/*`, `rebuild/*`, `replay/*`, and its copy `pass_r13.py`;
  - lane `b`: `__pycache__/*`, `c5/*`, `canopy/*`, `freeze/*`, `mt/*` and `tools/*`.
- **Printed:** `TOTAL archive=28 left-out-copies=0 excluded=9497 refused=0`, as its dry run had.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 9,497 excluded, 9,318
  are copies the listings recognise, and 179 are not. By blob id
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py`), 151 of those are exact copies of files at
  `c77b7be5` and 6 of files at #2360's head `96c54b9f` (lane `a`'s `ext/`, lane `b`'s `tools/`), 21 are copies of
  lane `a`'s own probes (`gtmpcheck/`), and one is no copy: lane `a`'s `fixtest/g5_tool_fixed.py`, the control.
- **Fixed:** 4 predicted alerts in 3 files, each an unused local renamed: lane `a`'s `p12` (`n`), and lane `b`'s
  `p01` (`out_m`, `rc_m`) and `p04` (`typ`); the prescreen is then silent on all 28.
- **G5:** no probe holds a home-directory literal (0 lines in the 28 files and the G5 tool).
- **G-TMP:** 6 lines in 2 of the 28 files, by #2360's checker at its head `96c54b9f` with that head's baseline, run
  with `--root` set to this worktree (the copy's default root is its own file's grandparent, under which it reads no
  file and reports "0 files"): lane `a`'s `p10` (`:5`, `:34`, `:44`) and lane `b`'s `p05` (`:5`, `:8`, `:54`),
  search strings and docstrings that name the E2E run directory, as each lane declared; 0 in the G5 tool. They are
  among the lines #2360's baseline, regenerated once this PR is on `main`, is to list.
- **Markers:** no probe holds a whole `detect-private-key` marker, and the email and secret scan finds nothing in
  the 28.
- **The orchestrator's own scripts:** its five `.py` scripts in `tmp/phase16-round14/orch/`, archived by the same
  wrapper as round 14's lane `o`, as `util/ad-hoc/2026-10-28_phase16_r14_o_*.py`, from a scratch directory of their
  own, `tmp/phase16-round14/o/` (its `blobs` a link to round 14's): `TOTAL archive=5 left-out-copies=0 excluded=1
  refused=0`, leaving out `dm_c7846b4e.py`, canopy's `dashboard_manager.py` at `c7846b4e`. A first run under a label
  naming the E2E run directory put a G-TMP line in each archived header; those five files, never frozen, were
  deleted and archived again under the label they now carry (that run's outputs are kept as
  `o/r14_archive_{dryrun,run}_first_label.txt`). The fixer predicts no alert in them, G5 finds no line, and G-TMP
  finds 2 lines in one, the census's own docstring and search string.
- **The G5 tool**, changed in round 14 (Lane 16P-R14A's MINOR 2 and NIT 2): it also refuses a module-level use of
  `Path` before the module's own `from pathlib import Path`, by lane `a`'s tested patch, and its docstring and one
  message say its checks are wider than the failures they guard; its self-test passes 18 of 18, all 83 files
  carrying its marker still rebuild exactly, by round 12's check, and its `--check` finds nothing to rewrite or
  refuse in the 656 archived probes.""",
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
