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
"""Round 8's corrections to the canopy E2E ledger's Phase 16 (the port), replayable from the frozen commit ``33d3605e``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it (round 8's
reports: ``reports/e2e-canopy-2026-09-02/consensus/2026-10-26_validator_reports_phase16_port_round8.md``). Round 8's
lanes were also briefed on what happened after the freeze: the owner's 2026-10-26 directive that no file be written
under ``/tmp``, and the guard pid files written at 19:26:55Z. Every figure, quote and source line was re-derived by
the orchestrator before use: the seven guard files, their pids against ``ss -ltnpH``, and the reaper's dry run (0 to
reap, 5 protected); the trio's and the legs' logs still growing under ``/tmp/juniper-e2e`` (the cascor's past 505 MB);
A1's example wrapper's ``/tmp`` scratchpad (``:42``, ``:49``); the launcher's ``:53``, ``:64``, ``:78``, ``:113`` and
``:114``; the stack's ``:115``, ``:378``, ``:380``, ``:412``, ``:522``, ``:599-602`` and ``:604-608``; the f037 leg
script's ``:27`` and ``:84``; the reaper's ``:88`` and ``:89``; the soak unit's ``JUNIPER_EXP_RUN_ROOT`` (``:61``);
the CodeQL fixer's ``mktemp -d`` (``:278``); canopy's cleanup procedure's Steps 2, 3, 4 and 8b at ``afed03f0``; the
eligible canopy worktree's one-entry HEAD reflog (``3a6dea95``, on canopy's ``main``); ``agile-napping-popcorn``'s
tip ``0174c3dd``, an ancestor of ``f694a450``; ``/usr/lib/tmpfiles.d/tmp.conf``'s install time (2026-09-07 17:06:50);
the ledger's Phase 7 quote (``:7700``); and the round-6 handoff's lines ``:119-120`` and ``:129-134``.

Not part of this pass: the probe archiver's header, which says "scratch path" rather than "tmpfs scratch path" from
round 8 on and is unchanged for rounds 1 to 7 (Lane 16P-R8A's MINOR 1); round 8's 28 archived probes, one edited by
the CodeQL fixer; its report archive; its briefs, whose scratch moved off ``/tmp``; and
``HANDOFF_2026-10-26_canopy-phase16-round8-next.md`` with its SUPERSEDED banner (new to the tree). Run from the
juniper-ml worktree root on a tree whose files equal ``33d3605e``'s:

    python3 util/ad-hoc/2026-10-26_phase16_ledger_round8_corrections.py [--check]

``--check`` reports whether every substitution matches once, in order, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
H_1025 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"
H_PARENT = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md"
H_R6 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-round6-next.md"
PR_DRAFT = "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md"
ARCHIVE_RUNS = "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md"

SUBS = [
    # ==== Ledger, item 29. Lane 16P-R8A MAJOR 2 and NIT 4; Lane 16P-R8B MAJORs 1 and 2, MINORs 1 and 2, NIT 4.
    (
        LEDGER,
        """    (`:8052`, `:8053`, `:8058`, `:8059`), once item 35's drives have been run there or moved elsewhere. Remove each
    worktree with `git worktree remove` alone, run in juniper-canopy, never through the cleanup procedure, whose fetch
    and Phase 7 pull reach the canopy primary the trio's canopy runs from (O13's to pull) and can start `git gc --auto`
    while canopy's five reflog-only commits have no hold (O2; round 7, Lane 16P-R7B). The legs' pid files have aged
    out of `/tmp`, so the launcher's `down` cannot stop them and the reaper's pid-file key no longer protects them.
    Before item 35 uses them, or before stopping them, write each listener's pid to a guard file under the experiment
    root, `~/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.pid`, only after confirming its working
    directory is its verify worktree's `src/` (`:8052` and `:8058` the merge's, `:8053` and `:8059` the parent's), and
    stop a leg only by that pid, with the launcher's `down` and `CANOPY_VERIFY_RUN_DIR` set to that directory. A file
    there never ages and every reaper run reads it; one under `/tmp/juniper-e2e` ages out, is read only by a run whose
    run directory resolves there (the reaper's `:89`), and is deleted by the trio's own `down`
    (`util/isolated_stack.bash:608`) (rounds 4 to 7, Lanes 16P-R4B, 16P-R5A, 16P-R5B and 16P-R7B). The trio's pid files
    aged out with them, so its cascor (`:8202`), like the legs, matches the reaper's candidate filter with neither
    protection key, and its data service's venv under `/tmp/juniper-e2e` holds no file. Until the cascor and each leg
    is stopped or guarded (the cascor's guard is the owner's, O13), run the reaper only with `--dry-run`, and none of
    its callers (the service-smoke and ui-test-author skills' teardowns, `util/ad-hoc/2026-08-10_ea_finish_cells.bash`);
    while the trio or a leg is up, run nothing that kills by pattern (`util/kill_all_pythons.bash`,
    `util/juniper_worker_kill.bash`) (rounds 5 to 7, Lanes 16P-R5B, 16P-R6A, 16P-R6B, 16P-R7A and 16P-R7B);""",
        """    (`:8052`, `:8053`, `:8058`, `:8059`), once item 35's drives have been run there or moved elsewhere, and the legs
    are stopped. Remove each worktree with `git worktree remove` alone, run in juniper-canopy, never through a cleanup
    procedure: juniper-ml's (`notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`) fetches and, in its
    Phase 7, pulls the canopy primary the trio's canopy runs from (O13's to pull), and canopy's own
    (`notes/WORKTREE_CLEANUP_PROCEDURE_V2.md`) fetches in its Step 3; a fetch can start `git gc --auto` while canopy's
    five reflog-only commits have no hold (O2; rounds 7 and 8, Lanes 16P-R7B and 16P-R8B). The legs' pid files aged out
    of `/tmp`, so the launcher's default `down` cannot stop them. Since 2026-10-26 19:26:55Z, after this phase's freeze,
    each listener's pid is in a guard file under the experiment root,
    `~/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.pid` (`:8052` 2902773, `:8053` 2913427,
    `:8058` 2913613, `:8059` 2913899), written only after its working directory (`:8052` and `:8058` the merge's verify
    worktree's `src/`, `:8053` and `:8059` the parent's) and its interpreter matched its launch; the trio's three
    listeners have theirs in `e2e-trio-2026-09-22/juniper-{data,cascor,canopy}.pid` (2856834, 2857489 and 2858037). A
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
    ),
    # ==== Ledger, item 35's cascor. Lane 16P-R8A MAJOR 1; Lane 16P-R8B MAJOR 2.
    (
        LEDGER,
        """      leg; only demo training has been run). `util/isolated_stack.bash` defaults to the trio's ports, so start that
      cascor through a wrapper that refuses its defaults (the parent's § Context A1; round 4, Lane 16P-R4B).""",
        """      leg; only demo training has been run). `util/isolated_stack.bash` defaults to the trio's ports, so start that
      cascor through a wrapper that refuses its defaults and sets `JUNIPER_E2E_RUN_DIR` to a fixed directory under the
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
    ),
    # ==== Ledger, item 35's Environments. Lane 16P-R8B MINOR 4; Lane 16P-R8A MAJOR 1.
    (
        LEDGER,
        """      `JuniperCanopy1`, which the four 2026-10-10 legs serve from; Phase 14 kept each dash in a venv of its own. The
      service-mode legs `:8052` and `:8053` read the trio's data service, whose venv has aged out (item 29): fix before
      each run whether the drive needs juniper-data, and if it does, check that a dataset request answers, or point the
      leg at a data service of its own (round 7, Lane 16P-R7B).""",
        """      `JuniperCanopy1`, which the four 2026-10-10 legs serve from; Phase 14 kept each dash in a venv of its own. Start
      every new leg or service with its run directory under the experiment root (`CANOPY_VERIFY_RUN_DIR`,
      `JUNIPER_E2E_RUN_DIR`), and build every venv there or in a repository's gitignored `tmp/`, never under `/tmp`
      (the owner's directive, 2026-10-26). The service-mode legs `:8052` and `:8053` read the trio's data service,
      whose venv has aged out (item 29): fix before each run whether the drive needs juniper-data. If it does, run it on
      legs started for it from the same worktrees against a data service of their own, since a running leg's data URL
      is fixed at launch (`util/ad-hoc/2026-09-04_canopy_verify_instance.bash:78`). On `:8052` or `:8053`, first make
      each request the drive will make, and none that creates a dataset: a request that answers proves only the modules
      it loaded, and a created dataset is written into the trio's store under `/tmp/juniper-e2e/data`
      (`util/isolated_stack.bash:378`, `:604-607`), a write the parent's § Context A4 forbids a leg (rounds 7 and 8,
      Lanes 16P-R7B and 16P-R8B).""",
    ),
    # ==== Ledger, round 6's record. Lane 16P-R8B NITs 1 and 2.
    (
        LEDGER,
        """      wording (Lane 16P-R6B's MINOR 4 and NITs 4 and 7; Lane 16P-R6A's NITs 1 and 2);""",
        """      wording (Lane 16P-R6B's MINOR 4 and NIT 4, and its NIT 7 in Lane 16P-R6A's NIT 2's form; Lane 16P-R6A's NITs 1
      and 2);""",
    ),
    (
        LEDGER,
        """    - Lane 16P-R6B's MINOR 3's edit to h1021: turing reports holding those freezes with its own refs, which A6 now
      records.""",
        """    - Lane 16P-R6B's MINOR 3's edit to h1021: turing reports holding those freezes with its own refs, which A6 now
      records (made in round 7, Lane 16P-R7B's MINOR 3; noted in round 8, Lane 16P-R8B's NIT 1).""",
    ),
    # ==== Ledger, round 7's record. Lane 16P-R8B MINOR 5 and NIT 2; Lane 16P-R8A NITs 1 and 2.
    (
        LEDGER,
        """    - the orchestrator's gate helpers, archived under `util/ad-hoc/` (Lane 16P-R7B's MINOR 5);""",
        """    - the orchestrator's gate helpers, archived under `util/ad-hoc/`, two of them (`…_excluded_by_content.py` and
      `…_probe_archive_wrapper.py`) rewritten to take their paths as arguments, so not the copies rounds 5 to 7 ran
      (Lane 16P-R7B's MINOR 5; round 8, Lane 16P-R8B's MINOR 5);""",
    ),
    (
        LEDGER,
        """A6's paragraph of turing's holders and the tag above it""",
        """A6's paragraph of turing's holders and the tag after it""",
    ),
    (
        LEDGER,
        """    - Lane 16P-R7A's MINOR 3 and Lane 16P-R7B's NIT 3: `/usr/lib/tmpfiles.d/tmp.conf` reads `q /tmp 1777 root root
      10d`, lowercase, by its bytes on 2026-10-26; the `Q` both lanes quote is the stack's comment's (`:356`).""",
        """    - Lane 16P-R7A's MINOR 3 and Lane 16P-R7B's NIT 3: `/usr/lib/tmpfiles.d/tmp.conf` reads `q /tmp 1777 root root
      10d`, lowercase, by its bytes on 2026-10-26, as it has since its install on 2026-09-07; the `Q` both lanes quote
      is the stack's comment's (`:356`) and this ledger's Phase 7's (`:7700`) (round 8, Lane 16P-R8A's NIT 2).""",
    ),
    (
        LEDGER,
        """    - Lane 16P-R7A's NIT 6 as edits, since round 6's pass is a record: its Supersedes comment names the round-6
      handoff's step 3, not a lane; its PR body draft's turing-exchange line sits under a comment naming lanes that did
      not raise it; and its record took Lane 16P-R6B's NIT 7 in Lane 16P-R6A's NIT 2's form without saying so.""",
        """    - Lane 16P-R7A's NIT 6 as edits to round 6's pass, which is a record: its Supersedes comment names the round-6
      handoff's step 3, not a lane, and its PR body draft's turing-exchange line sits under a comment naming lanes that
      did not raise it. Its third part, round 6's record taking Lane 16P-R6B's NIT 7 in Lane 16P-R6A's NIT 2's form
      without saying so, is a ledger edit, made in round 8 (Lane 16P-R8B's NIT 2).""",
    ),
    # ==== Ledger, round 8's record (new).
    (
        LEDGER,
        """  - **Round 7 changed owed actions** (the reaper rule's end, O13's options and item 29's canopy removal), so §4 of the
    consensus procedure requires round 8.""",
        """  - **Round 7 changed owed actions** (the reaper rule's end, O13's options and item 29's canopy removal), so §4 of the
    consensus procedure requires round 8.
- **Round 8** (2026-10-26): two lanes on the frozen local commit `33d3605e`, briefed on round 7's pass and what came
  with it, and on what had happened since the freeze: the owner's directive of 2026-10-26 that no file be written
  under `/tmp`, and the guard pid files written at 19:26:55Z
  (`reports/e2e-canopy-2026-09-02/drafts/lane16PR8_common_brief.md` and `lane16PR8{A,B}_phase16_port_brief.md`). By
  that directive the lanes' scratch moved from a session scratchpad under `/tmp` to this worktree's gitignored
  `tmp/phase16-round8/`. The reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-26_validator_reports_phase16_port_round8.md`.
  - **Lane 16P-R8A** (replay and re-derivation of round 7's pass, records, probes and gate helpers):
    SOUND-WITH-FIXES, three MAJORs, two MINORs and four NITs. Round 7's pass replays byte for byte, every figure it
    adds re-derives, its 20 probes rebuild, and the four gate helpers do what their docstrings say.
  - **Lane 16P-R8B** (adversarial on round 7's changes: the guard rule, O13, the canopy removal and the landing):
    SOUND-WITH-FIXES, two MAJORs, five MINORs and seven NITs. All 29 of round 7's findings are accounted for,
    `git worktree remove` starts no `gc`, and `main` shares no path with this branch.
  - Their own probes are archived as `util/ad-hoc/2026-10-26_phase16_r8_{a,b}_*.py` (28 files: 20 and 8); the one
    CodeQL alert the prescreen predicted on them is fixed (1 rename). Lane `b`'s one bash control is not archived (the
    archiver takes `.py` only).
  - **What round 8 changed** (`util/ad-hoc/2026-10-26_phase16_ledger_round8_corrections.py`; each re-derived by the
    orchestrator before it was applied):
    - the guards, written after the freeze for all seven listeners, meet the rule's end: item 29, h1025's rule, O13
      and the PR body draft record them, and end the rule on a check, each guard against its listener and the
      reaper's `--dry-run` printing PROTECT for the cascor and each leg (Lane 16P-R8A's MAJOR 2, Lane 16P-R8B's MAJOR
      1); "every reaper run" now reads "every reaper run whose `JUNIPER_EXP_RUN_ROOT` is unset or names that root"
      (Lane 16P-R8B's MINOR 1, Lane 16P-R8A's NIT 4); round 7's record keeps its phrase, as a record;
    - the directive: O13 no longer offers a pid file restored under `/tmp` or an `x` line, and records that the trio
      and the legs still write under `/tmp`; a leg's restart outside `/tmp`, or its stop, is owed, and the trio's is
      O13's (Lane 16P-R8B's MAJOR 2, Lane 16P-R8A's MAJOR 3); the next-round recipe puts every scratch file under this
      worktree's `tmp/`, runs the CodeQL fixer with `TMPDIR` there, and uses the archived gate helpers (Lane
      16P-R8A's MAJOR 3, Lane 16P-R8B's MINOR 5); this worktree's removal waits for the last round's archive (Lane
      16P-R8A's MAJOR 3); and the data-venv note no longer says the stack's default `up` deletes the venv (Lane
      16P-R8A's MINOR 2);
    - item 35: its own cascor, and every process it starts, run and are guarded under the experiment root, since A1's
      example wrapper runs under a `/tmp` scratchpad (Lane 16P-R8A's MAJOR 1, Lane 16P-R8B's MAJOR 2); its data check
      makes no dataset on the trio and starts new legs for a data service of their own (Lane 16P-R8B's MINOR 4);
    - what no guard stops now names the port killers (Lane 16P-R8B's MINOR 2); A9 removes canopy worktrees by
      `git worktree remove` alone (Lane 16P-R8B's MINOR 3); item 29's canopy removal stops the legs first and names
      both procedures (Lane 16P-R8B's NIT 4); `agile-napping-popcorn`'s removal says from where and by whom (Lane
      16P-R8B's NIT 5);
    - round 6's and 7's records (Lane 16P-R8B's NITs 1 and 2, Lane 16P-R8A's NITs 1 and 2); the Changed lists' tag
      (Lane 16P-R8A's NIT 3); the round-6 handoff's banner (Lane 16P-R8B's NIT 3); A2's ledger size (Lane 16P-R8B's
      NIT 7); h1025's verification block's guard check (Lane 16P-R8B's MAJOR 1); and the round-8 handoff in h1025's
      Supersedes line, recipe and Changed list and in the PR body draft (Lane 16P-R8B's NIT 6);
    - outside the pass: the probe archiver's header says "scratch path", not "tmpfs scratch path", from round 8 on,
      and is unchanged for rounds 1 to 7 (Lane 16P-R8A's MINOR 1); `HANDOFF_2026-10-26_canopy-phase16-round8-next.md`
      lands with a SUPERSEDED banner.
  - **Not taken:** none.
  - **Unresolved dissent.** Unchanged: F-CANOPY-067's (Phase 13, Lane 13-B), as round 2's record states it.
  - **Round 8 changed owed actions** (the reaper rule's end, O13, item 29's legs and item 35's guards), so §4 of the
    consensus procedure requires round 9.""",
    ),
    # ==== h1025: Supersedes, recipe and Changed list (Lane 16P-R8B NIT 6; Lane 16P-R8A MAJOR 3; Lane 16P-R8B MINOR 5).
    (
        H_1025,
        """which both now carry a PORTED banner, and the two round handoffs, `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`
and `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`, which each carry a SUPERSEDED banner.""",
        """which both now carry a PORTED banner, and the three round handoffs, `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`,
`HANDOFF_2026-10-25_canopy-phase16-round6-next.md` and `HANDOFF_2026-10-26_canopy-phase16-round8-next.md`, which each
carry a SUPERSEDED banner.""",
    ),
    (
        H_1025,
        """   freeze and new `lane16PR<N>*` briefs written from the previous round's. Its banner and Supersedes edits are owed
   again only by a round that writes its own round handoff (rounds 4 and 5 ran from
   `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`, and rounds 6 and 7 from
   `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`).""",
        """   freeze and new `lane16PR<N>*` briefs written from the previous round's. Put every scratch file (the lanes', the
   blob listings, the archive runs') under this worktree's gitignored `tmp/phase16-round<N>/`, never in a session
   scratchpad under `/tmp` (the owner's directive, 2026-10-26); run the CodeQL fixer with `TMPDIR` set to that
   `tmp/`, since it stages its check in `mktemp -d` (`util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py:278`);
   and run the gates with the archived `util/ad-hoc/2026-10-26_phase16_orchestrator_*.py` helpers, not re-created
   ones (round 8, Lanes 16P-R8A and 16P-R8B). Its banner and Supersedes edits are owed again only by a round that
   writes its own round handoff (rounds 4 and 5 ran from `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`, rounds 6
   and 7 from `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`, and round 8 from
   `HANDOFF_2026-10-26_canopy-phase16-round8-next.md`).""",
    ),
    # ==== h1025, item 29. Lane 16P-R8B NITs 4 and 5; Lane 16P-R8A MAJOR 3.
    (
        H_1025,
        """     `juniper-canopy--control--pre-731-main--20261010-0600--4f69524b`, once item 35's drives on their legs are done
     (the legs serve from their `src/`). Both are detached; their `logs/` is gitignored. Remove each with""",
        """     `juniper-canopy--control--pre-731-main--20261010-0600--4f69524b`, once item 35's drives on their legs are done
     and the legs are stopped (the legs serve from their `src/`). Both are detached; their `logs/` is gitignored.
     Remove each with""",
    ),
    (
        H_1025,
        """   - **juniper-ml:** the worktree `agile-napping-popcorn`, once its staged copies are confirmed to be what #2196
     merged.""",
        """   - **juniper-ml:** the worktree `agile-napping-popcorn`, once its staged copies are confirmed to be what #2196
     merged, with `git worktree remove`, from the main checkout by a session started there, or by the owner (its
     branch's tip, `0174c3dd`, is an ancestor of `f694a450`, so deleting the branch loses no commit).""",
    ),
    (
        H_1025,
        """   - **This worktree,** after the merge, with `git worktree remove` alone, run from the main checkout by a session""",
        """   - **This worktree,** after the merge and after the last round's probes are archived (its gitignored `tmp/` holds
     the lanes' scratch from round 8 on, and `git worktree remove` deletes it), with `git worktree remove` alone, run
     from the main checkout by a session""",
    ),
    # ==== h1025, the legs, the trio and the rule. Lane 16P-R8A MAJOR 2 and NIT 4; Lane 16P-R8B MAJORs 1 and 2,
    # MINORs 1 and 2.
    (
        H_1025,
        """   - **Legs.** The four legs `:8052`, `:8053`, `:8058` and `:8059` were still up on 2026-10-25, but their pid files
     are gone: `/tmp` is aged at 10 days (`/usr/lib/tmpfiles.d/tmp.conf`), and they were written on 2026-10-10. So the
     launcher's `down <port>` prints "no pid file … nothing to stop" and exits 0 with the leg serving, and the
     reaper's pid-file protection no longer covers them. Before item 35 uses them, or before stopping them, write
     each listener's pid to a guard file under the experiment root,
     `~/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.pid`: take it from `ss -ltnpH 'sport = :<port>'`, and
     write it only if `readlink /proc/<pid>/cwd` is the leg's verify worktree's `src/` (`:8052` and `:8058` the
     merge's, `…verify--pacer-731-merged--20261010-0600--25c5c887`; `:8053` and `:8059` the parent's,
     `…control--pre-731-main--20261010-0600--4f69524b`). A file there never ages and every reaper run reads it; one
     under `/tmp/juniper-e2e` ages out, is read only by a run whose run directory resolves there, and is deleted by the
     trio's own `down` (`util/isolated_stack.bash:608`). Once item 35's drives on a leg are done, stop it with
     `CANOPY_VERIFY_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10 bash util/ad-hoc/2026-09-04_canopy_verify_instance.bash down <port>`,
     which kills by that pid, never by port, and check `ss -ltnH` (rounds 4 to 7, Lanes 16P-R4B, 16P-R5A, 16P-R5B and
     16P-R7B).""",
        """   - **Legs.** The four legs `:8052`, `:8053`, `:8058` and `:8059` were still up on 2026-10-26, but their pid files
     are gone: `/tmp` is aged at 10 days (`/usr/lib/tmpfiles.d/tmp.conf`), and they were written on 2026-10-10. So the
     launcher's default `down <port>` prints "no pid file … nothing to stop" and exits 0 with the leg serving. Since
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
    ),
    (
        H_1025,
        """     (`:161`) and holds neither protection key, so a run of the reaper would kill it (round 5, Lane 16P-R5B).""",
        """     (`:161`) and held neither protection key, so a run of the reaper would have killed it until its guard was
     written (round 5, Lane 16P-R5B). Since 2026-10-26 19:26:55Z guard files hold its three listeners' pids,
     `~/.local/state/juniper-experiments/e2e-trio-2026-09-22/juniper-{data,cascor,canopy}.pid` (2856834, 2857489 and
     2858037), and the reaper's dry run protects the cascor (round 8, Lanes 16P-R8A and 16P-R8B).""",
    ),
    (
        H_1025,
        """   - **Nothing may reap until the trio's cascor and each leg is stopped or guarded.** The four legs are reapable on
     the same terms: each runs `JuniperCanopy1`'s python (the launcher's `:113`), which the filter matches, under
     `systemd --user` with no pid file. A guard is a pid file under the experiment root,
     `~/.local/state/juniper-experiments/<dir>/` (the reaper's `:88`), as `util/soak_run_probe.py` writes for its
     probes: every reaper run reads it, whatever `TMPDIR` is, and `/tmp`'s age never reaches it. A file under
     `/tmp/juniper-e2e` protects only a run whose run directory resolves there (`:89`), and only until ten days after
     it was last read or written. Until then run the reaper only with `--dry-run`, and none of its callers: the
     service-smoke and ui-test-author skills' teardowns (`.claude/skills/service-smoke/SKILL.md:155-158`,
     `.claude/skills/ui-test-author/SKILL.md:100`) and `util/ad-hoc/2026-08-10_ea_finish_cells.bash:52`. While the
     trio or a leg is up, run nothing that kills by pattern, which no guard stops: `util/kill_all_pythons.bash` (the
     two skills' last resort) and `util/juniper_worker_kill.bash`. The cascor's guard is the owner's (O13) (rounds 5
     to 7, Lanes 16P-R5B, 16P-R6A, 16P-R6B, 16P-R7A and 16P-R7B).""",
        """   - **Nothing may reap unless each live server's guard holds its current pid.** Unguarded, the four legs are
     reapable on the same terms as the trio's cascor: each runs `JuniperCanopy1`'s python (the launcher's `:113`),
     which the filter matches, under `systemd --user` with no pid file of its own. A guard is a pid file under the
     experiment root, `~/.local/state/juniper-experiments/<dir>/` (the reaper's `:88`), as `util/soak_run_probe.py`
     writes for its probes: every reaper run whose `JUNIPER_EXP_RUN_ROOT` is unset or names that root reads it, and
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
    ),
    # ==== h1025, the data venv. Lane 16P-R8A MINOR 2.
    (
        H_1025,
        """The stack's next `up` on its default run directory deletes the venv
     (`:361-363`). Only the service-mode legs `:8052` and `:8053` read it (the demo legs `:8058` and `:8059` read
     `:9`): item 35 says what a drive does about it (rounds 6 and 7, Lanes 16P-R6B and 16P-R7B).""",
        """An `up` whose run directory is `/tmp/juniper-e2e` deletes the venv
     (`:361-363`); since 2026-10-26 a session started on this host has its repository's `tmp/` as `TMPDIR` (a
     SessionStart hook), so in it the stack's default run directory (`:115`) is no longer `/tmp/juniper-e2e`. Only the
     service-mode legs `:8052` and `:8053` read the venv's service (the demo legs `:8058` and `:8059` read `:9`): item 35
     says what a drive does about it (rounds 6 to 8, Lanes 16P-R6B, 16P-R7B and 16P-R8A).""",
    ),
    # ==== h1025, item 35. Lane 16P-R8B MINOR 4 and MAJOR 2; Lane 16P-R8A MAJOR 1.
    (
        H_1025,
        """The service-mode legs `:8052` and `:8053` read the trio's data service, whose venv has aged out
     (item 29): fix before each run whether the drive needs juniper-data, and if it does, check that a dataset request
     answers, or point the leg at a data service of its own (round 7, Lane 16P-R7B).""",
        """The service-mode legs `:8052` and `:8053` read the trio's data service, whose venv has aged out
     (item 29): fix before each run whether the drive needs juniper-data. If it does, run it on legs started for it
     from the same worktrees against a data service of their own (a running leg's data URL is fixed at launch, the
     launcher's `:78`). On `:8052` or `:8053`, first make each request the drive will make, and none that creates a
     dataset: a request that answers proves only the modules it loaded, and a created dataset is written into the
     trio's store under `/tmp/juniper-e2e/data` (`util/isolated_stack.bash:378`, `:604-607`), a write the parent's
     § Context A4 forbids a leg. Start every new leg or service with its run directory under the experiment root,
     never under `/tmp` (the owner's directive, 2026-10-26) (rounds 7 and 8, Lanes 16P-R7B and 16P-R8B).""",
    ),
    (
        H_1025,
        """     - cascor training, on a cascor of its own, never the trio's `:8202` (`util/isolated_stack.bash` defaults to the
       trio's ports: use a wrapper that refuses its defaults, the parent's § Context A1);""",
        """     - cascor training, on a cascor of its own, never the trio's `:8202` (`util/isolated_stack.bash` defaults to the
       trio's ports: use a wrapper that refuses its defaults, the parent's § Context A1, and sets `JUNIPER_E2E_RUN_DIR`
       to a fixed directory under the experiment root, where its pid files guard it from the reaper; A1's example,
       `util/ad-hoc/2026-09-23_a_n2_stack.bash`, runs under a `/tmp` scratchpad, `:42`, `:49`, so not as it stands);""",
    ),
    # ==== h1025, verification block and Changed list. Lane 16P-R8B MAJOR 1 and NIT 6; Lane 16P-R8A NIT 3.
    (
        H_1025,
        """ss -ltnH | grep -E ':(8051|8052|8053|8058|8059|8101|8202) '""",
        """ss -ltnH | grep -E ':(8051|8052|8053|8058|8059|8101|8202) '
head -qn1 ~/.local/state/juniper-experiments/e2e-trio-2026-09-22/*.pid ~/.local/state/juniper-experiments/e2e-legs-2026-10-10/*.pid   # 7 pids, each its port's listener (ss -ltnpH)""",
    ),
    (
        H_1025,
        """  - this file (new), and the round handoffs `HANDOFF_2026-10-25_canopy-phase16-round4-next.md` and
    `HANDOFF_2026-10-25_canopy-phase16-round6-next.md` (new; each SUPERSEDED by this file);""",
        """  - this file (new), and the round handoffs `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`,
    `HANDOFF_2026-10-25_canopy-phase16-round6-next.md` and `HANDOFF_2026-10-26_canopy-phase16-round8-next.md` (new;
    each SUPERSEDED by this file);""",
    ),
    (
        H_1025,
        """    note of turing's holders and its `gc` note;""",
        """    note of turing's holders, the `[VERIFIED]` tag after its table, and its `gc` note;""",
    ),
    # ==== The parent: A2's ledger size (Lane 16P-R8B NIT 7), A9 (MINOR 3) and O13 (Lane 16P-R8B MAJOR 2, MINORs 1
    # and 2; Lane 16P-R8A MAJORs 2 and 3).
    (
        H_PARENT,
        """ledger ~791 KB — push it""",
        """ledger ~1.3 MB (2026-10-26; ~791 KB when this was written) — push it""",
    ),
    (
        H_PARENT,
        """**A9 (cleanup, gated on A6).** Each repo's `notes/WORKTREE_CLEANUP_PROCEDURE_V2.md` (juniper-ml:
`notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`). Eligible now: canopy `…control--main--20260923-1423--3a6dea95`
(detached).""",
        """**A9 (cleanup, gated on A6).** juniper-ml worktrees per `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`;
canopy worktrees by `git -C "$HOME/Development/python/Juniper/juniper-canopy" worktree remove <path>` alone, never through canopy's
`notes/WORKTREE_CLEANUP_PROCEDURE_V2.md`, whose Step 2 pushes the branch, Step 3 fetches (a fetch can start `git gc --auto` while
canopy's five reflog-only commits have no hold, O2), Step 4 adds a canopy worktree and branch, and Step 8b pulls a non-`main` parent
into the canopy primary, the trio canopy's source (O13) (round 8 of Phase 16's review, Lane 16P-R8B). Eligible now: canopy
`…control--main--20260923-1423--3a6dea95` (detached; its HEAD reflog is one entry, `3a6dea95`, on canopy's `main`).""",
    ),
    (
        H_PARENT,
        """O13 who may stop the
trio and who pulls primaries under the freeze, and what to do about its files under `/tmp/juniper-e2e`, which `/tmp`'s 10-day age keeps
removing. Its pid files are gone, so its cascor is reapable, like the four 2026-10-10 legs. Its data service's venv holds no file, so a
third-party module the service has not yet imported cannot load, nor can anything that re-runs its interpreter; only restarting the data
service refills it. A guard pid file under the experiment root (`~/.local/state/juniper-experiments/<dir>/`,
`util/reap_pytest_orphans.bash:88`), as `util/soak_run_probe.py` writes for its probes, protects the cascor from every reaper run, never
ages, and needs no root and no restart. A file restored to `/tmp/juniper-e2e` protects only a run whose run directory resolves there
(`:89`), and ages out ten days after it was last read or written unless an `x /tmp/juniper-e2e` line in `/etc/tmpfiles.d/` excludes the
directory. A trio restarted outside `/tmp` is guarded only if its run directory is under the experiment root. Until the cascor and each
leg is stopped or so guarded, run the reaper only with `--dry-run`, and nothing that reaps; while the trio or a leg is up, run nothing
that kills by pattern (`util/kill_all_pythons.bash`, `util/juniper_worker_kill.bash`) (rounds 5 to 7 of Phase 16's review).""",
        """O13 who may stop or restart the
trio, and who pulls primaries under the freeze. Its files under `/tmp/juniper-e2e` aged out at `/tmp`'s 10 days: its pid files, and its
data service's venv, which holds no file, so a third-party module the service has not yet imported cannot load, nor can anything that
re-runs its interpreter, and only a restart gives it a venv again. It still writes there (its data service runs in that directory, and its
cascor's and canopy's logs grow in `logs/`, the cascor's past 505 MB on 2026-10-26), as the four legs do (`canopy-<port>.log`); the
owner's directive of 2026-10-26 forbids any file under `/tmp`, so neither a pid file restored there nor an `x /tmp/juniper-e2e` line is an
option, and only a stop, or a restart with its run directory outside `/tmp`, ends those writes. Since 2026-10-26 19:26:55Z (after Phase
16's freeze) guard pid files under the experiment root, `~/.local/state/juniper-experiments/e2e-trio-2026-09-22/juniper-{data,cascor,canopy}.pid`,
protect the cascor from every reaper run whose `JUNIPER_EXP_RUN_ROOT` is unset or names that root (`util/reap_pytest_orphans.bash:88`);
the four legs have theirs under `…/e2e-legs-2026-10-10/`. A guard holds only while its pid is the listener's: a trio restarted outside
`/tmp` is guarded only if its run directory is a fixed one under the experiment root or its new pids are written there. Run the reaper, or
a caller, only once each guard matches its listener (`ss -ltnpH`) and its `--dry-run` shows the cascor and the four legs protected; while
the trio or a leg is up, run nothing that kills by pattern or by port (`util/kill_all_pythons.bash`, `util/juniper_worker_kill.bash`,
`util/isolated_stack.bash --down` on its default ports, `util/ad-hoc/e2e_f037_ab_premerge_leg.bash down`) (rounds 5 to 8 of Phase 16's
review).""",
    ),
    # ==== The round-6 handoff's banner. Lane 16P-R8B NIT 3.
    (
        H_R6,
        """the landing and the work after it are h1025's.""",
        """the landing and the work after it are h1025's.
> Its owner questions are overtaken: the parent's O2 and O13 ask them, and guard pid files were written on 2026-10-26.""",
    ),
    # ==== Phase 16's PR body draft. Lane 16P-R8B MAJORs 1 and 2 and NIT 6; Lane 16P-R8A MAJOR 2 and NIT 3.
    (
        PR_DRAFT,
        """- **The trio's files under `/tmp`** aged out with the verify legs': its pid files, so its cascor is reapable like the four legs, and its data service's venv. Until the cascor and each leg is stopped or guarded by a pid file under the experiment root (the cascor's guard is the owner's, O13), the reaper runs only with `--dry-run`; nothing that kills by pattern runs while the trio or a leg is up.""",
        """- **The trio's files under `/tmp`** aged out with the verify legs': its pid files, so its cascor was reapable like the four legs, and its data service's venv. Since 2026-10-26 19:26:55Z, after the freeze, a guard pid file under the experiment root holds each of the trio's and the legs' listeners; the reaper, or a caller, runs only once each guard matches its listener and its `--dry-run` shows the cascor and the four legs protected.
- **The trio and the legs still write under `/tmp`** (their logs), which the owner's directive of 2026-10-26 forbids: a leg's restart outside `/tmp`, or its stop, is owed, and the trio's stop or restart is the owner's (O13). Nothing that kills by pattern or by port runs while the trio or a leg is up.""",
    ),
    (
        PR_DRAFT,
        """and the round handoffs `HANDOFF_2026-10-25_canopy-phase16-round4-next.md` and `HANDOFF_2026-10-25_canopy-phase16-round6-next.md` (new; each SUPERSEDED by it);""",
        """and the round handoffs `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`, `HANDOFF_2026-10-25_canopy-phase16-round6-next.md` and `HANDOFF_2026-10-26_canopy-phase16-round8-next.md` (new; each SUPERSEDED by it);""",
    ),
    (
        PR_DRAFT,
        """a note of turing's holders and its `gc` note;""",
        """a note of turing's holders, the `[VERIFIED]` tag after its table, and its `gc` note;""",
    ),
    # ==== The archive runs: round 8's run (the record).
    (
        ARCHIVE_RUNS,
        """- **Markers:** no probe holds a whole `detect-private-key` marker; `2026-10-26_phase16_r7_a_p08_markers.py` builds each
  from parts.""",
        """- **Markers:** no probe holds a whole `detect-private-key` marker; `2026-10-26_phase16_r7_a_p08_markers.py` builds each
  from parts.

## Round 8 (archived 2026-10-26)

- **Lanes:** `a` = Lane 16P-R8A, `b` = Lane 16P-R8B.
- **Scratch:** from this round the lanes' scratch is the worktree's gitignored `tmp/phase16-round8/`, not a session
  scratchpad under `/tmp` (the owner's directive, 2026-10-26). The archiver's header says "scratch path" where it
  said "tmpfs scratch path"; rounds 1 to 7's headers are unchanged (Lane 16P-R8A's MINOR 1).
- **Blob listings:** round 7's, and juniper-ml `33d3605e`.
- **Excludes:**
  - lane `a`: `replay/*`, `after/*`, `before/*`, `ext_f694/*`, `ext_33d/*`, `frozen_probes/*`, `frozen_r7/*`,
    `rebuild_stage/*`, `triage/*`, `pass_r7.py`, and `p04_turing_named_msgs.py` (the lane's own request: re-run, it
    prints transcript entries the brief did not allow, one holding an email address; `p04b_…` replaced it);
  - lane `b`: `control_gctest/*`, `ext33/*`, `ext9c/*`, `ext_tar/*`, `replay/*`, `gl/*`, and its copied tools
    `codeql_prescreen.py`, `e2e_finding_triage.py`, `list_runs.py`, `push_tool.py`, `safe_merge.py`,
    `soak_run_probe.py` and `wait_for_checks.py`.
- **Printed:** `TOTAL archive=28 left-out-copies=0 excluded=291 refused=0`, of 319 files, as its dry run had.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 291 excluded, 284 are
  copies the listings recognise, 6 are lane `a`'s reconstructions (`rebuild_stage/`) of round 7's six fixer-edited
  probes as they were before the fixer, and 1 is lane `a`'s `p04`.
- **Not archived:** lane `b`'s bash control, `p01_worktree_remove_gc_control.bash` (the archiver takes `.py` only); its
  result is in the lane's report.
- **Fixed:** 1 predicted alert in 1 file (0 `open()`, 0 import, 1 rename).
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
