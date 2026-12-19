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
"""Round 13's corrections to the canopy E2E ledger's Phase 16 (the port), replayable from the frozen commit ``cc2bd0ba``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it (round 13's
reports: ``reports/e2e-canopy-2026-09-02/consensus/2026-10-28_validator_reports_phase16_port_round13.md``). Every
figure, quote and source line was re-derived by the orchestrator before use:
- #2360: OPEN, DIRTY and CONFLICTING at head ``96c54b9f``, its auto-merge armed; its merge base with ``main``
  ``ff6cc37d``; ``git merge-tree --write-tree --name-only`` of ``96c54b9f`` clean with ``db3a9087``, and with
  ``c77b7be5`` conflicting in ``.github/workflows/ci.yml``, ``AGENTS.md`` (227 against 226 suites) and
  ``docs/REFERENCE.md``; of ``main``'s six commits since its base only ``db3a9087`` and ``c77b7be5`` touch its files
  (``tmp/phase16-round13/orch/main_commits_vs_2360.py``); juniper-ml#2381's ``mergedAt`` 2026-10-28 03:23:15Z;
- ``ci.yml`` at ``c77b7be5``: ``push`` only on ``main`` and ``develop`` (``:37-47``), and no checkout sets ``ref:``;
- the stack at this branch's ``f694a450`` text (``main``'s through ``a9a2db52`` is identical): ``port_pid`` and the
  docker-proxy comment (``:213-224``), ``stop_port`` (``:531-542``), ``RECURRENCE_PORT`` (``:105``), ``LOG_DIR`` under
  the run directory (``:117``), the three log redirects (``:379``, ``:411``, ``:521``), ``--down``'s removals, which
  spare the logs (``:604-608``); its lines mapped to #2360's head by ``tmp/phase16-round13/orch/line_map.py``:
  ``:79-80`` → ``:82-83``, ``:82-88`` → ``:89-95``, ``:231-244`` → ``:245-258``;
- ``util/ad-hoc/2026-09-08_cascor_leg_swap.bash``: ``RUN_DIR`` from ``JUNIPER_E2E_RUN_DIR`` (``:41``), its pid file
  (``:43``) and its kill (``:54-60``), unchanged by #2360;
- ``/tmp/juniper-e2e``: the demo legs' logs last written 2026-10-27 12:33:36Z (``:8058``) and 13:53:01Z (``:8059``);
  the trio's ``logs/juniper-cascor.log`` (about 537 MB) and ``juniper-canopy.log`` (10.8 MB); the data service's log
  deleted, two of its descriptors still open on it; ``/usr/lib/tmpfiles.d/tmp.conf``'s ``q /tmp 1777 root root 10d``;
- canopy#776 (``c7846b4e``, merged 2026-10-27 00:44:30Z, for canopy#735 and #736); canopy ``main`` ``3f0fb949``
  (2026-10-27 22:58:55Z), six commits past ``da08414f``; its ``src/frontend/dashboard_manager.py:6684``, ``:6695``,
  ``:6880`` and ``:6912``; the canopy primary at ``da08414f``;
- the parent's changes since ``f694a450`` (``git diff -U0``): A1's note (``:225-229``), A9 (``:357-368``), C1
  (``:488-491``) and its § Verification comment (``:586``);
- the stale defaults: ``docs/REFERENCE.md:2268-2269`` at ``c77b7be5``, ``util/ad-hoc/e2e_seg17_topology_driver.py:122``,
  and ten more ``util/ad-hoc/`` scripts defaulting to ``/tmp/juniper-e2e`` at ``c77b7be5``, the leg launcher among
  them, which #2360 rewrites;
- round 12's ``r12_precommit.txt`` (the link check "Skipped"), ``r12_linkcheck.txt`` (1,670 files), ``r12_pr_paths.txt``
  (760 paths), and Lane 16P-R12B's finding-by-finding section; the round-10 handoff's author, ``8f251e5a``, who wrote
  ``HANDOFF_2026-10-26_canopy-phase16-round12-next.md`` ("rounds 10 and 11 done");
- ``main`` since the launch: ``ccca5e98`` (#2382) and ``a9a2db52`` (#2383), touching none of the branch's paths.

Not part of this pass: the G5 tool's three new refusals and eight new self-test cases (17 of 17), after which all 83
files carrying its marker still rebuild exactly (Lane 16P-R13A's MINOR 7); round 12's ``g5_ast_rebuild_check.py``,
archived as ``util/ad-hoc/2026-10-28_phase16_r12_o_g5_ast_rebuild_check.py`` (Lane 16P-R13A's MINOR 6); the SUPERSEDED
banner on ``HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md``, new to the tree; round 13's 29 archived
lane probes and the orchestrator's three scripts; this pass; and round 13's report archive and briefs. Run from the
juniper-ml worktree root on a tree whose files equal ``cc2bd0ba``'s:

    python3 util/ad-hoc/2026-10-28_phase16_ledger_round13_corrections.py [--check]

``--check`` reports whether every substitution matches once, in order, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
H_1025 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"
H_PARENT = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md"
H_R10 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-26_canopy-phase16-round10-next.md"
H_R12P = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md"
PR_DRAFT = "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md"
ARCHIVE_RUNS = "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md"

R13_RECORD = """- **Round 13** (2026-10-28): two lanes on the frozen local commit `cc2bd0ba`, briefed on round 12's pass and what came
  with it, and on what had happened since that freeze, as observed at launch (10:18Z): juniper-ml#2360 DIRTY since
  juniper-ml#2381 merged (03:23:15Z), conflicting with `main` in `.github/workflows/ci.yml`, `AGENTS.md` and
  `docs/REFERENCE.md`, its auto-merge still armed; and `main` at `c77b7be5`, green, sharing none of the branch's 760
  paths (`reports/e2e-canopy-2026-09-02/drafts/lane16PR13_common_brief.md` and
  `lane16PR13{A,B}_phase16_port_brief.md`). Neither lane was resumed. The reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-28_validator_reports_phase16_port_round13.md`. The round ran from
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md`, now
  SUPERSEDED by h1025.
  - **Lane 16P-R13A** (replay and re-derivation of round 12's pass, records, probes, the G5 tool's `ast` change and
    `p06`'s fix): SOUND-WITH-FIXES, eight MINORs and three NITs. Round 12's pass replays byte for byte, its figures
    re-derive, all 83 files carrying the G5 tool's marker rebuild exactly, and round 12's 30 archived files rebuild
    from their sources.
  - **Lane 16P-R13B** (adversarial on round 12's changes: the trio's stop or restart with its own guard directory, C1
    and A9's copy step, the G-TMP step now that #2360 is DIRTY, the leg restart's log copy): SOUND-WITH-FIXES, three
    MAJORs, seven MINORs and six NITs. Round 12's pass took every round-12 finding in some form.
  - Their own probes are archived as `util/ad-hoc/2026-10-28_phase16_r13_{a,b}_*.py` (29 files: 21 and 8), and the
    orchestrator's three scripts as `…_r13_o_*.py`, with 4 predicted CodeQL alerts in 3 files fixed, no home-directory
    literal and no G-TMP line; round 12's unarchived `g5_ast_rebuild_check.py` is archived too, as
    `…_r12_o_g5_ast_rebuild_check.py`. Lane `a`'s canary, a deliberate prescreen control, is left out.
  - **Since the launch** (read by the orchestrator, 2026-10-28): juniper-ml#2381's `mergedAt` is 03:23:15Z (the
    brief's 03:23:14Z is its commit's time); `main` gained `ccca5e98` (#2382) and `a9a2db52` (#2383), neither touching
    the branch's paths; and canopy `main` is at `3f0fb949` since 2026-10-27 22:58:55Z, six commits past `da08414f`,
    canopy#776 among them.
  - **What round 13 changed** (`util/ad-hoc/2026-10-28_phase16_ledger_round13_corrections.py`; each re-derived by the
    orchestrator before it was applied):
    - the G-TMP step: #2360 DIRTY since #2381, its three conflicts, what can and cannot move it while it is DIRTY,
      and its bringing up to date only as GitHub-signed commits, by GitHub's conflict editor or by two
      `createCommitOnBranch` commits around an `update-branch`, with both sides' suites kept and `AGENTS.md`'s count
      the sum (Lane 16P-R13A's MINOR 2, Lane 16P-R13B's MAJOR 1); the two stale `/tmp/juniper-e2e` defaults named
      (Lane 16P-R13B's MINOR 7); and the note after `wait_for_checks.py`, whose diagnosis could not hold (Lane
      16P-R13A's MINOR 3);
    - the logs: the leg restart's copy checked by content, owed at each leg's last stop and now for the two demo
      legs, whose logs may age out from 2026-11-06; the trio's own logs copied after its `--down`, and the data
      service's deleted log before it (Lane 16P-R13B's MAJOR 2 and NIT 3);
    - F-CANOPY-019 and canopy#776, in item 37, the finding's status, h1025's step 6, O18 and the PR body draft (Lane
      16P-R13B's MAJOR 3), and canopy `main`'s head in h1025 (its MINOR 6);
    - the trio's stop or restart: `JUNIPER_E2E_RUN_DIR` set on each command and never exported, and the
      guard-directory rule's one exception (Lane 16P-R13A's MINOR 1, Lane 16P-R13B's MINOR 1); what `--down` does on
      `:8211` and `JUNIPER_E2E_RECURRENCE_PORT` (its MINOR 2); `TMPDIR` in h1025's and O13's forms, O13's deletions,
      and a port still held (its MINOR 3);
    - the line pin's two new stack moves (Lane 16P-R13A's MINOR 4); round 12's record: its pre-commit run and link
      check (Lane 16P-R13A's MINOR 5), and Lane 16P-R12B's tally, with round 11's "Not taken" (Lane 16P-R13A's
      MINOR 8, Lane 16P-R13B's MINOR 4); h1025's Changed list and the PR body draft's Files for the parent (Lane
      16P-R13B's MINOR 5); A9's copy check and its in-use condition (Lane 16P-R13A's NIT 2, Lane 16P-R13B's NIT 1);
      `agile-napping-popcorn`'s copy (Lane 16P-R13B's NIT 2); a guard's deletion and the trio's guards after an
      owner's restart (its NIT 6); the round-10 handoff's banner (Lane 16P-R13A's NIT 1); the G5 bullet's
      attribution (Lane 16P-R13A's NIT 3); the round-12 pass handoff's banner; and the round-13 handoff in h1025's
      Supersedes line, recipe and Changed list and in the PR body draft's Files;
    - outside the pass: the G5 tool refuses three shapes that compiled and round-tripped but raised `NameError` when
      run, with self-test cases for those and five other import shapes (17 of 17), and all 83 files carrying its
      marker still rebuild exactly (Lane 16P-R13A's MINOR 7); round 12's `g5_ast_rebuild_check.py` archived (Lane
      16P-R13A's MINOR 6); the round-13 handoff, bannered; round 13's probes and the orchestrator's scripts
      archived.
  - **Recorded, not changed:** Lane 16P-R13B's NIT 4: round 12 added parent lines of 126 to 143 characters; the
    parent is wrapped near 140 throughout, and the gate of 120 in prose applies to the files wrapped at 120. Its NIT 5
    is in "Since the launch" above.
  - **Not taken:** Lane 16P-R13B's MAJOR 2's copy of all four leg logs now: the two service legs' logs are written
    continuously, so a copy now could not match them by content, and they do not age while written; theirs is owed
    at each leg's stop, the two demo legs' now. Its MINOR 7's alternative, all ten defaults recorded as owed: the
    two handed over are named, and the rest are counted, all within #2360's baseline.
  - **Unresolved dissent.** Unchanged: F-CANOPY-067's (Phase 13, Lane 13-B), as round 2's record states it.
  - **Round 13 changed owed actions** (the G-TMP step under a DIRTY #2360, the log copies and the trio's stop or
    restart), so §4 of the consensus procedure requires round 14.
"""

SUBS = [
    # ==== Ledger, round 11's record: what round 12 found taken in part. Lane 16P-R13B MINOR 4.
    (
        LEDGER,
        """  - **Not taken:** none meant, but two were taken in part, as round 12 found: Lane 16P-R11B's MINOR 1 reached the
    ledger's copy of this worktree's `tmp/` inventory and not h1025's (Lane 16P-R12A's MINOR 1, Lane 16P-R12B's
    MINOR 4), and its MAJOR 2 left `agile-napping-popcorn`'s staged tree to a `git worktree remove` that refuses it
    (Lane 16P-R12B's MINOR 5).""",
        """  - **Not taken:** none meant, but four were taken in part, as round 12 found: Lane 16P-R11A's MINOR 2, whose
    docstring slips round 12 recorded (Lane 16P-R12A's NIT 1, Lane 16P-R12B's NIT 6); Lane 16P-R11B's MAJOR 2, which
    missed C1 (Lane 16P-R12A's MAJOR 2, Lane 16P-R12B's MAJOR 2) and left `agile-napping-popcorn`'s staged tree to a
    `git worktree remove` that refuses it (Lane 16P-R12B's MINOR 5); its MINOR 1, which reached the ledger's copy of
    this worktree's `tmp/` inventory and not h1025's (Lane 16P-R12A's MINOR 1, Lane 16P-R12B's MINOR 4); and its
    MINOR 2, h1025's message to turing, left incomplete (Lane 16P-R12B's NIT 7). Both lanes' NIT 5, taken as one,
    were taken wrongly in order and destination (Lane 16P-R12B's MINOR 3) (recorded in round 13, Lane 16P-R13B).""",
    ),
    # ==== Ledger, round 12's record: Lane 16P-R12B's tally. Lane 16P-R13A MINOR 8; Lane 16P-R13B MINOR 4.
    (
        LEDGER,
        """SOUND-WITH-FIXES, four MAJORs, six MINORs and eight NITs. Every
    round-11 finding was taken, two of them in part.""",
        """SOUND-WITH-FIXES, four MAJORs, six MINORs and eight NITs. It
    found almost every round-11 finding taken: four in part, and both lanes' NIT 5 wrongly, as round 11's "Not taken"
    now lists (recorded in round 13, Lanes 16P-R13A and 16P-R13B).""",
    ),
    # ==== Ledger, round 12's record: its pre-commit run and link check. Lane 16P-R13A MINOR 5.
    (
        LEDGER,
        """    three of the 30 hold 4 G-TMP lines. Lane `a`'s canary, a deliberate prescreen control, is left out.
""",
        """    three of the 30 hold 4 G-TMP lines. Lane `a`'s canary, a deliberate prescreen control, is left out. Its pre-commit
    run, over the PR's 760 paths, skipped the link check (`SKIP=juniper-check-doc-links`), and the hook's checker with
    its arguments and `--exclude tmp` passed on 1,670 files, as it does on a clean extraction of `cc2bd0ba` (recorded
    in round 13, Lane 16P-R13A).
""",
    ),
    # ==== Ledger, round 13's record. All findings; the facts since the launch.
    (
        LEDGER,
        """  - **Round 12 changed owed actions** (the trio's stop and restart, the C1 removals and the G-TMP step), so §4 of the
    consensus procedure requires round 13.
""",
        """  - **Round 12 changed owed actions** (the trio's stop and restart, the C1 removals and the G-TMP step), so §4 of the
    consensus procedure requires round 13.
"""
        + R13_RECORD,
    ),
    # ==== Ledger, the line pin: the stack's `:79-88` and `:231-244`. Lane 16P-R13A MINOR 4.
    (
        LEDGER,
        """    `util/isolated_stack.bash` (`:86-88` → `:93-95`, `:116` → `:130`, and every cited line from `:361` on +16, among
""",
        """    `util/isolated_stack.bash` (`:79-81` → `:82-84` and `:82-88` → `:89-95`, four lines inserted between them;
    `:116` → `:130`; `:231-244` → `:245-258`; and every cited line from `:361` on +16, among
""",
    ),
    (
        LEDGER,
        """(`:53` rewritten; every later line +12) (rounds 10 and 11,
    Lanes 16P-R10B, 16P-R11A and 16P-R11B).""",
        """(`:53` rewritten; every later line +12) (rounds 10, 11 and
    13, Lanes 16P-R10B, 16P-R11A, 16P-R11B and 16P-R13A).""",
    ),
    # ==== Ledger, F-CANOPY-019's status: canopy#776. Lane 16P-R13B MAJOR 3.
    (
        LEDGER,
        """second arm breaks, so the P1 stands on the manual. Not driven since segment 10. Its disposition is item 37 (Phase 16).
""",
        """second arm breaks, so the P1 stands on the manual. Not driven since segment 10. Its disposition is item 37 (Phase 16).
Since canopy#776 (2026-10-27) canopy `main` re-stages the dialog's dataset after its swap; both arms are to be
re-derived there before O18 goes to the owner (item 37; Phase 16's round 13, Lane 16P-R13B).
""",
    ),
    # ==== Ledger, item 29: the trio's guards after an owner's restart. Lane 16P-R13B NIT 6.
    (
        LEDGER,
        """(2856834, 2857489 and 2858037). A
    file there never ages""",
        """(2856834, 2857489 and 2858037; an
    owner's restart under O13 rewrites them). A
    file there never ages""",
    ),
    # ==== Ledger, item 29: which `--down` deletes a pid file under `/tmp/juniper-e2e`. Lane 16P-R13B NIT 6.
    (
        LEDGER,
        """directory resolved there (`:89`), and is deleted by the trio's own `down` (`util/isolated_stack.bash:608`). Stop a
    leg only by that pid""",
        """directory resolved there (`:89`), and is deleted by a stack `--down` whose run directory is `/tmp/juniper-e2e`
    (`util/isolated_stack.bash:608`) (round 13, Lane 16P-R13B). Stop a
    leg only by that pid""",
    ),
    # ==== Ledger, item 29: the leg restart's copy checked by content. Lane 16P-R13B MAJOR 2.
    (
        LEDGER,
        """directory, which the `up` truncates (`:64`, `:113`), and check the copy's size against the source (round 12,
    Lanes 16P-R12A and 16P-R12B); then, with such a `TMPDIR`, its `up` in the same run directory with the 2026-10-10
    launch's recorded settings and no others
""",
        """directory, which the `up` truncates (`:64`, `:113`), and check it with `cmp -s <source> <copy>`, as A9 checks
    its copies by content (rounds 12 and 13, Lanes 16P-R12A, 16P-R12B and 16P-R13B); then, with such a `TMPDIR`,
    its `up` in the same run directory with the 2026-10-10 launch's recorded settings and no others
""",
    ),
    # ==== Ledger, item 29: the copy at each leg's last stop, the demo legs' now. Lane 16P-R13B MAJOR 2 and NIT 3.
    (
        LEDGER,
        """which needs the owner's leave (O13 asks it) (rounds 9 to
    11, Lanes 16P-R9A, 16P-R9B, 16P-R10A, 16P-R10B, 16P-R11A and 16P-R11B).
""",
        """which needs the owner's leave (O13 asks it) (rounds 9 to
    11, Lanes 16P-R9A, 16P-R9B, 16P-R10A, 16P-R10B, 16P-R11A and 16P-R11B). The copy is owed at each leg's last stop
    too, and now for the two demo legs, whose logs were last written on 2026-10-27 (`:8058` at 12:33:36Z, `:8059` at
    13:53:01Z): `systemd-tmpfiles-clean` deletes a file under `/tmp` ten days after its last write, even while a leg
    holds it open (`q /tmp 1777 root root 10d`, `/usr/lib/tmpfiles.d/tmp.conf`; the data service's log went so), so
    either may go from 2026-11-06. A service leg's log, written continuously, is copied after its `down`, and a
    later `up` truncates a restarted leg's own `canopy-<port>.log`, so copy that out the same way first (round 13,
    Lane 16P-R13B).
""",
    ),
    # ==== Ledger, item 29: 8211, `TMPDIR`, and the run directory set per command, never exported. Lane 16P-R13A
    # MINOR 1; Lane 16P-R13B MINORs 2 and 3.
    (
        LEDGER,
        """    and its optional recurrence leg's 8211, which `--down` stops whatever holds it (`:596-602`; check `ss -ltnpH` for
    `:8211` first, `:556-557`), run from the juniper-ml primary checkout, with
    `JUNIPER_E2E_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-trio-2026-09-22`, the trio's own guard directory,
    never `e2e-legs-2026-10-10`: `--down` kills by port first (`:599-602`), then deletes `data/`, the data venv and""",
        """    and its optional recurrence leg's 8211, where `--down` signals only a pid `ss -ltnpH` shows, so one of the
    owner's own, and leaves a root-owned listener such as juniper-deploy's docker-proxy, whose pid `ss` does not show
    (`:213-224`, `:531-542`, `:596-602`): check `ss -ltnpH` for `:8211` first (`:556-557`), and if it shows a pid,
    set `JUNIPER_E2E_RECURRENCE_PORT` to a port `ss -ltnH` shows free (`:105`) on both commands. Run them from the
    juniper-ml primary checkout, with `TMPDIR` an existing directory it can write, outside `/tmp` and `/var/tmp`, of
    at most 75 characters, and with
    `JUNIPER_E2E_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-trio-2026-09-22`, the trio's own guard directory,
    never `e2e-legs-2026-10-10`, each set on the command itself and never exported, since
    `util/ad-hoc/2026-09-08_cascor_leg_swap.bash` reads the same variable and kills the pid in its `juniper-cascor.pid`
    (`:41`, `:43`, `:54-60`) (round 13, Lanes 16P-R13A and 16P-R13B): `--down` kills by port first (`:599-602`),
    then deletes `data/`, the data venv and""",
    ),
    # ==== Ledger, item 29: a port still held; the trio's logs copied. Lane 16P-R13B MINOR 3 and MAJOR 2.
    (
        LEDGER,
        """`--down` also deletes the
    canopy primary's `src/snapshots/snapshot_*.h5` (`:623`) (round 12, Lanes 16P-R12A and 16P-R12B); never by
""",
        """`--down` also deletes the
    canopy primary's `src/snapshots/snapshot_*.h5` (`:623`) (round 12, Lanes 16P-R12A and 16P-R12B); if a port stays
    held after `--down`, stop that listener's pid from `ss -ltnpH`, never by pattern; before the `--down`, copy the
    data service's log, deleted from `/tmp` while it serves, from its `/proc/<pid>/fd` link, and after it the trio's
    own logs, `/tmp/juniper-e2e/logs/juniper-cascor.log` and `juniper-canopy.log` (537 MB and 10.8 MB on
    2026-10-28), which `--down` leaves for `/tmp` to age out (`:604-608`), into the trio's guard directory under dated
    names such as `juniper-cascor.2026-09-22-stdout.log`, never into its `logs/`, whose files each `--up` truncates
    (`:379`, `:411`, `:521`), checking each with `cmp -s` (round 13, Lane 16P-R13B); never by
""",
    ),
    # ==== Ledger, item 29: the guard-directory rule's one exception. Lane 16P-R13A MINOR 1; Lane 16P-R13B MINOR 1.
    (
        LEDGER,
        """Point no
    stack tool's run directory at a guard directory, where""",
        """Point no
    other stack tool's run directory at a guard directory (the owner's `--down` and `--up` of the trio above are the
    one exception; round 13, Lanes 16P-R13A and 16P-R13B), where""",
    ),
    # ==== Ledger, item 37: canopy#776. Lane 16P-R13B MAJOR 3.
    (
        LEDGER,
        """The code comment above the swap says not to "reconcile" the two sites without reading point 4. Not
      driven.
""",
        """The code comment above the swap says not to "reconcile" the two sites without reading point 4. Not
      driven.
    - **Since canopy#776** (`c7846b4e`, merged 2026-10-27 00:44:30Z, for canopy#735), canopy `main` counts the swap
      as a change: the baseline keeps the sidebar's dataset (`dashboard_manager.py:6684`, `:6695` at `3f0fb949`), so
      an untouched Confirm after a swap re-stages the dataset the dialog shows, and the dialog's plan says when Confirm
      will not re-stage (`:6880`, "the restart uses the dataset already staged or loaded") and when it will (`:6912`).
      The dialog still seeds its fields and that baseline from the sidebar, so the first arm stands, disclosed but not
      named, and an edit's re-stage is announced with no word that the staged dataset is dropped. Neither the canopy
      primary (`da08414f`) nor any leg serves it: re-derive both arms on canopy `main` before O18 goes to the owner
      (round 13, Lane 16P-R13B).
""",
    ),
    # ==== h1025, Supersedes: the round-13 handoff. The handoff's owed step.
    (
        H_1025,
        """and the six round handoffs,""",
        """and the seven round handoffs,""",
    ),
    (
        H_1025,
        """`HANDOFF_2026-10-26_canopy-phase16-round10-next.md`, `HANDOFF_2026-10-26_canopy-phase16-round12-next.md` and
`HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md`, which each carry a SUPERSEDED banner.""",
        """`HANDOFF_2026-10-26_canopy-phase16-round10-next.md`, `HANDOFF_2026-10-26_canopy-phase16-round12-next.md`,
`HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md` and
`HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md`, which each carry a SUPERSEDED banner.""",
    ),
    # ==== h1025, the G5 bullet: the attribution, and round 13's refusals. Lane 16P-R13A NIT 3 and MINOR 7.
    (
        H_1025,
        """import it adds after the module's last top-level import as `ast` finds it (round 12, Lanes 16P-R12A and 16P-R12B).""",
        """import it adds after the module's last top-level import as `ast` finds it (round 12, Lane 16P-R12A's MAJOR 1; the
  totals, Lane 16P-R12B's MAJOR 4), and since round 13 it refuses three shapes that would leave a probe raising
  `NameError` (round 13, Lane 16P-R13A).""",
    ),
    # ==== h1025, the round recipe: round 13's handoff. The handoff's owed step.
    (
        H_1025,
        """its pass from
   `HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md`) (rounds 10 and 12, Lanes 16P-R10B and
   16P-R12B).""",
        """its pass from
   `HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md`, and round 13 from
   `HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md`) (rounds 10 and 12, Lanes 16P-R10B and
   16P-R12B).""",
    ),
    # ==== h1025, the G-TMP step: #2360 DIRTY since #2381. Lane 16P-R13A MINOR 2; Lane 16P-R13B MAJOR 1.
    (
        H_1025,
        """2026-10-27: #2360 merges last). Its auto-merge (squash) has been armed since 2026-10-27 19:19:55Z, and the owner
     chose on 2026-10-27 to leave it armed: it is held only while it is BEHIND, as it has been since juniper-ml#2376
     merged (2026-10-28 01:21:06Z), since `main`'s strict ruleset holds a BEHIND PR. So run no `update-branch` on it
     before this PR has merged; the owner's PR sweeper may, and if #2360 merges first, follow "If it has merged" below
     (round 12, Lanes 16P-R12A and 16P-R12B).""",
        """2026-10-27 and 2026-10-28: #2360 merges last). Its auto-merge (squash) has been armed since 2026-10-27 19:19:55Z,
     and the owner chose on 2026-10-27 to leave it armed. It was BEHIND from juniper-ml#2376's merge (2026-10-28
     01:21:06Z), and is DIRTY since juniper-ml#2381's (03:23:15Z, `c77b7be5`): its head `96c54b9f` conflicts with
     `main` in `.github/workflows/ci.yml`, `AGENTS.md` and `docs/REFERENCE.md` (`git merge-tree --write-tree
     --name-only 96c54b9f origin/main`). While it is DIRTY nothing moves it: `update-branch`, from a session or the
     owner's PR sweeper, cannot merge a conflicting branch, and the auto-merge waits; but the first resolution of
     its conflicts, by anyone, lets the auto-merge land it once its checks pass. So resolve none of its conflicts and
     run no `update-branch` on it before this PR has merged, and if #2360 merges first, follow "If it has merged"
     below (rounds 12 and 13, Lanes 16P-R12A, 16P-R12B, 16P-R13A and 16P-R13B).""",
    ),
    # ==== h1025, the G-TMP step: how #2360 is brought up to date as signed commits. Lane 16P-R13B MAJOR 1.
    (
        H_1025,
        """(by `update-branch`; GitHub reported it DIRTY
     from 2026-10-26 until its own merge of `main` at `ff6cc37d`, `96c54b9f`, at 2026-10-27 19:20:49Z, and if it is
     DIRTY again, by such a merge again: `createCommitOnBranch` makes single-parent commits only),""",
        """(by `update-branch` once it is clean; while it is
     DIRTY, never by a local merge commit, which is unsigned on this host, but either by the owner's resolution in
     GitHub's conflict editor, which commits a merge GitHub signs, as `96c54b9f` was at 2026-10-27 19:20:49Z, or by
     three GitHub-signed commits: `createCommitOnBranch` putting the merge base `ff6cc37d`'s text back in the
     conflicted hunks, `update-branch`, then clean, and `createCommitOnBranch` restoring #2360's lines beside
     `main`'s, each built from the branch's head at its step; either way `ci.yml` and `docs/REFERENCE.md` keep
     #2360's two suites and `main`'s new ones, and `AGENTS.md`'s suite count adds #2360's two to `main`'s (228 at
     `c77b7be5`); a head between those commits leaves two suites unwired, which `tests/test_ci_test_wiring_drift.py`
     fails, so the armed auto-merge cannot land it) (round 13, Lane 16P-R13B),""",
    ),
    # ==== h1025, the G-TMP step: the two stale defaults, named. Lane 16P-R13B MINOR 7.
    (
        H_1025,
        """test (`tests/test_tmp_path_literal_check.py:503-506`) fail on
     them. If it has merged, this PR's checks fail after `update-branch`: never append the allow pragma inside a pass's""",
        """test (`tests/test_tmp_path_literal_check.py:503-506`) fail on
     them. Two stale defaults #2360 does not touch still name `/tmp/juniper-e2e`: `docs/REFERENCE.md`'s Canopy E2E
     Dataset Drivers › Environment rows for `JUNIPER_E2E_CANOPY_LOG` and `JUNIPER_E2E_RUN_DIR` (`:2268-2269` at
     `c77b7be5`) and `util/ad-hoc/e2e_seg17_topology_driver.py:122`; add them to #2360 or record them as owed in its
     convention doc (nine more `util/ad-hoc/` scripts default to it, all within #2360's baseline) (round 13, Lane
     16P-R13B). If it has merged, this PR's checks fail after `update-branch`: never append the allow pragma inside
     a pass's""",
    ),
    # ==== h1025, after `wait_for_checks.py`: a PR run tests the merge ref. Lane 16P-R13A MINOR 3.
    (
        H_1025,
        """on "… is tmpfs (RAM-backed)", the run's tree predates juniper-ml#2376
     (`efab1e08`, 2026-10-28), which fixed that fixture after `main` had failed on it from `ff6cc37d` on the runner
     image ubuntu-26.04 `20261012.163.1`: bring the PR up to date, and change neither the test nor the script here
     (round 12, Lanes 16P-R12A and 16P-R12B).""",
        """on "… is tmpfs (RAM-backed)", juniper-ml#2376's fix to that fixture
     (`efab1e08`, 2026-10-28) no longer holds: a run of this PR tests its head merged into `main`'s tip, which holds
     the fix (`ci.yml` runs `push` only on `main` and `develop`, and no checkout sets `ref:`), so read `main`'s latest
     CI/CD Pipeline run, tell the owner, and change neither the test nor the script here (rounds 12 and 13, Lanes
     16P-R12A, 16P-R12B and 16P-R13A).""",
    ),
    # ==== h1025, item 29: `agile-napping-popcorn`'s copy. Lane 16P-R13B NIT 2.
    (
        H_1025,
        """it also deletes the untracked and
     ignored files, hence the copy first; the tree is not locked, so one `--force` suffices) (round 12, Lanes
     16P-R12A and 16P-R12B),""",
        """it also deletes the untracked and
     ignored files, hence the copy of its ignored `tmp/` and `logs/` first, after a check that no other untracked
     file holds work an arc still needs (round 13, Lane 16P-R13B); the tree is not locked, so one `--force` suffices)
     (round 12, Lanes 16P-R12A and 16P-R12B),""",
    ),
    # ==== h1025, item 29: which `--down` deletes a pid file under `/tmp/juniper-e2e`. Lane 16P-R13B NIT 6.
    (
        H_1025,
        """and is deleted by the trio's own `down`
     (`util/isolated_stack.bash:608`). The legs still log to""",
        """and is deleted by a stack `--down` whose
     run directory is `/tmp/juniper-e2e` (`util/isolated_stack.bash:608`; round 13, Lane 16P-R13B). The legs still
     log to""",
    ),
    # ==== h1025, item 29: the leg restart's copy checked by content. Lane 16P-R13B MAJOR 2.
    (
        H_1025,
        """     and check the copy's size against the source (round 12, Lanes 16P-R12A and 16P-R12B); then, with `TMPDIR` an
""",
        """     and check it with `cmp -s <source> <copy>`, as A9 checks its copies by content (rounds 12 and 13, Lanes 16P-R12A,
     16P-R12B and 16P-R13B); then, with `TMPDIR` an
""",
    ),
    # ==== h1025, item 29: the copy at each leg's last stop, the demo legs' now. Lane 16P-R13B MAJOR 2 and NIT 3.
    (
        H_1025,
        """which needs the owner's leave (O13 asks
     it). After a stop, check `ss -ltnH`""",
        """which needs the owner's leave (O13 asks
     it). The copy is owed at each leg's last stop too, and now for the two demo legs, whose logs were last written
     on 2026-10-27 (`:8058` at 12:33:36Z, `:8059` at 13:53:01Z): `systemd-tmpfiles-clean` deletes a file under `/tmp`
     ten days after its last write, even while a leg holds it open (`/usr/lib/tmpfiles.d/tmp.conf`), so either may go
     from 2026-11-06; a service leg's log, written continuously, is copied after its `down`, and a later `up`
     truncates a restarted leg's own log, so copy that out the same way first (round 13, Lane 16P-R13B). After a
     stop, check `ss -ltnH`""",
    ),
    # ==== h1025, the kill rule: the guard-directory rule's one exception. Lane 16P-R13A MINOR 1.
    (
        H_1025,
        """     and point no stack tool's run directory at a guard directory, where `util/ad-hoc/2026-09-08_cascor_leg_swap.bash`
     and `util/ad-hoc/e2e_f039_relaunch_canopy.bash` kill the pid they find.""",
        """     and point no other stack tool's run directory at a guard directory (the owner's `--down` and `--up` of the trio
     below are the one exception; round 13, Lanes 16P-R13A and 16P-R13B), where
     `util/ad-hoc/2026-09-08_cascor_leg_swap.bash` and `util/ad-hoc/e2e_f039_relaunch_canopy.bash` kill the pid they
     find.""",
    ),
    # ==== h1025, the trio's stop or restart: 8211, `TMPDIR`, the run directory per command. Lane 16P-R13A MINOR 1;
    # Lane 16P-R13B MINORs 2 and 3.
    (
        H_1025,
        """ports, the trio's 8051, 8202 and 8101 and its optional recurrence leg's 8211, which `--down` stops whatever holds
     it (`:596-602`; check `ss -ltnpH` for `:8211` first, `:556-557`), run from the juniper-ml primary checkout, with
     `JUNIPER_E2E_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-trio-2026-09-22`, the trio's own guard
     directory, never `e2e-legs-2026-10-10`: `--down` kills by port first (`:599-602`), then deletes `data/`, the data""",
        """ports, the trio's 8051, 8202 and 8101 and its optional recurrence leg's 8211, where `--down` signals only a pid
     `ss -ltnpH` shows, so one of the owner's own, and leaves a root-owned listener such as juniper-deploy's
     docker-proxy, whose pid `ss` does not show (`:213-224`, `:531-542`, `:596-602`): check `ss -ltnpH` for `:8211`
     first (`:556-557`), and if it shows a pid, set `JUNIPER_E2E_RECURRENCE_PORT` to a port `ss -ltnH` shows free
     (`:105`) on both commands. Run them from the juniper-ml primary checkout, with `TMPDIR` an existing directory it
     can write, outside `/tmp` and `/var/tmp`, of at most 75 characters (O13; item 29's ledger text gives why), and
     with `JUNIPER_E2E_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-trio-2026-09-22`, the trio's own guard
     directory, never `e2e-legs-2026-10-10`, each set on the command itself and never exported, since
     `util/ad-hoc/2026-09-08_cascor_leg_swap.bash` reads the same variable and kills the pid in its
     `juniper-cascor.pid` (`:41`, `:43`, `:54-60`) (round 13, Lanes 16P-R13A and 16P-R13B): `--down` kills by
     port first (`:599-602`), then deletes `data/`, the data""",
    ),
    # ==== h1025, the trio's stop or restart: a port still held; the trio's logs copied. Lane 16P-R13B MINOR 3 and
    # MAJOR 2.
    (
        H_1025,
        """`--down` also deletes the canopy primary's `src/snapshots/snapshot_*.h5` (`:623`) (round 12, Lanes
     16P-R12A and 16P-R12B); never by
""",
        """`--down` also deletes the canopy primary's `src/snapshots/snapshot_*.h5` (`:623`) (round 12, Lanes
     16P-R12A and 16P-R12B); if a port stays held after `--down`, stop that listener's pid from `ss -ltnpH`, never
     by pattern; before the `--down`, copy the data service's log, deleted from `/tmp` while it serves, from its
     `/proc/<pid>/fd` link, and after it the trio's own logs, `/tmp/juniper-e2e/logs/juniper-cascor.log` and
     `juniper-canopy.log` (537 MB and 10.8 MB on 2026-10-28), which `--down` leaves for `/tmp` to age out
     (`:604-608`), into the trio's guard directory under dated names such as `juniper-cascor.2026-09-22-stdout.log`,
     never into its `logs/`, whose files each `--up` truncates (`:379`, `:411`, `:521`), checking each with
     `cmp -s` (round 13, Lane 16P-R13B); never by
""",
    ),
    # ==== h1025, step 6: F-CANOPY-019 and canopy#776. Lane 16P-R13B MAJOR 3.
    (
        H_1025,
        """   - F-CANOPY-019: the dialog shows one dataset and Confirm applies the staged one, even after §5.6.1 point 4's swap,
     and an edit silently drops the staged dataset. A fix leaves point 4's ruling standing; an acceptance re-opens""",
        """   - F-CANOPY-019, by the source at `afed03f0`: the dialog shows one dataset and Confirm applies the staged one,
     even after §5.6.1 point 4's swap, and an edit silently drops the staged dataset. canopy#776 (2026-10-27) has
     since fixed the swap case on canopy `main` (item 37; round 13, Lane 16P-R13B). A fix leaves point 4's ruling
     standing; an acceptance re-opens""",
    ),
    # ==== h1025, Git state: canopy `main`'s head. Lane 16P-R13B MINOR 6.
    (
        H_1025,
        """- **juniper-canopy.** `main` was `afed03f0` at the port, and is `da08414f` (canopy#764, gitleaks only) since
  2026-10-25 22:35Z. The two 2026-10-10 verify worktrees remain.""",
        """- **juniper-canopy.** `main` was `afed03f0` at the port, `da08414f` (canopy#764, gitleaks only) from 2026-10-25
  22:35Z, and `3f0fb949` since 2026-10-27 22:58:55Z, six commits later, canopy#776 (the restart dialog, item 37)
  among them; the canopy primary, the trio canopy's source, is still at `da08414f` (O13's to pull) (round 13, Lane
  16P-R13B). The two 2026-10-10 verify worktrees remain.""",
    ),
    # ==== h1025, Changed: the round-13 handoff. The handoff's owed step.
    (
        H_1025,
        """`HANDOFF_2026-10-26_canopy-phase16-round12-next.md` and
    `HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md` (new; each SUPERSEDED by this file);""",
        """`HANDOFF_2026-10-26_canopy-phase16-round12-next.md`,
    `HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md` and
    `HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md` (new; each SUPERSEDED by this file);""",
    ),
    # ==== h1025, Changed: the parent's changes, in full. Lane 16P-R13B MINOR 5.
    (
        H_1025,
        """the Documents of record, A2's landing line, A9's holds, the verification
    block's triage comment,""",
        """the Documents of record, A1's note on
    `util/ad-hoc/2026-09-23_a_n2_stack.bash`, A2's landing lines, A9's copy-first step, its canopy procedure's steps
    and its holds, C1's copy-first step, the verification block's triage comment and its C1 comment (round 13, Lane
    16P-R13B),""",
    ),
    # ==== The parent's A9: the copy check, and the in-use condition. Lane 16P-R13A NIT 2; Lane 16P-R13B NIT 1.
    (
        H_PARENT,
        """check each copy before the removal (`diff -rq <source> <copy>` prints nothing) (round 12 of Phase 16's review):""",
        """check each copy before the removal (`diff -rq <source> <copy>` prints nothing for a directory copied whole, and
`cmp -s` passes for a file copied alone), and remove a worktree only once no work arc uses it (rounds 12 and 13 of
Phase 16's review):""",
    ),
    # ==== The parent's O13: 8211, `TMPDIR`, the run directory per command, the deletions, a port still held, the
    # logs. Lane 16P-R13A MINOR 1; Lane 16P-R13B MINORs 2 and 3 and MAJOR 2.
    (
        H_PARENT,
        """the trio's and `:8211` (`util/isolated_stack.bash:596-602`; check `ss -ltnpH` for `:8211` first), run from the juniper-ml primary
checkout with `JUNIPER_E2E_RUN_DIR` the trio's guard directory `~/.local/state/juniper-experiments/e2e-trio-2026-09-22`, never
`e2e-legs-2026-10-10` (its `--down` then retires the trio's three guards after its port kills, and its `--up` writes the new pids under
their names, `:607-608`, `:380`, `:412`, `:522`), and `--up` only once `ss -ltnH` shows the trio's ports free (`--down` does not wait,
`:538`) (rounds 5 to 12 of Phase 16's review).""",
        """the trio's and `:8211` (`util/isolated_stack.bash:596-602`), where `--down` signals only a pid `ss -ltnpH` shows, one of the owner's
own, and leaves a root-owned listener such as juniper-deploy's docker-proxy (`:213-224`, `:531-542`): check `ss -ltnpH` for `:8211`
first, and if it shows a pid, set `JUNIPER_E2E_RECURRENCE_PORT` to a free port (`:105`) on both commands; run from the juniper-ml
primary checkout with `TMPDIR` an existing directory it can write, outside `/tmp` and `/var/tmp`, of at most 75 characters, and with
`JUNIPER_E2E_RUN_DIR` the trio's guard directory `~/.local/state/juniper-experiments/e2e-trio-2026-09-22`, set on each command and
never exported (`util/ad-hoc/2026-09-08_cascor_leg_swap.bash:41`, `:43`, `:54-60` reads it and kills the pid in its
`juniper-cascor.pid`), never `e2e-legs-2026-10-10` (its `--down` then retires the trio's three guards after its port kills and deletes
the data store and venv there, `:607-608`, and the canopy primary's `src/snapshots/snapshot_*.h5`, `:623`, and its `--up` writes the
new pids under their names, `:380`, `:412`, `:522`), and `--up` only once `ss -ltnH` shows the trio's ports free (`--down` does not
wait, `:538`; if one stays held, stop that listener's pid from `ss -ltnpH`, never by pattern); before the `--down`, copy the data
service's log, deleted from `/tmp` while it serves, from its `/proc/<pid>/fd` link, and after it the trio's logs from
`/tmp/juniper-e2e/logs/` into that directory under dated names, never into its `logs/`, whose files each `--up` truncates, checking each
with `cmp -s` (rounds 5 to 13 of Phase 16's review).""",
    ),
    # ==== The parent's O18: canopy#776. Lane 16P-R13B MAJOR 3.
    (
        H_PARENT,
        """model-primary-by-clearing bind this site too?" (`notes/JUNIPER_2026-06-17_JUNIPER-CANOPY_MODEL-DATASET-SELECTION-DESIGN.md`).""",
        """model-primary-by-clearing bind this site too?" (`notes/JUNIPER_2026-06-17_JUNIPER-CANOPY_MODEL-DATASET-SELECTION-DESIGN.md`).
canopy#776 (2026-10-27) has since changed the swap on canopy `main`, so that an untouched Confirm after it re-stages the dataset shown:
re-derive both arms there before asking (item 37; round 13 of Phase 16's review).""",
    ),
    # ==== The round-10 handoff's banner: rounds 10 and 11. Lane 16P-R13A NIT 1.
    (
        H_R10,
        """Session `8f251e5a-b99a-4166-a0bc-57ef62ceceed` ran round 10 from this file on 2026-10-26 (Phase
> 16's Consensus record, in `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`); its lanes' scratch is
> in this worktree's gitignored `tmp/phase16-round10/`. Each later round follows h1025's Remaining step 1. Of its owner""",
        """Session `8f251e5a-b99a-4166-a0bc-57ef62ceceed` ran rounds 10 and 11 from this file on 2026-10-26
> (Phase 16's Consensus record, in `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`); their lanes'
> scratch is in this worktree's gitignored `tmp/phase16-round10/` and `tmp/phase16-round11/` (round 13, Lane
> 16P-R13A). Each later round follows h1025's Remaining step 1. Of its owner""",
    ),
    # ==== The round-12 pass handoff's banner: #2360 DIRTY since #2381. Lane 16P-R13A MINOR 2.
    (
        H_R12P,
        """and #2360 is BEHIND (round 12's record; h1025's G-TMP step).""",
        """and #2360 was BEHIND from #2376's merge until juniper-ml#2381's
> (2026-10-28 03:23:15Z), and is DIRTY since (round 13's record; h1025's G-TMP step).""",
    ),
    # ==== The PR body draft: F-CANOPY-019 and canopy#776. Lane 16P-R13B MAJOR 3.
    (
        PR_DRAFT,
        """§5.6.1 point 4's premise turns out to be false in the code as well.""",
        """§5.6.1 point 4's premise turns out to be false in that code as well; canopy#776 has since fixed its swap case on canopy `main` (item 37).""",
    ),
    # ==== The PR body draft: the trio's run directory per command, and its logs. Lane 16P-R13A MINOR 1; Lane
    # 16P-R13B MAJOR 2.
    (
        PR_DRAFT,
        """run from the juniper-ml primary checkout with the trio's own guard directory as the run directory, never the legs', and `--up` only once the trio's ports are free (O13).""",
        """run from the juniper-ml primary checkout with the trio's own guard directory as the run directory, set on each command and never exported, never the legs', `--up` only once the trio's ports are free, and the trio's logs copied out of `/tmp` around the `--down` (O13).""",
    ),
    # ==== The PR body draft: the round-13 handoff. The handoff's owed step.
    (
        PR_DRAFT,
        """`HANDOFF_2026-10-26_canopy-phase16-round12-next.md` and `HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md` (new; each SUPERSEDED by it);""",
        """`HANDOFF_2026-10-26_canopy-phase16-round12-next.md`, `HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md` and
    `HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md` (new; each SUPERSEDED by it);""",
    ),
    # ==== The PR body draft: the parent's changes, in full. Lane 16P-R13B MINOR 5.
    (
        PR_DRAFT,
        """the Documents of record, A2's landing line, A9's holds, the verification block's triage comment,""",
        """the Documents of record, A1's note on `util/ad-hoc/2026-09-23_a_n2_stack.bash`, A2's landing lines, A9's copy-first step,
    its canopy procedure's steps and its holds, C1's copy-first step, the verification block's triage comment and its C1 comment,""",
    ),
    # ==== The PR body draft: the G5 tool's refusals. Lane 16P-R13A MINOR 7.
    (
        PR_DRAFT,
        """since round 12 it places the import it adds by `ast`)""",
        """since round 12 it places the import it adds by `ast`, and since round 13 it refuses three shapes that would leave a probe raising `NameError`)""",
    ),
    # ==== The probe-archive record, round 12: the memory script not archived. Lane 16P-R13A MINOR 6.
    (
        ARCHIVE_RUNS,
        """  common brief, which lands itself and was edited by hand at launch, so no record rests on the script.
""",
        """  common brief, which lands itself and was edited by hand at launch, so no record rests on the script. Nor is
  `tmp/phase16-round12/orch/memory_update_r12.py`, which, like `memory_index_update.py`, edits the auto-memory outside
  the repository and measures nothing (recorded in round 13, Lane 16P-R13A).
""",
    ),
    # ==== The probe-archive record: round 12's rebuild check archived; round 13's run. Lane 16P-R13A MINOR 6; the
    # handoff's step 2.
    (
        ARCHIVE_RUNS,
        """  rebuild exactly (`rewrite(reverse(f)) == f`, by `tmp/phase16-round12/orch/g5_ast_rebuild_check.py`).""",
        """  rebuild exactly (`rewrite(reverse(f)) == f`, by `tmp/phase16-round12/orch/g5_ast_rebuild_check.py`, archived in
  round 13 as `util/ad-hoc/2026-10-28_phase16_r12_o_g5_ast_rebuild_check.py`: Lane 16P-R13A's MINOR 6).

## Round 13 (archived 2026-10-28)

- **Lanes:** `a` = Lane 16P-R13A, `b` = Lane 16P-R13B.
- **Blob listings:** round 12's, and juniper-ml `cc2bd0ba`.
- **Excludes:**
  - lane `a`: `arch30/*`, `arch_p12/*`, `arch_r1_11/*`, `canary/*` (a deliberate prescreen control), `full4d/*`,
    `fullcc2/*`, `p16tools/*`, `tools/*`, `replay/*`, `want/*`, and its copies `canopy_main_*.py`,
    `canopy_security_*.py`, `p06_4d.py`, `p06_cc2.py` and `pass_r12.py`;
  - lane `b`: `canopy/*`, `tools/*`, `freeze/*`, `gh/*`, `mt/*`, and its copy `r12_pass.py`.
- **Printed:** `TOTAL archive=29 left-out-copies=0 excluded=6287 refused=0`, as its dry run had.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 6,287 excluded, 6,283
  are copies the listings recognise, and 4 are not: lane `a`'s canary, `canary/canary_prescreen.py`, and three exact
  copies, by blob id, of files no listing covers: #2360's checker at `96c54b9f` (lane `a`'s `tools/gtmp_96c5.py` and
  lane `b`'s `tools/tmp_path_literal_check_96c54b9f.py`) and canopy's `src/frontend/dashboard_manager.py` at
  `3f0fb949` (lane `b`'s `canopy/dm_3f0f.py`).
- **Fixed:** 4 predicted alerts in 3 files: lane `b`'s `p02` (an unused local, `typ` renamed `_typ`), and the
  orchestrator's `line_map.py` (2) and `main_commits_vs_2360.py` (1), each an `open()` outside a `with`; the
  prescreen is then silent on all 33 new files.
- **G5:** no probe holds a home-directory literal (0 lines in the 33 files and the G5 tool).
- **G-TMP:** 0 lines in the 33 files and the G5 tool, by #2360's checker at its head `96c54b9f`, with that head's
  baseline.
- **Markers:** no probe holds a whole `detect-private-key` marker, and the email and secret scan finds nothing in
  the 33.
- **The orchestrator's own scripts:** its three `.py` scripts in `tmp/phase16-round13/orch/`, `g5_shapes_probe.py`,
  `line_map.py` and `main_commits_vs_2360.py`, archived by the same wrapper as round 13's lane `o`, as
  `util/ad-hoc/2026-10-28_phase16_r13_o_*.py`, from a scratch directory of their own, `tmp/phase16-round13/o/` (its
  `blobs` a link to round 13's): `TOTAL archive=3 left-out-copies=0 excluded=1 refused=0`, leaving out
  `canopy_dm_3f0fb949.py`, canopy's `dashboard_manager.py` at `3f0fb949`. Round 12's `g5_ast_rebuild_check.py` is
  archived as round 12's lane `o`, from `tmp/phase16-round13/o12/`: `TOTAL archive=1 left-out-copies=0 excluded=2
  refused=0`, leaving out the checker copy and `memory_update_r12.py`.
- **The G5 tool**, changed in round 13 (Lane 16P-R13A's MINOR 7): it refuses a needle line inside a multi-line
  string, `Path` imported only under another name, and a module-level use of `Path` before the module's last
  top-level import, each of which had compiled and round-tripped but raised `NameError` when run
  (`g5_shapes_probe.py`); its self-test passes 17 of 17, and all 83 files carrying its marker still rebuild exactly,
  by round 12's check.""",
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
