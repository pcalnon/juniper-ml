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
"""Round 9's corrections to the canopy E2E ledger's Phase 16 (the port), replayable from the frozen commit ``76d5f2c7``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it (round 9's
reports: ``reports/e2e-canopy-2026-09-02/consensus/2026-10-26_validator_reports_phase16_port_round9.md``). Every
figure, quote and source line was re-derived by the orchestrator before use: the launcher's ``:67-70`` ("already
up"), ``:77-78`` and ``:97`` (its defaults), ``:109`` (the build date) and ``:122-127`` (the health loop); the legs
README's ``:25-26``; Python 3.14's ``multiprocessing/util.py`` socket-path fallback (``len(TMPDIR) + 28 >= 108`` falls
back to ``/tmp``); ``util/ad-hoc/restart_leg_preserving_env.py``, which writes no pid file; the stack's ``:557-576``;
``util/ad-hoc/e2e_canopy_leg_restart.bash``'s ``:36``, ``:38`` and ``:50-52``;
``util/ad-hoc/2026-09-08_cascor_leg_swap.bash:41-43``; ``util/ad-hoc/e2e_f039_relaunch_canopy.bash:37``;
``util/ad-hoc/2026-08-10_ea_finish_cells.bash:50-52``; A1's example wrapper's ``:49-50``; the link checker's ``rglob``
(``juniper-doc-tools/juniper_doc_tools/check_doc_links.py:191``) and the hook's arguments
(``.pre-commit-config.yaml:264-284``); and the G-TMP exposure, 222 lines in 84 files at ``76d5f2c7``, by running
juniper-ml#2360's checker against this branch.

Not part of this pass: the probe archiver's docstring and the pre-commit helper's (its reason for ``git add -A``, and
the link-check skip); round 9's 21 archived probes, two edited by the CodeQL fixer, six rewritten for gate G5 by its
tool and one by hand; its report archive; and its briefs. Run from the juniper-ml worktree root on a tree whose files
equal ``76d5f2c7``'s:

    python3 util/ad-hoc/2026-10-26_phase16_ledger_round9_corrections.py [--check]

``--check`` reports whether every substitution matches once, in order, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
H_1025 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"
H_PARENT = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md"
H_1021 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md"
H_R6 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-round6-next.md"
H_R8 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-26_canopy-phase16-round8-next.md"
PR_DRAFT = "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md"
ARCHIVE_RUNS = "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md"

SUBS = [
    # ==== Ledger, the instruments: the G5 rewrite's later rounds and the archiver's scratch. Lane 16P-R9A MAJOR 3,
    # NIT 3; Lane 16P-R9B NIT 1.
    (
        LEDGER,
        """    forms, a trailing `/`, the marker and import lines, a refusal and the round trip.""",
        """    forms, a trailing `/`, the marker and import lines, a refusal and the round trip. In round 8 it also rewrote 7
    assignments in six of that round's lane `b` probes, and in round 9 6 assignments in six of that round's, whose
    scratch paths were under the home directory; a seventh round-9 probe, whose literal is in a chained call the tool
    refuses, was edited by hand and says so (round 9, Lane 16P-R9A).""",
    ),
    (
        LEDGER,
        """  - `util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py`, which copies a round's lane probes out of tmpfs, leaving""",
        """  - `util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py`, which copies a round's lane probes out of the lanes'
    scratch (tmpfs to round 7), leaving""",
    ),
    # ==== Ledger, round 8's record: what it did outside its pass. Lane 16P-R9A MAJORs 1 to 3; Lane 16P-R9B MINOR 1.
    (
        LEDGER,
        """  - Their own probes are archived as `util/ad-hoc/2026-10-26_phase16_r8_{a,b}_*.py` (28 files: 20 and 8); the one
    CodeQL alert the prescreen predicted on them is fixed (1 rename). Lane `b`'s one bash control is not archived (the
    archiver takes `.py` only).""",
        """  - Their own probes are archived as `util/ad-hoc/2026-10-26_phase16_r8_{a,b}_*.py` (28 files: 20 and 8); the one
    CodeQL alert the prescreen predicted on them is fixed (1 rename). Six of lane `b`'s (`p02` to `p06` and `p09`),
    whose scratch path is under the home directory from this round, failed gate G5 and are rewritten by
    `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py` (7 assignments; `--reverse` restores each as
    archived). Lane `b`'s one bash control is not archived (the archiver takes `.py` only). Its pre-commit run skipped
    the link check (`SKIP=juniper-check-doc-links`), which walks the directory tree and fails on the lanes' scratch
    under `tmp/`; `juniper-check-doc-links` with the hook's arguments and `--exclude tmp` passed on 1,651 files
    (recorded in round 9, Lanes 16P-R9A and 16P-R9B).""",
    ),
    (
        LEDGER,
        """    - outside the pass: the probe archiver's header says "scratch path", not "tmpfs scratch path", from round 8 on,
      and is unchanged for rounds 1 to 7 (Lane 16P-R8A's MINOR 1); `HANDOFF_2026-10-26_canopy-phase16-round8-next.md`
      lands with a SUPERSEDED banner.""",
        """    - outside the pass: the probe archiver's header says "scratch path", not "tmpfs scratch path", from round 8 on,
      and is unchanged for rounds 1 to 7 (Lane 16P-R8A's MINOR 1); a fifth gate helper,
      `util/ad-hoc/2026-10-26_phase16_orchestrator_precommit_files.py`, which runs pre-commit over a file of paths and
      keeps its output (recorded in round 9, Lanes 16P-R9A and 16P-R9B); and
      `HANDOFF_2026-10-26_canopy-phase16-round8-next.md` lands with a SUPERSEDED banner.""",
    ),
    # ==== Ledger, item 29. Lane 16P-R9B MAJORs 1, 3 and 4, MINOR 3; Lane 16P-R9A MINORs 1 and 2, NIT 5.
    (
        LEDGER,
        """    of `/tmp`, so the launcher's default `down` cannot stop them. Since 2026-10-26 19:26:55Z, after this phase's freeze,
    each listener's pid is in a guard file under the experiment root,""",
        """    of `/tmp`, so the launcher's default `down` cannot stop them. Since 2026-10-26 19:26:55Z, after round 7's freeze
    (`33d3605e`), each listener's pid is in a guard file under the experiment root,""",
    ),
    (
        LEDGER,
        """    listeners have theirs in `e2e-trio-2026-09-22/juniper-{data,cascor,canopy}.pid` (2856834, 2857489 and 2858037). A
    file there never ages, and every reaper run whose `JUNIPER_EXP_RUN_ROOT` is unset or names that root reads it (the
    reaper's `:88`); one under `/tmp/juniper-e2e` aged out, was read only by a run whose run directory resolved there
    (`:89`), and is deleted by the trio's own `down` (`util/isolated_stack.bash:608`). Stop a leg only by that pid, with
    the launcher's `down` and `CANOPY_VERIFY_RUN_DIR` set to that directory (rounds 4 to 8, Lanes 16P-R4B, 16P-R5A,
    16P-R5B, 16P-R7B, 16P-R8A and 16P-R8B). The trio's data service's venv under `/tmp/juniper-e2e` still holds no
    file. The owner's directive of 2026-10-26 forbids any file under `/tmp`, yet the trio and the legs still write
    there: the trio's data service runs in `/tmp/juniper-e2e`, its cascor's and canopy's logs grow in
    `/tmp/juniper-e2e/logs/` (the cascor's past 505 MB on 2026-10-26), and the legs log to
    `/tmp/juniper-e2e/canopy-<port>.log` (the launcher's `:64`). Only a stop, or a restart with its run directory
    outside `/tmp`, ends a server's writes there: the trio's is O13's; a leg's is to restart it from its worktree with
    `CANOPY_VERIFY_RUN_DIR` under the experiment root before item 35 uses it, or to stop it once its drives are done.
    Before item 35 uses a leg, before stopping one, and before any run of the reaper or of its callers (the
    service-smoke and ui-test-author skills' teardowns, `util/ad-hoc/2026-08-10_ea_finish_cells.bash`), check that each
    guard's first line is still the pid `ss -ltnpH` shows for its port, and that the reaper's `--dry-run` prints
    PROTECT for the cascor and each leg: a listener restarted since has a pid no guard names. While the trio or a leg
    is up, run nothing that kills by pattern or by port, which no guard stops: `util/kill_all_pythons.bash`,
    `util/juniper_worker_kill.bash`, `util/isolated_stack.bash --down` on its default ports (`:599-602`) and
    `util/ad-hoc/e2e_f037_ab_premerge_leg.bash down` (`fuser -k` on `:8052` by default, `:27`, `:84`) (rounds 5 to 8,
    Lanes 16P-R5B, 16P-R6A, 16P-R6B, 16P-R7A, 16P-R7B, 16P-R8A and 16P-R8B);""",
        """    listeners have theirs in `e2e-trio-2026-09-22/juniper-{data,cascor,canopy}.pid` (2856834, 2857489 and 2858037). A
    file there never ages, and every reaper run whose `JUNIPER_EXP_RUN_ROOT` names that root, or is unset with `HOME`
    set, reads it (the reaper's `:88`); one under `/tmp/juniper-e2e` aged out, was read only by a run whose run
    directory resolved there (`:89`), and is deleted by the trio's own `down` (`util/isolated_stack.bash:608`). Stop a
    leg only by that pid, with the launcher's `down` and `CANOPY_VERIFY_RUN_DIR` set to that directory (rounds 4 to 9,
    Lanes 16P-R4B, 16P-R5A, 16P-R5B, 16P-R7B, 16P-R8A, 16P-R8B and 16P-R9A). The trio's data service's venv under
    `/tmp/juniper-e2e` still holds no file. The owner's directive of 2026-10-26 forbids any file under `/tmp`, yet the
    trio and the legs still write there: the trio's data service runs in `/tmp/juniper-e2e`, its cascor's and canopy's
    logs grow in `/tmp/juniper-e2e/logs/` (the cascor's past 505 MB on 2026-10-26), and the legs log to
    `/tmp/juniper-e2e/canopy-<port>.log` (the launcher's `:64`). Only a stop, or a restart whose run directory is a
    fixed one under the experiment root and whose `TMPDIR` is outside `/tmp` and under 80 characters (else cascor's
    forkserver sockets fall back to `/tmp`), ends a server's writes there: truncating or deleting a log ends nothing,
    since each server writes through the descriptor its launch opened (the data service's `logs/juniper-data.log` is
    gone while it still serves). The trio's is O13's. A leg's is a restart before item 35 uses it, from its worktree:
    first its `down` with `CANOPY_VERIFY_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10` (an `up`
    exits 0 as "already up" while the guard's pid lives, the launcher's `:67-70`, and an `up` elsewhere takes the old
    leg's health answer for its own, `:122-127`), then its `up` in that directory with the environment it was launched
    with, which the launcher otherwise fills with the trio's backends (`:77-78`, `:97`): for `:8058` and `:8059`,
    `CANOPY_VERIFY_DEMO_MODE=1` and both service URLs at `http://127.0.0.1:9`
    (`reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md:25-26`). Stopping a leg only once its drives are done
    keeps its log under `/tmp` while they run, which needs the owner's leave (round 9, Lanes 16P-R9A and 16P-R9B).
    Before item 35 uses a leg, before stopping or restarting one, and before any run of the reaper or of its callers
    (the service-smoke and ui-test-author skills' teardowns, `util/ad-hoc/2026-08-10_ea_finish_cells.bash`), check, in
    the environment the run will have (the reaper's roots come from `JUNIPER_EXP_RUN_ROOT`, `HOME`,
    `JUNIPER_E2E_RUN_DIR` and `TMPDIR`, `:88-89`, and its dry run prints none), that each guard's first line is the pid
    `ss -ltnpH` shows for its port, and that `--dry-run` prints PROTECT for every Juniper server then up whose command
    line the filter matches (`:161`), the trio's cascor, each leg and each process item 35 has started, and WOULD REAP
    for none of them; repeat it before each pass of a caller that reaps more than once
    (`util/ad-hoc/2026-08-10_ea_finish_cells.bash:50-52`). While the trio or a leg is up, run nothing that kills by
    pattern or by port, which no guard stops: `util/kill_all_pythons.bash`, `util/juniper_worker_kill.bash`,
    `util/isolated_stack.bash --down` on its default ports (`:599-602`), `util/isolated_stack.bash --up` on its default
    ports (it pre-checks only `:8211`, and a failed bring-up runs `--down`, `:557-576`),
    `util/ad-hoc/e2e_f037_ab_premerge_leg.bash down` (`fuser -k` on `:8052` by default, `:27`, `:84`) and
    `util/ad-hoc/e2e_canopy_leg_restart.bash` (it stops the `:8051` listener by default, `:36`, `:50-70`); and point no
    stack tool's run directory at a guard directory, where `util/ad-hoc/2026-09-08_cascor_leg_swap.bash` and
    `util/ad-hoc/e2e_f039_relaunch_canopy.bash` kill the pid they find (rounds 5 to 9, Lanes 16P-R5B, 16P-R6A, 16P-R6B,
    16P-R7A, 16P-R7B, 16P-R8A, 16P-R8B and 16P-R9B);""",
    ),
    # ==== Ledger, item 35's cascor. Lane 16P-R9B MINOR 2.
    (
        LEDGER,
        """      cascor through a wrapper that refuses its defaults and sets `JUNIPER_E2E_RUN_DIR` to a fixed directory under the
      experiment root, `~/.local/state/juniper-experiments/<dir>`, never under `/tmp` (the owner's directive,
      2026-10-26): the pid files the stack writes there (`util/isolated_stack.bash:380`, `:412`, `:522`) guard it from
      every reaper run that reads that root (`util/reap_pytest_orphans.bash:88`). The parent's § Context A1 names such a
      wrapper, but its example, `util/ad-hoc/2026-09-23_a_n2_stack.bash`, puts the run directory in a `/tmp` scratchpad
      (`:42`, `:49`), outside both directories the reaper scans, so not as it stands. Guard every other Juniper process
      item 35 starts the same way before any reaper run: its pid in a file under the experiment root, which the
      launcher writes when `CANOPY_VERIFY_RUN_DIR` names a directory there
      (`util/ad-hoc/2026-09-04_canopy_verify_instance.bash:53`, `:114`); a leg on dash 4.4.1 or the 0.9.0 wheel needs a
      launch of its own, since the launcher runs `JuniperCanopy1`'s python (`:113`) (rounds 4 and 8, Lanes 16P-R4B,
      16P-R8A and 16P-R8B).""",
        """      cascor through a wrapper that refuses its defaults and sets `JUNIPER_E2E_RUN_DIR` to a fixed directory of its own
      under the experiment root, `~/.local/state/juniper-experiments/<dir>`, never `e2e-trio-2026-09-22` or
      `e2e-legs-2026-10-10` (its `--down` deletes `*.pid` there, `util/isolated_stack.bash:608`) and never under `/tmp`
      (the owner's directive, 2026-10-26), with ports clear of the trio's and the legs' (8051 to 8053, 8058, 8059, 8101
      and 8202), since `--down` and a failed `--up` kill by port: the pid files the stack writes there (`:380`, `:412`,
      `:522`) guard it from every reaper run that reads that root (`util/reap_pytest_orphans.bash:88`), and it starts its
      own data service and canopy too (`:567-570`). The parent's § Context A1 names such a wrapper, but its example,
      `util/ad-hoc/2026-09-23_a_n2_stack.bash`, hard-sets its run and project directories under a `/tmp` scratchpad
      (`:42`, `:49-50`), outside both directories the reaper scans, so not as it stands. Guard every other Juniper
      process item 35 starts the same way before any reaper run: its pid in a file under the experiment root, which the
      launcher writes when `CANOPY_VERIFY_RUN_DIR` names a directory there
      (`util/ad-hoc/2026-09-04_canopy_verify_instance.bash:53`, `:114`); a leg on dash 4.4.1 or the 0.9.0 wheel needs a
      launch of its own, since the launcher runs `JuniperCanopy1`'s python (`:113`): write its pid to a file under the
      experiment root, or run it from a venv there, whose command line the reaper protects (the reaper's `:113-117`)
      (rounds 4, 8 and 9, Lanes 16P-R4B, 16P-R8A, 16P-R8B and 16P-R9B).""",
    ),
    # ==== Ledger, item 35: the data note's attribution (Lane 16P-R9A NIT 4) and a restarted leg (Lane 16P-R9B MAJOR 1).
    (
        LEDGER,
        """      (`util/isolated_stack.bash:378`, `:604-607`), a write the parent's § Context A4 forbids a leg (rounds 7 and 8,
      Lanes 16P-R7B and 16P-R8B).""",
        """      (`util/isolated_stack.bash:378`, `:604-607`), a write the parent's § Context A4 forbids a leg (rounds 7 and 8,
      Lanes 16P-R7B, 16P-R8A and 16P-R8B).""",
    ),
    (
        LEDGER,
        """    - **dash 4.4.1**, which canopy's lock ships. Every page in this arc's pacer checks ran 4.2.0.""",
        """    - **dash 4.4.1**, which canopy's lock ships. Every page in this arc's pacer checks ran 4.2.0.
    - **A restarted leg.** A leg restarted from its worktree (item 29) serves the same tree if the worktree is still
      clean and detached at its commit, but it is not the 2026-10-10 process: it loads `JuniperCanopy1` as installed at
      the restart (those pages ran dash 4.2.0), starts its in-process state afresh, and re-stamps its build date (the
      launcher's `:109`). Record each leg's start time and dash version beside each drive (round 9, Lane 16P-R9B).""",
    ),
    # ==== Ledger, round 9's record (new).
    (
        LEDGER,
        """  - **Round 8 changed owed actions** (the reaper rule's end, O13, item 29's legs and item 35's guards), so §4 of the
    consensus procedure requires round 9.""",
        """  - **Round 8 changed owed actions** (the reaper rule's end, O13, item 29's legs and item 35's guards), so §4 of the
    consensus procedure requires round 9.
- **Round 9** (2026-10-26): two lanes on the frozen local commit `76d5f2c7`, briefed on round 8's pass and what came
  with it, and on what had happened since that freeze: ten open `/tmp` PRs in the other repos, then juniper-ml#2360,
  and two side effects of a `tmp/` inside a checkout
  (`reports/e2e-canopy-2026-09-02/drafts/lane16PR9_common_brief.md` and `lane16PR9{A,B}_phase16_port_brief.md`). The
  reports, verbatim, are in `reports/e2e-canopy-2026-09-02/consensus/2026-10-26_validator_reports_phase16_port_round9.md`.
  - **Lane 16P-R9A** (replay and re-derivation of round 8's pass, records, probes, archiver change and fifth helper):
    SOUND-WITH-FIXES, three MAJORs, four MINORs and six NITs. Round 8's pass replays byte for byte, every figure it
    adds re-derives, its 28 probes rebuild, and the archiver change is what it says.
  - **Lane 16P-R9B** (adversarial on round 8's changes: the guard check, O13 and the `/tmp` writes, item 35's guards,
    A9 and the landing): SOUND-WITH-FIXES, four MAJORs, six MINORs and four NITs. Every round-8 finding was taken, all
    but Lane 16P-R8A's MAJOR 1 in full.
  - Their own probes are archived as `util/ad-hoc/2026-10-26_phase16_r9_{a,b}_*.py` (21 files: 13 and 8); the two
    CodeQL alerts the prescreen predicted on them are fixed (2 renames). Seven of lane `b`'s carried their scratch
    path's home-directory literal: six are rewritten by `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`,
    and one, whose literal is in a chained call the tool refuses, is edited by hand and says so.
  - **What round 9 changed** (`util/ad-hoc/2026-10-26_phase16_ledger_round9_corrections.py`; each re-derived by the
    orchestrator before it was applied):
    - round 8's records: its pre-commit run's skipped link check, its fifth gate helper and its six G5 rewrites, with
      the counts that said four helpers and 70 rewritten probes (Lane 16P-R9A's MAJORs 1 to 3, Lane 16P-R9B's MINOR 1);
    - the owed leg restart: a `down` first, then an `up` in the guard directory with the leg's own launch settings,
      the demo legs' among them, and what a restarted leg is for item 35; stopping a leg only after its drives needs
      the owner's leave (Lane 16P-R9B's MAJOR 1, Lane 16P-R9A's MINOR 2);
    - what ends the `/tmp` writes: a stop, or a restart under the experiment root with a `TMPDIR` outside `/tmp` and
      under 80 characters, since cascor's forkserver sockets fall back to `/tmp` past it, and no truncation ends a
      write (Lane 16P-R9B's MAJOR 3);
    - the check that ends the reaper rule: made in the run's environment, over every matching server including item
      35's, and repeated before each pass of a caller that reaps more than once; and `HOME` set beside an unset
      `JUNIPER_EXP_RUN_ROOT` (Lane 16P-R9B's MAJOR 4, Lane 16P-R9A's NIT 5);
    - the landing: gate G-TMP (juniper-ml#2360) in h1025's Remaining step 1 and Key context, and h1025's present-tense
      reading of the reaper's `:89` dated (Lane 16P-R9B's MAJOR 2);
    - item 35's own cascor: a run directory of its own, never a guard directory, and ports clear of the trio's and the
      legs'; A1's example wrapper's `/tmp` directories, now in A1 itself (Lane 16P-R9B's MINOR 2, Lane 16P-R9A's
      MINOR 3);
    - the killers no guard stops: `util/isolated_stack.bash --up` on its defaults and
      `util/ad-hoc/e2e_canopy_leg_restart.bash`, with two pid-file killers kept out of the guard directories (Lane
      16P-R9B's MINOR 3); O13's choices and what a restart costs (Lane 16P-R9B's MINOR 5);
    - the next-round recipe: round 8's steps, with the link check run separately (Lane 16P-R9B's MINOR 6, Lane
      16P-R9A's MAJOR 1);
    - "after the freeze" made "after round 7's freeze" (Lane 16P-R9A's MINOR 1); the round-6 and round-8 handoffs'
      banners (Lane 16P-R9A's NITs 1 and 2, Lane 16P-R9B's MINOR 4); "tmpfs" where it is no longer true (Lane
      16P-R9A's NIT 3, Lane 16P-R9B's NIT 1); item 35's data-note attribution (Lane 16P-R9A's NIT 4); h1025's
      verification block (Lane 16P-R9A's NIT 6, Lane 16P-R9B's NIT 2); item 29's procedure line (Lane 16P-R9B's NIT
      3); and h1021's next finding id (Lane 16P-R9B's NIT 4);
    - outside the pass: the archiver's docstring, and the pre-commit helper's, with its reason for `git add -A` (Lane
      16P-R9A's MINOR 4) and the link-check skip (Lane 16P-R9A's MAJOR 1).
  - **Not taken:** Lane 16P-R9B's MINOR 2 citation of A1's example's `:62` as its port list: that line is a comment, so
    the pass cites no port list.
  - **Unresolved dissent.** Unchanged: F-CANOPY-067's (Phase 13, Lane 13-B), as round 2's record states it.
  - **Round 9 changed owed actions** (the leg restart, what ends the `/tmp` writes, the reaper check and the landing's
    G-TMP step), so §4 of the consensus procedure requires round 10.""",
    ),
    # ==== h1025: the G5 count, the recipe, item 29's procedure line. Lane 16P-R9A MAJORs 1 and 3; Lane 16P-R9B MINORs 1
    # and 6, NIT 3.
    (
        H_1025,
        """- **Gate G5, decision D12.** It refused 70 archived probes, which are now rewritten to `Path.home()` by""",
        """- **Gate G5, decision D12.** It refused 70 archived probes, and six of round 8's and seven of round 9's, which are
  now rewritten to `Path.home()` (one of round 9's by hand) by""",
    ),
    (
        H_1025,
        """   `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`'s steps 1 to 3 describe, with that round's number, the latest""",
        """   `HANDOFF_2026-10-26_canopy-phase16-round8-next.md`'s steps 1 to 3 describe (blob listings: the archive record's
   latest round's, plus the latest freeze), with that round's number, the latest""",
    ),
    (
        H_1025,
        """   ones (round 8, Lanes 16P-R8A and 16P-R8B). Its banner and Supersedes edits are owed again only by a round that""",
        """   ones (round 8, Lanes 16P-R8A and 16P-R8B). Run pre-commit with `SKIP=juniper-check-doc-links`, and the link
   checker separately with the hook's arguments (`.pre-commit-config.yaml:264-284`) and `--exclude tmp`: the hook
   walks the directory tree, not the paths it is given (`juniper-doc-tools/juniper_doc_tools/check_doc_links.py:191`),
   so the lanes' scratch under `tmp/` fails it (round 9, Lanes 16P-R9A and 16P-R9B). Its banner and Supersedes edits
   are owed again only by a round that""",
    ),
    (
        H_1025,
        """2. **Item 29**, on this host, per `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`. Look before""",
        """2. **Item 29**, on this host, by the commands below, never through a cleanup procedure (the parent's A9). Look before""",
    ),
    # ==== h1025, Remaining step 1: gate G-TMP. Lane 16P-R9B MAJOR 2.
    (
        H_1025,
        """   - **If no PR exists**, land it first.""",
        """   - **Gate G-TMP.** juniper-ml#2360 (open on 2026-10-26) adds `util/tmp_path_literal_check.py` to pre-commit and to
     the required Pre-commit and Regression Tests jobs: a tracked `.py`, `.bash` or `.yml` file under `util/`,
     `scripts/`, `tests/`, `conf/` or `.claude/` that `conf/tmp_path_literal_baseline.json` does not list may hold no
     line with a system temp-directory path. Its baseline lists none of this branch's files, which at `76d5f2c7` hold
     222 such lines in 84 files under `util/ad-hoc/`, 123 of them inside the round passes' substitution strings, and
     each round's probes add more. Before the push, read its state (`gh pr view 2360 --repo pcalnon/juniper-ml --json
     state,mergedAt`). If it has not merged, land first, and tell the owner that #2360 must then regenerate its
     baseline (`python3 util/tmp_path_literal_check.py --update-baseline`), or its whole-scope step and baseline test
     fail on these files. If it has merged, this PR's checks fail after `update-branch`: never append the allow pragma
     inside a pass's strings (the pass would no longer replay, and the ledger would carry the comment); ask the owner
     whether to list these files in the baseline in this PR (a file #2360 adds, so rebuild it from `origin/main` as for
     any shared file, then rerun `--update-baseline`) or to rewrite their literals reversibly as G5's were, and record
     the choice in Phase 16's Consensus record (round 9, Lane 16P-R9B).
   - **If no PR exists**, land it first.""",
    ),
    # ==== h1025, the legs. Lane 16P-R9B MAJOR 1; Lane 16P-R9A MINORs 1 and 2, NIT 5.
    (
        H_1025,
        """     launcher's default `down <port>` prints "no pid file … nothing to stop" and exits 0 with the leg serving. Since
     2026-10-26 19:26:55Z, after Phase 16's freeze, each listener's pid is in a guard file under the experiment root,
     `~/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.pid` (`:8052` 2902773, `:8053` 2913427,
     `:8058` 2913613, `:8059` 2913899), written only after `readlink /proc/<pid>/cwd` was the leg's verify worktree's
     `src/` (`:8052` and `:8058` the merge's, `…verify--pacer-731-merged--20261010-0600--25c5c887`; `:8053` and `:8059`
     the parent's, `…control--pre-731-main--20261010-0600--4f69524b`) and its interpreter the launch's. Before item 35
     uses a leg, and again before stopping it, check that `ss -ltnpH 'sport = :<port>'` still shows the file's pid. A
     file there never ages, and every reaper run whose `JUNIPER_EXP_RUN_ROOT` is unset or names that root reads it;
     one under `/tmp/juniper-e2e` aged out, was read only by a run whose run directory resolved there, and is deleted
     by the trio's own `down` (`util/isolated_stack.bash:608`). The legs still log to
     `/tmp/juniper-e2e/canopy-<port>.log` (the launcher's `:64`), which the owner's directive of 2026-10-26 forbids:
     restart a leg from its worktree with `CANOPY_VERIFY_RUN_DIR` under the experiment root before item 35 uses it,
     or stop it once its drives are done. Stop a leg with
     `CANOPY_VERIFY_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10 bash util/ad-hoc/2026-09-04_canopy_verify_instance.bash down <port>`,
     which kills by that pid, never by port, and check `ss -ltnH` (rounds 4 to 8, Lanes 16P-R4B, 16P-R5A, 16P-R5B,
     16P-R7B, 16P-R8A and 16P-R8B).""",
        """     launcher's default `down <port>` prints "no pid file … nothing to stop" and exits 0 with the leg serving. Since
     2026-10-26 19:26:55Z, after round 7's freeze (`33d3605e`), each listener's pid is in a guard file under the
     experiment root, `~/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.pid` (`:8052` 2902773,
     `:8053` 2913427, `:8058` 2913613, `:8059` 2913899), written only after `readlink /proc/<pid>/cwd` was the leg's
     verify worktree's `src/` (`:8052` and `:8058` the merge's, `…verify--pacer-731-merged--20261010-0600--25c5c887`;
     `:8053` and `:8059` the parent's, `…control--pre-731-main--20261010-0600--4f69524b`) and its interpreter the
     launch's. Before item 35 uses a leg, and again before stopping or restarting it, check that
     `ss -ltnpH 'sport = :<port>'` still shows the file's pid. A file there never ages, and every reaper run whose
     `JUNIPER_EXP_RUN_ROOT` names that root, or is unset with `HOME` set, reads it; one under `/tmp/juniper-e2e` aged
     out, was read only by a run whose run directory resolved there, and is deleted by the trio's own `down`
     (`util/isolated_stack.bash:608`). The legs still log to `/tmp/juniper-e2e/canopy-<port>.log` (the launcher's
     `:64`), which the owner's directive of 2026-10-26 forbids. Restart a leg before item 35 uses it, from its
     worktree: first its `down` with
     `CANOPY_VERIFY_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10 bash util/ad-hoc/2026-09-04_canopy_verify_instance.bash down <port>`,
     which kills by that pid, never by port (an `up` exits 0 as "already up" while the guard's pid lives, `:67-70`,
     and an `up` elsewhere takes the old leg's health answer for its own, `:122-127`); then its `up` in that directory
     with the environment it was launched with, which the launcher otherwise fills with the trio's backends (`:77-78`,
     `:97`): for `:8058` and `:8059`, `CANOPY_VERIFY_DEMO_MODE=1` and both service URLs at `http://127.0.0.1:9`
     (`reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md:25-26`). A restarted leg is a new process (item 35).
     Stopping a leg only once its drives are done keeps its log under `/tmp` while they run, which needs the owner's
     leave. After a stop, check `ss -ltnH` (rounds 4 to 9, Lanes 16P-R4B, 16P-R5A, 16P-R5B, 16P-R7B, 16P-R8A, 16P-R8B,
     16P-R9A and 16P-R9B).""",
    ),
    # ==== h1025, the reaper rule. Lane 16P-R9B MAJORs 2 and 4, MINOR 3; Lane 16P-R9A NIT 5.
    (
        H_1025,
        """     writes for its probes: every reaper run whose `JUNIPER_EXP_RUN_ROOT` is unset or names that root reads it, and
     nothing ages it. A file under `/tmp/juniper-e2e` protects only a run whose run directory resolves there (`:89`),
     and only until ten days after it was last read or written, and the owner's directive of 2026-10-26 forbids
     writing one. Since 2026-10-26 19:26:55Z the cascor and each leg is guarded (the two bullets above), which meets
     the rule's end. Before any run of the reaper or of its callers, check each guard against `ss -ltnpH`, and that
     `--dry-run` prints PROTECT for the cascor and each leg: a listener restarted since has a pid no guard names. Its
     callers are the service-smoke and ui-test-author skills' teardowns
     (`.claude/skills/service-smoke/SKILL.md:155-158`, `.claude/skills/ui-test-author/SKILL.md:100`) and
     `util/ad-hoc/2026-08-10_ea_finish_cells.bash:52`. While the trio or a leg is up, run nothing that kills by pattern
     or by port, which no guard stops: `util/kill_all_pythons.bash` (the two skills' last resort),
     `util/juniper_worker_kill.bash`, `util/isolated_stack.bash --down` on its default ports (`:599-602`) and
     `util/ad-hoc/e2e_f037_ab_premerge_leg.bash down` (`fuser -k` on `:8052` by default, `:27`, `:84`). Guard every
     process item 35 starts the same way before any reaper run; the trio's stop or restart is the owner's (O13)
     (rounds 5 to 8, Lanes 16P-R5B, 16P-R6A, 16P-R6B, 16P-R7A, 16P-R7B, 16P-R8A and 16P-R8B).""",
        """     writes for its probes: every reaper run whose `JUNIPER_EXP_RUN_ROOT` names that root, or is unset with `HOME`
     set, reads it, and nothing ages it. A file under `/tmp/juniper-e2e` protects, at `f694a450`, only a run whose run
     directory resolves there (`:89`; juniper-ml#2360, open, makes every run read it), and only until ten days after it
     was last read or written, and the owner's directive of 2026-10-26 forbids writing one. Since 2026-10-26 19:26:55Z
     the cascor and each leg is guarded (the two bullets above), which meets the rule's end. Before any run of the
     reaper or of its callers, check, in the environment the run will have (its roots come from `JUNIPER_EXP_RUN_ROOT`,
     `HOME`, `JUNIPER_E2E_RUN_DIR` and `TMPDIR`, `:88-89`, and its dry run prints none), each guard against
     `ss -ltnpH`, and that `--dry-run` prints PROTECT for every Juniper server then up whose command line the filter
     matches (`:161`), the trio's cascor, each leg and each process item 35 has started, and WOULD REAP for none of
     them; repeat it before each pass of a caller that reaps more than once
     (`util/ad-hoc/2026-08-10_ea_finish_cells.bash:50-52`). Its callers are the service-smoke and ui-test-author
     skills' teardowns (`.claude/skills/service-smoke/SKILL.md:155-158`, `.claude/skills/ui-test-author/SKILL.md:100`)
     and `util/ad-hoc/2026-08-10_ea_finish_cells.bash:52`. While the trio or a leg is up, run nothing that kills by
     pattern or by port, which no guard stops: `util/kill_all_pythons.bash` (the two skills' last resort),
     `util/juniper_worker_kill.bash`, `util/isolated_stack.bash --down` on its default ports (`:599-602`),
     `util/isolated_stack.bash --up` on its default ports (it pre-checks only `:8211`, and a failed bring-up runs
     `--down`, `:557-576`), `util/ad-hoc/e2e_f037_ab_premerge_leg.bash down` (`fuser -k` on `:8052` by default, `:27`,
     `:84`) and `util/ad-hoc/e2e_canopy_leg_restart.bash` (it stops the `:8051` listener by default, `:36`, `:50-70`);
     and point no stack tool's run directory at a guard directory, where `util/ad-hoc/2026-09-08_cascor_leg_swap.bash`
     and `util/ad-hoc/e2e_f039_relaunch_canopy.bash` kill the pid they find. Guard every process item 35 starts the same
     way before any reaper run; the trio's stop or restart is the owner's (O13) (rounds 5 to 9, Lanes 16P-R5B, 16P-R6A,
     16P-R6B, 16P-R7A, 16P-R7B, 16P-R8A, 16P-R8B and 16P-R9B).""",
    ),
    # ==== h1025, item 35. Lane 16P-R9B MAJOR 1 and MINOR 2; Lane 16P-R9A NIT 4.
    (
        H_1025,
        """use the merge and its parent (the four 2026-10-10 legs), or `main` and a""",
        """use the merge and its parent (the four 2026-10-10 legs' worktrees; a restarted leg is a new process, item 29),
     or `main` and a""",
    ),
    (
        H_1025,
        """     never under `/tmp` (the owner's directive, 2026-10-26) (rounds 7 and 8, Lanes 16P-R7B and 16P-R8B).""",
        """     never under `/tmp` (the owner's directive, 2026-10-26) (rounds 7 and 8, Lanes 16P-R7B, 16P-R8A and 16P-R8B).""",
    ),
    (
        H_1025,
        """       to a fixed directory under the experiment root, where its pid files guard it from the reaper; A1's example,
       `util/ad-hoc/2026-09-23_a_n2_stack.bash`, runs under a `/tmp` scratchpad, `:42`, `:49`, so not as it stands);""",
        """       to a fixed directory of its own under the experiment root, where its pid files guard it from the reaper, never
       `e2e-trio-2026-09-22` or `e2e-legs-2026-10-10`, whose pid files its `--down` would delete (`:608`), with ports
       clear of the trio's and the legs'; it also starts its own data service and canopy; A1's example,
       `util/ad-hoc/2026-09-23_a_n2_stack.bash`, runs under a `/tmp` scratchpad, `:42`, `:49-50`, so not as it stands);""",
    ),
    # ==== h1025, Key context, verification block and Changed list. Lane 16P-R9B MAJOR 2 and NIT 2; Lane 16P-R9A MAJOR 2
    # and NIT 6.
    (
        H_1025,
        """- **Gate G5.** `util/home_path_literal_check.py` runs in pre-commit and in CI. An archived probe that hard-codes the
  home directory fails it. Rewrite it with the rewrite script; do not raise the baseline.""",
        """- **Gate G5.** `util/home_path_literal_check.py` runs in pre-commit and in CI. An archived probe that hard-codes the
  home directory fails it. Rewrite it with the rewrite script; do not raise the baseline.
- **Gate G-TMP** (juniper-ml#2360, open on 2026-10-26): see Remaining step 1.""",
    ),
    (
        H_1025,
        """ss -ltnH | grep -E ':(8051|8052|8053|8058|8059|8101|8202) '
head -qn1 ~/.local/state/juniper-experiments/e2e-trio-2026-09-22/*.pid ~/.local/state/juniper-experiments/e2e-legs-2026-10-10/*.pid   # 7 pids, each its port's listener (ss -ltnpH)""",
        """ss -ltnpH | grep -E ':(8051|8052|8053|8058|8059|8101|8202) '   # each listener's pid
grep -H . ~/.local/state/juniper-experiments/e2e-trio-2026-09-22/*.pid ~/.local/state/juniper-experiments/e2e-legs-2026-10-10/*.pid   # 7 guards, each its port's listener""",
    ),
    (
        H_1025,
        """    passes, its rounds' archived probes, and the orchestrator's four gate helpers
    (`2026-10-26_phase16_orchestrator_*.py`).""",
        """    passes, its rounds' archived probes, and the orchestrator's five gate helpers
    (`2026-10-26_phase16_orchestrator_*.py`; the fifth, `…_precommit_files.py`, from round 8).""",
    ),
    # ==== h1021's RENUMBERED note. Lane 16P-R9B NIT 4.
    (
        H_1021,
        """so a new item here is numbered from 38.""",
        """so a new item here is numbered from 38, and a new finding id from F-CANOPY-074.""",
    ),
    # ==== The parent: A1 (Lane 16P-R9B MINOR 2, Lane 16P-R9A MINOR 3) and O13 (Lane 16P-R9B MAJORs 3 and 4, MINORs 3
    # and 5; Lane 16P-R9A MINOR 1 and NIT 5).
    (
        H_PARENT,
        """refuses defaults (e.g. `util/ad-hoc/2026-09-23_a_n2_stack.bash`). End each replay""",
        """refuses defaults (`util/ad-hoc/2026-09-23_a_n2_stack.bash` refuses them, but hard-sets its run and project directories under a `/tmp`
scratchpad, `:42`, `:49-50`, which the owner's 2026-10-26 directive forbids and the reaper never reads: copy it with both under
`~/.local/state/juniper-experiments/<dir>`). End each replay""",
    ),
    (
        H_PARENT,
        """owner's directive of 2026-10-26 forbids any file under `/tmp`, so neither a pid file restored there nor an `x /tmp/juniper-e2e` line is an
option, and only a stop, or a restart with its run directory outside `/tmp`, ends those writes. Since 2026-10-26 19:26:55Z (after Phase
16's freeze) guard pid files under the experiment root, `~/.local/state/juniper-experiments/e2e-trio-2026-09-22/juniper-{data,cascor,canopy}.pid`,
protect the cascor from every reaper run whose `JUNIPER_EXP_RUN_ROOT` is unset or names that root (`util/reap_pytest_orphans.bash:88`);
the four legs have theirs under `…/e2e-legs-2026-10-10/`. A guard holds only while its pid is the listener's: a trio restarted outside
`/tmp` is guarded only if its run directory is a fixed one under the experiment root or its new pids are written there. Run the reaper, or
a caller, only once each guard matches its listener (`ss -ltnpH`) and its `--dry-run` shows the cascor and the four legs protected; while
the trio or a leg is up, run nothing that kills by pattern or by port (`util/kill_all_pythons.bash`, `util/juniper_worker_kill.bash`,
`util/isolated_stack.bash --down` on its default ports, `util/ad-hoc/e2e_f037_ab_premerge_leg.bash down`) (rounds 5 to 8 of Phase 16's
review).""",
        """owner's directive of 2026-10-26 forbids any file under `/tmp`, so neither a pid file restored there nor an `x /tmp/juniper-e2e` line is an
option. Only a stop, or a restart whose run directory is a fixed one under the experiment root and whose `TMPDIR` is outside `/tmp` and
under 80 characters (else cascor's forkserver sockets fall back to `/tmp`), ends those writes: truncating or deleting a log ends nothing,
since each server writes through the descriptor its launch opened (the data service's `logs/juniper-data.log` is gone while it still
serves). The choices: stop the trio; restart it so (a stop or a restart loses the cascor's in-memory network, "2/68/2" by the Lane A traps,
which are unverified, and a resumed snapshot restores it without its metrics history); or let it write under `/tmp` until a named date or
item. Stopping it also ends the cascor primary's freeze (P6, also unverified). Since 2026-10-26 19:26:55Z (after round 7's freeze,
`33d3605e`) guard pid files under the experiment root, `~/.local/state/juniper-experiments/e2e-trio-2026-09-22/juniper-{data,cascor,canopy}.pid`,
protect the cascor from every reaper run whose `JUNIPER_EXP_RUN_ROOT` names that root, or is unset with `HOME` set
(`util/reap_pytest_orphans.bash:88`); the four legs have theirs under `…/e2e-legs-2026-10-10/`. A guard holds only while its pid is the
listener's: a trio restarted outside `/tmp` is guarded only if its run directory is a fixed one under the experiment root or its new pids
are written there. Run the reaper, or a caller, only once each guard matches its listener (`ss -ltnpH`) and its `--dry-run`, made in the
run's own environment, protects every matching Juniper server, item 35's included, and reaps none, repeated before each pass of a caller
that reaps more than once; while the trio or a leg is up, run nothing that kills by pattern or by port (`util/kill_all_pythons.bash`,
`util/juniper_worker_kill.bash`, `util/isolated_stack.bash --down` or `--up` on its default ports,
`util/ad-hoc/e2e_f037_ab_premerge_leg.bash down`, `util/ad-hoc/e2e_canopy_leg_restart.bash`) (rounds 5 to 9 of Phase 16's review).""",
    ),
    # ==== The round-6 and round-8 handoffs' banners. Lane 16P-R9A NITs 1 and 2; Lane 16P-R9B MINOR 4.
    (
        H_R6,
        """> Its owner questions are overtaken: the parent's O2 and O13 ask them, and guard pid files were written on 2026-10-26.""",
        """> Its owner questions are overtaken: the parent's O2 asks the first; the second is moot, since guard pid files were
> written on 2026-10-26 and O13 rules out a pid file under `/tmp`.""",
    ),
    (
        H_R8,
        """> `tmp/phase16-round8/`, not a session scratchpad. Each later round follows h1025's Remaining step 1.""",
        """> `tmp/phase16-round8/`, not a session scratchpad. Each later round follows h1025's Remaining step 1.
> Its owner questions are overtaken: the parent's O2 asks the first; guard pid files were written on 2026-10-26, and the
> owner's directive rules out an `x` line or a pid file under `/tmp`.""",
    ),
    # ==== Phase 16's PR body draft. Lane 16P-R9B MAJORs 1, 3 and 4, MINOR 1; Lane 16P-R9A MAJORs 2 and 3, MINOR 1.
    (
        PR_DRAFT,
        """- **The trio's files under `/tmp`** aged out with the verify legs': its pid files, so its cascor was reapable like the four legs, and its data service's venv. Since 2026-10-26 19:26:55Z, after the freeze, a guard pid file under the experiment root holds each of the trio's and the legs' listeners; the reaper, or a caller, runs only once each guard matches its listener and its `--dry-run` shows the cascor and the four legs protected.
- **The trio and the legs still write under `/tmp`** (their logs), which the owner's directive of 2026-10-26 forbids: a leg's restart outside `/tmp`, or its stop, is owed, and the trio's stop or restart is the owner's (O13). Nothing that kills by pattern or by port runs while the trio or a leg is up.""",
        """- **The trio's files under `/tmp`** aged out with the verify legs': its pid files, so its cascor was reapable like the four legs, and its data service's venv. Since 2026-10-26 19:26:55Z, during the review's round 8, a guard pid file under the experiment root holds each of the trio's and the legs' listeners; the reaper, or a caller, runs only once each guard matches its listener and its `--dry-run`, in the run's own environment, protects every matching Juniper server, item 35's included, and reaps none.
- **The trio and the legs still write under `/tmp`** (their logs), which the owner's directive of 2026-10-26 forbids. Only a stop, or a restart under the experiment root with a `TMPDIR` outside `/tmp` and under 80 characters, ends that: a leg's restart, with its own launch settings, is owed before item 35 uses it, and the trio's stop or restart is the owner's (O13). Nothing that kills by pattern or by port runs while the trio or a leg is up.""",
    ),
    (
        PR_DRAFT,
        """  - Phase 16's relocator, its G5 rewrite (70 probes, reversible), its probe archiver and CodeQL fixer, its round passes, its rounds' archived probes, and the orchestrator's four gate helpers.""",
        """  - Phase 16's relocator, its G5 rewrite (83 probes: 70 of 2026-10-10 and 13 of rounds 8 and 9, one by hand; reversible), its probe archiver and CodeQL fixer, its round passes, its rounds' archived probes, and the orchestrator's five gate helpers.""",
    ),
    # ==== The archive record: its intro (Lane 16P-R9A NIT 3, Lane 16P-R9B NIT 1), round 8's G5 rewrites (Lane 16P-R9A
    # MAJOR 3, Lane 16P-R9B MINOR 1) and round 9's run.
    (
        ARCHIVE_RUNS,
        """own `.py` probes out of tmpfs, then""",
        """own `.py` probes out of the lanes' scratch (tmpfs to round 7), then""",
    ),
    (
        ARCHIVE_RUNS,
        """made in the
session's scratch directory.""",
        """made in the
session's scratch directory, and from round 8 in the worktree's gitignored `tmp/`.""",
    ),
    (
        ARCHIVE_RUNS,
        """- **Fixed:** 1 predicted alert in 1 file (0 `open()`, 0 import, 1 rename).
- **Markers:** no probe holds a whole `detect-private-key` marker.""",
        """- **Fixed:** 1 predicted alert in 1 file (0 `open()`, 0 import, 1 rename).
- **Rewritten for G5:** six of lane `b`'s probes (`p02`, `p03`, `p04`, `p05`, `p06`, `p09`), whose scratch path, now
  under the home directory, failed gate G5: 7 assignments, by `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`;
  each carries the marker line, and `--reverse` restores it as archived (recorded in round 9).
- **Markers:** no probe holds a whole `detect-private-key` marker.

## Round 9 (archived 2026-10-26)

- **Lanes:** `a` = Lane 16P-R9A, `b` = Lane 16P-R9B.
- **Blob listings:** round 8's, and juniper-ml `76d5f2c7`.
- **Excludes:**
  - lane `a`: `replay/*`, `frozen/*`, `before33/*`, `frozen_probes/*`, `tools/*`, `arch33/*`, `arch76/*`, `ext76/*`,
    `extf694/*`, `ext_tar/*`, `mylistings/*`, `rebuild_stage_r8/*`, `triage/*`, `pass_r8.py`;
  - lane `b`: `ext76/*`, `ext76_all/*`, `ext_f694/*`, `replay/*`, `dl_pr2360/*` (juniper-ml#2360's checker, baseline
    and test, downloaded and not run), `pass_r8.py`, `archiver_76d.py`.
- **Printed:** `TOTAL archive=21 left-out-copies=0 excluded=2203 refused=0`, of 2,224 files, as its dry run had.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 2,203 excluded, 2,202
  are copies the listings recognise, and 1 is lane `a`'s reconstruction of round 8's fixer-edited `p08` as it was
  before the fixer (`rebuild_stage_r8/`).
- **Fixed:** 2 predicted alerts in 2 files (0 `open()`, 0 import, 2 rename).
- **Rewritten for G5:** seven of lane `b`'s probes carried their scratch path's home-directory literal: six (`p01`,
  `p02`, `p05`, `p06`, `p07`, `p08`) by `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`, 6 assignments,
  each with its marker line; and `p04`, whose literal is in a chained call the tool refuses, by hand, with a marker
  line that gives the archived text.
- **Markers:** no probe holds a whole `detect-private-key` marker.""",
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
