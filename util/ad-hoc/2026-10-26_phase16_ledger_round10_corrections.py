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
"""Round 10's corrections to the canopy E2E ledger's Phase 16 (the port), replayable from the frozen commit ``0f552d03``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it (round 10's
reports: ``reports/e2e-canopy-2026-09-02/consensus/2026-10-26_validator_reports_phase16_port_round10.md``). Every
figure, quote and source line was re-derived by the orchestrator before use:
- the G-TMP figures, by juniper-ml#2360's own checker at ``e331326e`` (its ``:100-101`` scope, ``literal_lines`` and
  ``update_baseline`` at ``:188-212``): 222 lines in 84 files at ``76d5f2c7``, 123 in the seven round passes, 115
  inside their substitution strings, 8 in their docstrings; 293 in 94 at ``0f552d03``, 177 in the eight passes, 168
  and 9; and, against #2360's baseline, ten of this tree's other files over it, ``tests/test_claude_agent_guard.py``
  under it (20 against 23) and #2360's three ``util/ad-hoc/2026-10-26_*`` entries absent; its test's ``:503-506``;
- the ``TMPDIR`` bound, measured with JuniperCascor1's python 3.14.7 under bases in juniper-ml's primary ``tmp/``: an
  ``AF_UNIX`` path binds up to 107 bytes and not at 108; the forkserver's address
  (``multiprocessing/connection.py:82-83``, bound at ``forkserver.py:165-167``) is ``len(TMPDIR) + 32`` long, so a
  76- or 77-character ``TMPDIR`` gives one that does not bind, while ``util.py:179-183`` moves it to ``/tmp`` only from
  80; ``tempfile.py:164-174`` and ``:184-221`` skip a ``TMPDIR`` that cannot be written; ``context.py``'s forkserver
  default on Linux;
- the leg launcher's ``:53-70``, ``:77-78``, ``:92-97``, ``:108-114`` and ``:136-154``; the legs README's ``:16-26``
  and ``:108-114``; ``util/ad-hoc/restart_leg_preserving_env.py:25``;
- the reaper's filter (``:155-162``) and run-root protection (``:110-117``); the stack's ``:84-88``, ``:362-369``,
  ``:377-381``, ``:403-412``, ``:519-523``, ``:554-562`` and ``:570-577``; ``util/ad-hoc/2026-08-10_ea_finish_cells.bash``'s
  ``:33-37`` and ``:48-53``; A1's example's ``:60-66``;
- canopy's verify worktree ``…verify--pacer-731-merged--20261010-0600--25c5c887``: ``src/logs`` links to ``../logs``,
  its ``.gitignore:14`` reads ``logs/*``, and ``logs/`` holds the leg's three logs; the ledger's ``:2638-2639``;
- the archiver's ``.py``-only walk (``:107``) and what ``tmp/phase16-round8/`` and ``-round9/`` hold besides;
- #2360's moves of the reaper's ``:88`` and ``:161`` to ``:110`` and ``:196``, the stack's ``:608`` to ``:624`` and
  the ``:8211`` pre-check's comment from ``:556`` to ``:572``, and the launcher's ``:109`` and ``:113`` to ``:121`` and
  ``:125``;
- the hook's ``pass_filenames: false`` (``.pre-commit-config.yaml:285``) and the checker's root search
  (``check_doc_links.py:437-438``); the gitleaks hook's staged diff (``:312-326``);
- the archived G5 marker lines of round 8's ``b_p03``/``b_p06`` and round 9's ``b_p01``/``b_p04``.

Not part of this pass: the pre-commit helper's docstring (its link-check reason, and the gitleaks hook as a second
reason for ``git add -A``); round 10's 21 archived probes, eight edited by the CodeQL fixer and one, lane ``b``'s
``p09``, by hand for an ``empty-except`` the fixer has no rule for; the round-10 handoff, new to the tree with a
SUPERSEDED banner; this pass; and round 10's report archive and briefs. Run from the juniper-ml worktree root on a
tree whose files equal ``0f552d03``'s:

    python3 util/ad-hoc/2026-10-26_phase16_ledger_round10_corrections.py [--check]

``--check`` reports whether every substitution matches once, in order, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
H_1025 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"
H_PARENT = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md"
H_1021 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md"
H_R8 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-26_canopy-phase16-round8-next.md"
PR_DRAFT = "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md"
ARCHIVE_RUNS = "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md"

SUBS = [
    # ==== Ledger, "Who, and from what": juniper-ml's lines are f694a450's. Lane 16P-R10B MINOR 3.
    (
        LEDGER,
        """  - **canopy's manual and CHANGELOG** were read at `afed03f0`.

### The live checks on the merge (2026-10-10)""",
        """  - **canopy's manual and CHANGELOG** were read at `afed03f0`.
  - **juniper-ml's own lines** are `f694a450`'s, which this branch leaves unchanged. juniper-ml#2360 (open on
    2026-10-26) moves or rewrites each one cited in `util/reap_pytest_orphans.bash` (`:88` → `:110`, `:161` → `:196`;
    `:89` rewritten, adding the checkout's `tmp/juniper-e2e` and the legacy `/tmp/juniper-e2e` to its roots),
    `util/isolated_stack.bash` (`:557-576` → `:573-592`, `:599-602` → `:615-618`, `:608` → `:624`; `:115` rewritten)
    and `util/ad-hoc/2026-09-04_canopy_verify_instance.bash` (`:53` rewritten; every later line +12) (round 10, Lane
    16P-R10B).

### The live checks on the merge (2026-10-10)""",
    ),
    # ==== Ledger, the instruments: what the G5 rewrites' literals were. Lane 16P-R10A MINOR 6.
    (
        LEDGER,
        """    forms, a trailing `/`, the marker and import lines, a refusal and the round trip. In round 8 it also rewrote 7
    assignments in six of that round's lane `b` probes, and in round 9 6 assignments in six of that round's, whose
    scratch paths were under the home directory; a seventh round-9 probe, whose literal is in a chained call the tool
    refuses, was edited by hand and says so (round 9, Lane 16P-R9A).""",
        """    forms, a trailing `/`, the marker and import lines, a refusal and the round trip. In round 8 it also rewrote 7
    assignments in six of that round's lane `b` probes, and in round 9 6 assignments in six of that round's: their
    scratch paths, now under the home directory, in five of each, and other home-directory paths in round 8's `p03`
    (the turing transcript) and `p06` (pre-commit's gitleaks binary, beside its scratch path) and round 9's `p01` (this
    worktree's root). A seventh round-9 probe, `p04`, whose literal (the parent `Juniper/AGENTS.md`) is in a chained
    call the tool refuses, was edited by hand and says so; its marker line, not `--reverse`, gives the archived text
    (rounds 9 and 10, Lanes 16P-R9A and 16P-R10A).""",
    ),
    # ==== Ledger, round 8's record: the same. Lane 16P-R10A MINOR 6.
    (
        LEDGER,
        """    CodeQL alert the prescreen predicted on them is fixed (1 rename). Six of lane `b`'s (`p02` to `p06` and `p09`),
    whose scratch path is under the home directory from this round, failed gate G5 and are rewritten by
    `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py` (7 assignments; `--reverse` restores each as
    archived).""",
        """    CodeQL alert the prescreen predicted on them is fixed (1 rename). Six of lane `b`'s (`p02` to `p06` and `p09`)
    failed gate G5, five for their scratch path, under the home directory from this round, and `p03` for the turing
    transcript's path (`p06` also for pre-commit's gitleaks binary), and are rewritten by
    `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py` (7 assignments; `--reverse` restores each as
    archived; the literals corrected in round 10, Lane 16P-R10A).""",
    ),
    # ==== Ledger, round 9's record: its literals, and its own skipped link check. Lane 16P-R10A MINORs 4 and 6.
    (
        LEDGER,
        """    CodeQL alerts the prescreen predicted on them are fixed (2 renames). Seven of lane `b`'s carried their scratch
    path's home-directory literal: six are rewritten by `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`,
    and one, whose literal is in a chained call the tool refuses, is edited by hand and says so.""",
        """    CodeQL alerts the prescreen predicted on them are fixed (2 renames). Seven of lane `b`'s carried a
    home-directory literal, five their scratch path, `p01` this worktree's root and `p04` the parent
    `Juniper/AGENTS.md`: six are rewritten by `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`, and
    `p04`, whose literal is in a chained call the tool refuses, is edited by hand and says so. Its pre-commit run
    skipped the link check too (`SKIP=juniper-check-doc-links`), and no separate run's output is kept: the session's
    handoff (`HANDOFF_2026-10-26_canopy-phase16-round10-next.md`) records one passing on 1,655 files with
    `--exclude tmp`, and the hook's checker with its arguments passes on a clean extraction of `0f552d03` (1,655 files)
    (recorded in round 10, Lane 16P-R10A).""",
    ),
    # ==== Ledger, item 29: the canopy verify worktrees' ignored logs. Lane 16P-R10B MAJOR 1.
    (
        LEDGER,
        """    are stopped. Remove each worktree with `git worktree remove` alone, run in juniper-canopy, never through a cleanup
    procedure:""",
        """    are stopped. First copy each worktree's ignored `logs/` to a non-temporary directory: it holds the legs' own
    canopy logs since 2026-10-10 (`src/logs` links to `../logs`, which canopy's `.gitignore:14` ignores), and
    `git worktree remove` deletes ignored files (this ledger's `:2638-2639`) (round 10, Lane 16P-R10B). Then remove each
    worktree with `git worktree remove` alone, run in juniper-canopy, never through a cleanup
    procedure:""",
    ),
    # ==== Ledger, item 29: what ends the /tmp writes, and the leg restart. Lane 16P-R10B MAJORs 3 and 4; Lane
    # 16P-R10A MINOR 2.
    (
        LEDGER,
        """Only a stop, or a restart whose run directory is a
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
    keeps its log under `/tmp` while they run, which needs the owner's leave (round 9, Lanes 16P-R9A and 16P-R9B).""",
        """Only a stop, or a restart whose run directory is a
    fixed one under the experiment root and whose `TMPDIR` names an existing directory it can write, outside `/tmp`
    and `/var/tmp`, of at most 75 characters, ends a server's writes there (Python skips a `TMPDIR` it cannot write and
    uses `/tmp`, `tempfile.py:164-174`, `:197-221`; cascor's forkserver socket, `<TMPDIR>/pymp-XXXXXXXX/sock-` and 12
    hex characters, is `len(TMPDIR) + 32` long and binds only up to 107, so from 76 characters the forkserver cannot
    start and from 80 Python moves it to `/tmp`, `multiprocessing/connection.py:82-83`, `util.py:179-183`): truncating
    or deleting a log ends nothing, since each server writes through the descriptor its launch opened (the data
    service's `logs/juniper-data.log` is gone while it still serves). The trio's is O13's. A leg's is a restart before
    item 35 uses it, from its worktree: first its `down` with
    `CANOPY_VERIFY_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10`, which kills by the guard's pid
    and deletes the guard file (the launcher's `:136-154`; an `up` exits 0 as "already up" while the guard's pid lives,
    `:67-70`, and an `up` elsewhere takes the old leg's health answer for its own, `:122-127`); then, with such a
    `TMPDIR`, its `up` in that directory with the 2026-10-10 launch's recorded settings and no others
    (`reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md:21-26`):
    `CANOPY_VERIFY_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10 bash util/ad-hoc/2026-09-04_canopy_verify_instance.bash up <worktree>/src <port>`,
    adding for `:8058` and `:8059` only `CANOPY_VERIFY_DEMO_MODE=1 JUNIPER_CANOPY_CASCOR_SERVICE_URL=http://127.0.0.1:9 JUNIPER_CANOPY_JUNIPER_DATA_URL=http://127.0.0.1:9`
    (otherwise the trio's backends, `:77-78`, `:97`). Pass the port: without it the launcher uses 8052 (`:58`) and
    exits 0 as "already up" (`:67-70`). Set neither `JUNIPER_CANOPY_GIT_SHA` nor `JUNIPER_CANOPY_BUILD_DATE`, which it
    stamps only when unset (`:108-109`), and never use `util/ad-hoc/restart_leg_preserving_env.py`, which replays the
    old environment, those two included, and writes no pid file. The `up`'s pid file is the leg's guard from then on
    (`:114`); check it against `ss -ltnpH`. A demo leg starts its simulated training at launch (`:92-96`): stop it
    unless the drive needs it (the README's `:111-113`). Stopping a leg only once its drives are done keeps its log
    under `/tmp` while they run, which needs the owner's leave (O13 asks it) (rounds 9 and 10, Lanes 16P-R9A, 16P-R9B,
    16P-R10A and 16P-R10B).""",
    ),
    # ==== Ledger, item 29: the reaper check, the killers' exception and the --up pre-check. Lane 16P-R10A MINORs 3
    # and 5, NIT 3; Lane 16P-R10B MINORs 1 and 2, NIT 2.
    (
        LEDGER,
        """    Before item 35 uses a leg, before stopping or restarting one, and before any run of the reaper or of its callers
    (the service-smoke and ui-test-author skills' teardowns, `util/ad-hoc/2026-08-10_ea_finish_cells.bash`), check, in
    the environment the run will have (the reaper's roots come from `JUNIPER_EXP_RUN_ROOT`, `HOME`,
    `JUNIPER_E2E_RUN_DIR` and `TMPDIR`, `:88-89`, and its dry run prints none), that each guard's first line is the pid
    `ss -ltnpH` shows for its port, and that `--dry-run` prints PROTECT for every Juniper server then up whose command
    line the filter matches (`:161`), the trio's cascor, each leg and each process item 35 has started, and WOULD REAP
    for none of them; repeat it before each pass of a caller that reaps more than once
    (`util/ad-hoc/2026-08-10_ea_finish_cells.bash:50-52`). While the trio or a leg is up, run nothing that kills by
    pattern or by port, which no guard stops: `util/kill_all_pythons.bash`, `util/juniper_worker_kill.bash`,
    `util/isolated_stack.bash --down` on its default ports (`:599-602`), `util/isolated_stack.bash --up` on its default
    ports (it pre-checks only `:8211`, and a failed bring-up runs `--down`, `:557-576`),""",
        """    Before item 35 uses a leg, and before stopping or restarting one, check that its guard's first line is the pid
    `ss -ltnpH` shows for its port. Before any run of the reaper or of its callers (the service-smoke and
    ui-test-author skills' teardowns, `util/ad-hoc/2026-08-10_ea_finish_cells.bash`), check, in the environment the run
    will have (the reaper's roots come from `JUNIPER_EXP_RUN_ROOT`, `HOME`, `JUNIPER_E2E_RUN_DIR` and `TMPDIR`,
    `:88-89`, and its dry run prints none), that each guard's first line is the pid `ss -ltnpH` shows for its port, and
    that `--dry-run` prints PROTECT for every Juniper server then up whose command line the filter matches (`:161`):
    the trio's cascor, each leg and each of item 35's processes that it matches (one started as a bare `python`, as
    the stack starts its data service and canopy, `util/isolated_stack.bash:379`, `:521`, is no candidate and prints
    nothing), and WOULD REAP for none of them. A caller that reaps more than once runs one pass per invocation, with
    the check before each: `util/ad-hoc/2026-08-10_ea_finish_cells.bash` reaps before every cell in one unattended loop
    (`:50-52`) and takes its cells as arguments (`:35-36`) (round 10, Lanes 16P-R10A and 16P-R10B). While the trio or a
    leg is up, run nothing that kills by pattern or by port, which no guard stops, except the owner's own stop or
    restart of the trio under O13: `util/kill_all_pythons.bash`, `util/juniper_worker_kill.bash`,
    `util/isolated_stack.bash --down` on its default ports (`:599-602`), `util/isolated_stack.bash --up` on its default
    ports (it pre-checks no port, or only `:8211` under `--with-recurrence`, `:556-560`, and a failed bring-up runs
    `--down`, `:572-576`),""",
    ),
    # ==== Ledger, item 29: this worktree's removal under the owner's tmp/ ruling. Lane 16P-R10A MAJOR 3; Lane
    # 16P-R10B MAJOR 1.
    (
        LEDGER,
        """  - this phase's juniper-ml worktree `distributed-giggling-clarke`, after the merge, with `git worktree remove` alone,
    run from the main checkout by a session started there or by the owner:""",
        """  - this phase's juniper-ml worktree `distributed-giggling-clarke`, after the merge, and only once each file under
    its gitignored `tmp/` (each round's lane scratch, `blobs/`, `r<N>_archive_{dryrun,run}.txt` and `r<N>_precommit.txt`
    from round 8 on, which the rounds' records, briefs and archived probes cite or read; the archiver copies `.py`
    probes only) is no longer used by this or any other work arc and no longer needed for documentation or reference,
    and has been archived in a non-temporary directory where needed (the owner's ruling of 2026-10-26 on a work arc's
    `tmp/` files; `git worktree remove` deletes ignored files, this ledger's `:2638-2639`) (round 10, Lanes 16P-R10A
    and 16P-R10B), with `git worktree remove` alone,
    run from the main checkout by a session started there or by the owner:""",
    ),
    # ==== Ledger, item 35's own cascor: its TMPDIR, and how a venv is protected. Lane 16P-R10B MAJOR 5; Lane 16P-R10A
    # NIT 4.
    (
        LEDGER,
        """      (the owner's directive, 2026-10-26), with ports clear of the trio's and the legs' (8051 to 8053, 8058, 8059, 8101""",
        """      (the owner's directive, 2026-10-26), with `TMPDIR` an existing directory outside `/tmp` and `/var/tmp` of at
      most 75 characters (its forkserver's sockets and its data venv's builds follow `TMPDIR`, not the run directory:
      item 29; round 10, Lane 16P-R10B), with ports clear of the trio's and the legs' (8051 to 8053, 8058, 8059, 8101""",
    ),
    (
        LEDGER,
        """      experiment root, or run it from a venv there, whose command line the reaper protects (the reaper's `:113-117`)
      (rounds 4, 8 and 9, Lanes 16P-R4B, 16P-R8A, 16P-R8B and 16P-R9B).""",
        """      experiment root, or run a venv's python there by its absolute path, so that its command line names the root the
      reaper protects (the reaper's `:113-117`); one started as a bare `python` is no reaper candidate at all (`:161`)
      (rounds 4, 8, 9 and 10, Lanes 16P-R4B, 16P-R8A, 16P-R8B, 16P-R9B and 16P-R10A).""",
    ),
    # ==== Ledger, item 35's Environments: TMPDIR for every new server. Lane 16P-R10B MAJOR 5; Lane 16P-R10A MINOR 2.
    (
        LEDGER,
        """      `JUNIPER_E2E_RUN_DIR`), and build every venv there or in a repository's gitignored `tmp/`, never under `/tmp`
      (the owner's directive, 2026-10-26). The service-mode legs""",
        """      `JUNIPER_E2E_RUN_DIR`), and build every venv there or in a repository's gitignored `tmp/`, never under `/tmp`
      (the owner's directive, 2026-10-26), each with `TMPDIR` an existing directory outside `/tmp` and `/var/tmp` of at
      most 75 characters (item 29; a cascor's forkserver and a data venv's builds follow it, a canopy leg's own source
      writes nothing through it) (round 10, Lanes 16P-R10A and 16P-R10B). The service-mode legs""",
    ),
    # ==== Ledger, round 10's record.
    (
        LEDGER,
        """  - **Round 9 changed owed actions** (the leg restart, what ends the `/tmp` writes, the reaper check and the landing's
    G-TMP step), so §4 of the consensus procedure requires round 10.""",
        """  - **Round 9 changed owed actions** (the leg restart, what ends the `/tmp` writes, the reaper check and the landing's
    G-TMP step), so §4 of the consensus procedure requires round 10.
- **Round 10** (2026-10-26): two lanes on the frozen local commit `0f552d03`, briefed on round 9's pass and what came
  with it, and on what had happened since that freeze: two signed commits on juniper-ml#2360, the SessionStart hook's
  git ceiling, and, given in the session that launched the round, the owner's rulings on `tmp/` (the doc-link checker
  and local Docker builds ignore it, pytest and grep/find counts do not, full-tree and log copies may live there, and a
  work arc's files there are kept until no work arc, record or reference needs them and they are archived as needed)
  and merge approval for this phase's PR (`reports/e2e-canopy-2026-09-02/drafts/lane16PR10_common_brief.md` and
  `lane16PR10{A,B}_phase16_port_brief.md`). The reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-26_validator_reports_phase16_port_round10.md`.
  - **Lane 16P-R10A** (replay and re-derivation of round 9's pass, records, probes and docstring changes):
    SOUND-WITH-FIXES, three MAJORs, six MINORs and eight NITs. Round 9's pass replays byte for byte, its figures
    re-derive, and its 21 probes rebuild.
  - **Lane 16P-R10B** (adversarial on round 9's changes: the leg restart, what ends the `/tmp` writes, the reaper check,
    the G-TMP landing step and O13): SOUND-WITH-FIXES, five MAJORs, four MINORs and four NITs. Every round-9 finding
    was taken but the one round 9's record names.
  - Their own probes are archived as `util/ad-hoc/2026-10-26_phase16_r10_{a,b}_*.py` (21 files: 10 and 11, lane `b`'s
    named `r10_b_probes_*` after its `probes/` directory). The fixer fixed the 11 CodeQL alerts its rules cover, in 8
    files (10 `open()`, 1 rename); the twelfth, an `except` that only passes in lane `b`'s `p09`, which no rule covers,
    was fixed by hand: its `pass` gained a comment, and a header line says so. No probe holds a home-directory literal;
    twelve hold 14 G-TMP lines.
  - **What round 10 changed** (`util/ad-hoc/2026-10-26_phase16_ledger_round10_corrections.py`; each re-derived by the
    orchestrator before it was applied, the socket-path bound measured with JuniperCascor1's python):
    - the removals: this worktree only once nothing a work arc, record or reference still needs is left in its `tmp/`
      unarchived (the owner's ruling of 2026-10-26), the canopy verify worktrees only after their ignored `logs/` is
      copied out, and h1021's `sequential-coalescing-boot` likewise (Lane 16P-R10A's MAJOR 3, Lane 16P-R10B's MAJOR
      1);
    - the G-TMP step: its scope and figures (222 lines in 84 files at `76d5f2c7`, 123 in seven passes, 115 inside their
      strings; 293 in 94 at `0f552d03`, 177 in eight passes, 168 inside), #2360's state read again before each
      `update-branch` and before the merge, and, if #2360 lands first, the baseline regenerated on a checkout of the
      PR's head after `update-branch`, never in this worktree (Lane 16P-R10A's MAJORs 1 and 2 and MINOR 1, Lane
      16P-R10B's MAJOR 2 and NIT 1);
    - the `TMPDIR` bound: an existing directory, outside `/tmp` and `/var/tmp`, of at most 75 characters, since
      cascor's forkserver socket is `len(TMPDIR) + 32` long and binds only up to 107 (round 9's "under 80" is corrected
      here, not in its record), now also for item 35's cascor and new services (Lane 16P-R10B's MAJORs 3 and 5, Lane
      16P-R10A's MINOR 2);
    - the leg restart: the `up` command with its port and the demo legs' three settings, no replayed environment, the
      launcher's pid file as the guard, a demo leg's training stopped, and the restart in h1025's goal statement (Lane
      16P-R10B's MAJOR 4);
    - the reaper check: the `ss` check alone before a leg is used, stopped or restarted; PROTECT for the processes the
      filter matches, a bare `python` printing nothing; a caller that reaps more than once run one pass per
      invocation; and O13 and the PR body draft brought to the same words (Lane 16P-R10A's MINORs 3 and 5, Lane
      16P-R10B's MINOR 1);
    - O13: what a stop or a restart costs the service legs, the build a restart loads, the legs' leave asked there,
      and the kill rule's exception for the owner's own stop or restart of the trio (Lane 16P-R10B's MINOR 2);
    - the line pins: juniper-ml's lines are `f694a450`'s, and #2360 moves them (Lane 16P-R10B's MINOR 3);
    - the round handoffs: what a round that writes one owes, and `HANDOFF_2026-10-26_canopy-phase16-round10-next.md`
      in h1025's Supersedes line, recipe and Changed list and in the PR body draft's Files (Lane 16P-R10B's MINOR 4);
    - round 9's record: its own skipped link check (Lane 16P-R10A's MINOR 4); the G5 records' literals, four of which
      were not scratch paths (Lane 16P-R10A's MINOR 6);
    - h1025's link-check reason and `--up` pre-check (Lane 16P-R10A's NITs 2 and 3, Lane 16P-R10B's NIT 2), item 35's
      venv protection (Lane 16P-R10A's NIT 4), item 29's A9 citation (NIT 5), the round-8 handoff's banner (NIT 6),
      the hand edit's reversibility (NIT 7), item 35's wrap (NIT 8), and A1's own directory, ports and `TMPDIR` (Lane
      16P-R10B's NIT 4);
    - outside the pass: the pre-commit helper's docstring, with its link-check reason and the gitleaks hook's staged
      diff as a second reason for `git add -A` (Lane 16P-R10A's NIT 2, Lane 16P-R10B's NIT 3); and
      `HANDOFF_2026-10-26_canopy-phase16-round10-next.md` lands with a SUPERSEDED banner.
  - **Not taken:** Lane 16P-R10A's NIT 1, the round-9 pass's docstring lists: they record what round 9's orchestrator
    re-derived, and the pass replays unchanged; and Lane 16P-R10B's "177 of them inside the round passes' substitution
    strings": 168 are, and 9 are in docstrings (Lane 16P-R10A's MAJOR 1).
  - **The orchestrator's own `/tmp` write.** A first run of its socket-path probe, with a 128-character base, made
    Python's `multiprocessing` create a `pymp-*` directory under the system `/tmp`, removed again at exit; the probe
    now refuses such a base, and no later run wrote there.
  - **Unresolved dissent.** Unchanged: F-CANOPY-067's (Phase 13, Lane 13-B), as round 2's record states it.
  - **Round 10 changed owed actions** (the removals, the G-TMP step, the `TMPDIR` bound, the leg restart and item 35's
    servers), so §4 of the consensus procedure requires round 11.""",
    ),
    # ==== h1025: Supersedes, merge approval, the goal statement's restart, the G5 hand edit. Lane 16P-R10B MINOR 4
    # and MAJOR 4; Lane 16P-R10A NIT 7.
    (
        H_1025,
        """which both now carry a PORTED banner, and the three round handoffs, `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`,
`HANDOFF_2026-10-25_canopy-phase16-round6-next.md` and `HANDOFF_2026-10-26_canopy-phase16-round8-next.md`, which each
carry a SUPERSEDED banner.""",
        """which both now carry a PORTED banner, and the four round handoffs, `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`,
`HANDOFF_2026-10-25_canopy-phase16-round6-next.md`, `HANDOFF_2026-10-26_canopy-phase16-round8-next.md` and
`HANDOFF_2026-10-26_canopy-phase16-round10-next.md`, which each carry a SUPERSEDED banner.""",
    ),
    (
        H_1025,
        """**Merge approval**: the owner granted it in this session ("merge approval granted", 2026-10-23) for this session's PR.
It is NOT carried: ask again.""",
        """**Merge approval**: the owner granted it in this session ("merge approval granted", 2026-10-23) for this session's PR,
and again on 2026-10-26, in the session that ran round 10 (`8f251e5a-b99a-4166-a0bc-57ef62ceceed`), for its landing. It
is NOT carried: ask again.""",
    ),
    (
        H_1025,
        """3. Run item 35's drives on legs here, F-CANOPY-073's""",
        """3. Run item 35's drives on legs here, restarting each 2026-10-10 leg first as item 29's Legs bullet says, F-CANOPY-073's""",
    ),
    (
        H_1025,
        """  `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`. The rewrite is reversible and recorded.""",
        """  `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`. The tool's rewrites are reversible by its
  `--reverse`, and the hand edit by its marker line; each is recorded.""",
    ),
    # ==== h1025: the recipe's link-check reason and what a round handoff owes. Lane 16P-R10A NIT 2; Lane 16P-R10B
    # MINOR 4.
    (
        H_1025,
        """the link
   checker separately with the hook's arguments (`.pre-commit-config.yaml:264-284`) and `--exclude tmp`: the hook
   walks the directory tree, not the paths it is given (`juniper-doc-tools/juniper_doc_tools/check_doc_links.py:191`),
   so the lanes' scratch under `tmp/` fails it (round 9, Lanes 16P-R9A and 16P-R9B). Its banner and Supersedes edits
   are owed again only by a round that
   writes its own round handoff (rounds 4 and 5 ran from `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`, rounds 6
   and 7 from `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`, and round 8 from
   `HANDOFF_2026-10-26_canopy-phase16-round8-next.md`).""",
        """the link
   checker separately with the hook's arguments (`.pre-commit-config.yaml:264-284`) and `--exclude tmp`: the hook is
   given no paths and walks the whole tree (`pass_filenames: false`, `:285`;
   `juniper-doc-tools/juniper_doc_tools/check_doc_links.py:191`, `:437-438`), so the lanes' scratch under `tmp/` fails
   it (rounds 9 and 10, Lanes 16P-R9A, 16P-R9B and 16P-R10A). A round that writes its own round handoff gives it a
   SUPERSEDED banner and names it in this file's Supersedes line and Changed list, the PR body draft's Files, and its
   round's ledger record (rounds 4 and 5 ran from `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`, rounds 6 and 7
   from `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`, round 8 from
   `HANDOFF_2026-10-26_canopy-phase16-round8-next.md`, round 9 from this step, and round 10 from
   `HANDOFF_2026-10-26_canopy-phase16-round10-next.md`) (round 10, Lane 16P-R10B).""",
    ),
    # ==== h1025: the G-TMP step. Lane 16P-R10A MAJORs 1 and 2, MINOR 1; Lane 16P-R10B MAJOR 2, NIT 1.
    (
        H_1025,
        """     the required Pre-commit and Regression Tests jobs: a tracked `.py`, `.bash` or `.yml` file under `util/`,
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
     the choice in Phase 16's Consensus record (round 9, Lane 16P-R9B).""",
        """     the required Pre-commit and Regression Tests jobs: a tracked `.bash`, `.sh`, `.py`, `.yml`, `.yaml`, `.toml`,
     `.service` or `.timer` file under `util/`, `scripts/`, `tests/`, `conf/`, `.claude/` or one of the six sub-package
     directories that `conf/tmp_path_literal_baseline.json` does not list may hold no line with a system
     temp-directory path (its `:100-101`). Its baseline lists none of this branch's files, which at `76d5f2c7` hold 222
     such lines in 84 files under `util/ad-hoc/`, 123 of them in the seven round passes (115 inside their substitution
     strings, 8 in their docstrings), and at `0f552d03` 293 in 94 files, 177 in the eight passes (168 inside their
     strings, 9 in their docstrings); each round's pass and probes add more, so recount on the final tree. Read its
     state (`gh pr view 2360 --repo pcalnon/juniper-ml --json state,mergedAt`) before the push, before each
     `update-branch` and before the merge: `main` is strict, so #2360 merging at any point first makes this PR update
     again. If it has not merged, land first, and tell the owner that #2360 must regenerate its baseline
     (`python3 util/tmp_path_literal_check.py --update-baseline`) on its own tree after its `update-branch` has brought
     these files in, or its whole-scope step and baseline test (`tests/test_tmp_path_literal_check.py:503-506`) fail on
     them. If it has merged, this PR's checks fail after `update-branch`: never append the allow pragma inside a pass's
     strings (the pass would no longer replay, and the ledger would carry the comment); ask the owner whether to list
     these files in the baseline or to rewrite their literals reversibly as G5's were, and record the choice in Phase
     16's Consensus record. To list them, push and `update-branch` without the baseline (it is absent at `f694a450`, so
     a copy pushed first is an add/add conflict with `main`'s), then run `--update-baseline` on a checkout of the PR's
     head, check that its diff only adds this branch's files, push that one file as a further signed commit, and add it
     to the PR body's Files. Never run it in this worktree, whose other files are `f694a450`'s: it would raise ten files
     #2360 cleaned back to their old counts, write 20 for `tests/test_claude_agent_guard.py` (23 on `main`) and drop
     #2360's three `util/ad-hoc/2026-10-26_*` entries, which then fail after `update-branch` (rounds 9 and 10, Lanes
     16P-R9B, 16P-R10A and 16P-R10B).""",
    ),
    # ==== h1025, item 29: its A9 citation, the canopy worktrees' logs, this worktree's removal. Lane 16P-R10A NIT 5
    # and MAJOR 3; Lane 16P-R10B MAJOR 1.
    (
        H_1025,
        """never through a cleanup procedure (the parent's A9). Look before""",
        """never through a cleanup procedure (for canopy's worktrees, the parent's A9). Look before""",
    ),
    (
        H_1025,
        """Both are detached; their `logs/` is gitignored.
     Remove each with""",
        """Both are detached; their `logs/` is gitignored and holds the legs'
     own canopy logs since 2026-10-10 (`src/logs` links to `../logs`, which canopy's `.gitignore:14` ignores): `git
     worktree remove` deletes it, so copy it to a non-temporary directory first (the ledger's own rule, its
     `:2638-2639`; round 10, Lane 16P-R10B). Remove each with""",
    ),
    (
        H_1025,
        """   - **This worktree,** after the merge and after the last round's probes are archived (its gitignored `tmp/` holds
     the lanes' scratch from round 8 on, and `git worktree remove` deletes it), with `git worktree remove` alone, run
     from the main checkout by a session""",
        """   - **This worktree,** after the merge, and only once each file under its gitignored `tmp/` (each round's lane
     scratch, `blobs/`, `r<N>_archive_{dryrun,run}.txt` and `r<N>_precommit.txt` from round 8 on, which the rounds'
     records, briefs and archived probes cite or read) is no longer used by this or any other work arc and no longer
     needed for documentation or reference, and has been archived in a non-temporary directory where needed: archiving
     the `.py` probes alone does not meet it (the owner's ruling of 2026-10-26; `git worktree remove` deletes ignored
     files) (round 10, Lanes 16P-R10A and 16P-R10B). Then remove it with `git worktree remove` alone, run from the main
     checkout by a session""",
    ),
    # ==== h1025, item 29's Legs: the restart. Lane 16P-R10B MAJORs 3 and 4; Lane 16P-R10A MINOR 2.
    (
        H_1025,
        """     which kills by that pid, never by port (an `up` exits 0 as "already up" while the guard's pid lives, `:67-70`,
     and an `up` elsewhere takes the old leg's health answer for its own, `:122-127`); then its `up` in that directory
     with the environment it was launched with, which the launcher otherwise fills with the trio's backends (`:77-78`,
     `:97`): for `:8058` and `:8059`, `CANOPY_VERIFY_DEMO_MODE=1` and both service URLs at `http://127.0.0.1:9`
     (`reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md:25-26`). A restarted leg is a new process (item 35).
     Stopping a leg only once its drives are done keeps its log under `/tmp` while they run, which needs the owner's
     leave. After a stop, check `ss -ltnH` (rounds 4 to 9, Lanes 16P-R4B, 16P-R5A, 16P-R5B, 16P-R7B, 16P-R8A, 16P-R8B,
     16P-R9A and 16P-R9B).""",
        """     which kills by that pid, never by port, and deletes the guard file (`:136-154`; an `up` exits 0 as "already up"
     while the guard's pid lives, `:67-70`, and an `up` elsewhere takes the old leg's health answer for its own,
     `:122-127`); then, with `TMPDIR` an existing directory outside `/tmp` and `/var/tmp` of at most 75 characters (item
     29's ledger text gives why), its `up` in that directory with the 2026-10-10 launch's recorded settings and no others
     (`reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md:21-26`):
     `CANOPY_VERIFY_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10 bash util/ad-hoc/2026-09-04_canopy_verify_instance.bash up <worktree>/src <port>`,
     adding for `:8058` and `:8059` only `CANOPY_VERIFY_DEMO_MODE=1 JUNIPER_CANOPY_CASCOR_SERVICE_URL=http://127.0.0.1:9 JUNIPER_CANOPY_JUNIPER_DATA_URL=http://127.0.0.1:9`
     (otherwise the trio's backends, `:77-78`, `:97`). Pass the port: without it the launcher uses 8052 (`:58`) and
     exits 0 as "already up" (`:67-70`). Set neither `JUNIPER_CANOPY_GIT_SHA` nor `JUNIPER_CANOPY_BUILD_DATE`, which it
     stamps only when unset (`:108-109`), and never use `util/ad-hoc/restart_leg_preserving_env.py`, which replays the
     old environment, those two included, and writes no pid file. The `up`'s pid file is the leg's guard from then on
     (`:114`); check it against `ss -ltnpH`. A demo leg starts its simulated training at launch (`:92-96`): stop it
     unless the drive needs it (the README's `:111-113`). A restarted leg is a new process (item 35). Stopping a leg
     only once its drives are done keeps its log under `/tmp` while they run, which needs the owner's leave (O13 asks
     it). After a stop, check `ss -ltnH` (rounds 4 to 10, Lanes 16P-R4B, 16P-R5A, 16P-R5B, 16P-R7B, 16P-R8A, 16P-R8B,
     16P-R9A, 16P-R9B, 16P-R10A and 16P-R10B).""",
    ),
    # ==== h1025, the reaper rule: PROTECT for matching processes, one pass per invocation, the O13 exception, the
    # --up pre-check. Lane 16P-R10A MINORs 3 and 5, NIT 3; Lane 16P-R10B MINORs 1 and 2, NIT 2.
    (
        H_1025,
        """     `ss -ltnpH`, and that `--dry-run` prints PROTECT for every Juniper server then up whose command line the filter
     matches (`:161`), the trio's cascor, each leg and each process item 35 has started, and WOULD REAP for none of
     them; repeat it before each pass of a caller that reaps more than once
     (`util/ad-hoc/2026-08-10_ea_finish_cells.bash:50-52`). Its callers are""",
        """     `ss -ltnpH`, and that `--dry-run` prints PROTECT for every Juniper server then up whose command line the filter
     matches (`:161`): the trio's cascor, each leg and each of item 35's processes that it matches (one started as a
     bare `python`, as the stack starts its data service and canopy, `util/isolated_stack.bash:379`, `:521`, is no
     candidate and prints nothing), and WOULD REAP for none of them. A caller that reaps more than once runs one pass
     per invocation, with the check before each: `util/ad-hoc/2026-08-10_ea_finish_cells.bash` reaps before every cell
     in one unattended loop (`:50-52`) and takes its cells as arguments (`:35-36`) (round 10, Lanes 16P-R10A and
     16P-R10B). Its callers are""",
    ),
    (
        H_1025,
        """While the trio or a leg is up, run nothing that kills by
     pattern or by port, which no guard stops: `util/kill_all_pythons.bash` (the two skills' last resort),""",
        """While the trio or a leg is up, run nothing that kills by
     pattern or by port, which no guard stops, except the owner's own stop or restart of the trio under O13:
     `util/kill_all_pythons.bash` (the two skills' last resort),""",
    ),
    (
        H_1025,
        """(it pre-checks only `:8211`, and a failed bring-up runs
     `--down`, `:557-576`)""",
        """(it pre-checks no port, or only `:8211` under
     `--with-recurrence`, `:556-560`, and a failed bring-up runs `--down`, `:572-576`)""",
    ),
    # ==== h1025, item 35: the two commits' wrap, TMPDIR for new legs and services and for its cascor. Lane 16P-R10A
    # NIT 8 and MINOR 2; Lane 16P-R10B MAJOR 5.
    (
        H_1025,
        """   - **The two commits.** For a comparison, use the merge and its parent (the four 2026-10-10 legs' worktrees; a restarted leg is a new process, item 29),
     or `main` and a
     pre-#731 tree,""",
        """   - **The two commits.** For a comparison, use the merge and its parent (the four 2026-10-10 legs' worktrees; a
     restarted leg is a new process, item 29), or `main` and a pre-#731 tree,""",
    ),
    (
        H_1025,
        """Start every new leg or service with its run directory under the experiment root,
     never under `/tmp` (the owner's directive, 2026-10-26) (rounds 7 and 8, Lanes 16P-R7B, 16P-R8A and 16P-R8B).""",
        """Start every new leg or service with its run directory under the experiment root,
     never under `/tmp` (the owner's directive, 2026-10-26), and with `TMPDIR` an existing directory outside `/tmp` and
     `/var/tmp` of at most 75 characters (item 29; a cascor's forkserver and a data venv's builds follow it) (rounds 7,
     8 and 10, Lanes 16P-R7B, 16P-R8A, 16P-R8B and 16P-R10B).""",
    ),
    (
        H_1025,
        """       clear of the trio's and the legs'; it also starts its own data service and canopy; A1's example,""",
        """       clear of the trio's and the legs', and with `TMPDIR` an existing directory outside `/tmp` and `/var/tmp` of at
       most 75 characters (item 29); it also starts its own data service and canopy; A1's example,""",
    ),
    # ==== h1025, Key context: the line pin. Lane 16P-R10B MINOR 3.
    (
        H_1025,
        """- **Gate G-TMP** (juniper-ml#2360, open on 2026-10-26): see Remaining step 1.""",
        """- **Gate G-TMP** (juniper-ml#2360, open on 2026-10-26): see Remaining step 1.
- **Line citations.** juniper-ml's are `f694a450`'s, which this branch leaves unchanged; juniper-ml#2360 moves the
  reaper's, the stack's and the leg launcher's (the ledger's Phase 16, "Who, and from what"; round 10, Lane 16P-R10B).""",
    ),
    # ==== h1025, Changed: the round-10 handoff. Lane 16P-R10B MINOR 4.
    (
        H_1025,
        """  - this file (new), and the round handoffs `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`,
    `HANDOFF_2026-10-25_canopy-phase16-round6-next.md` and `HANDOFF_2026-10-26_canopy-phase16-round8-next.md` (new;
    each SUPERSEDED by this file);""",
        """  - this file (new), and the round handoffs `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`,
    `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`, `HANDOFF_2026-10-26_canopy-phase16-round8-next.md` and
    `HANDOFF_2026-10-26_canopy-phase16-round10-next.md` (new; each SUPERSEDED by this file);""",
    ),
    # ==== The parent: A1's own directory, ports and TMPDIR; O13's TMPDIR, costs, legs' leave, reaper check and kill
    # rule. Lane 16P-R10B MAJOR 3, MINORs 1 and 2, NIT 4.
    (
        H_PARENT,
        """`~/.local/state/juniper-experiments/<dir>`).""",
        """`~/.local/state/juniper-experiments/<dir>`, a directory of its own, never `e2e-trio-2026-09-22` or `e2e-legs-2026-10-10`, with 8052,
8053, 8058 and 8059 added to its `FORBIDDEN_PORTS` (`:63`), and run it with `TMPDIR` an existing directory outside `/tmp` and `/var/tmp` of
at most 75 characters (round 10 of Phase 16's review)).""",
    ),
    (
        H_PARENT,
        """Only a stop, or a restart whose run directory is a fixed one under the experiment root and whose `TMPDIR` is outside `/tmp` and
under 80 characters (else cascor's forkserver sockets fall back to `/tmp`), ends those writes:""",
        """Only a stop, or a restart whose run directory is a fixed one under the experiment root and whose `TMPDIR` names an existing directory
it can write, outside `/tmp` and `/var/tmp`, of at most 75 characters (Python skips a `TMPDIR` it cannot write and uses `/tmp`; cascor's
forkserver socket is `len(TMPDIR) + 32` long and binds only up to 107, so from 76 characters the forkserver cannot start and from 80
Python moves it to `/tmp`), ends those writes:""",
    ),
    (
        H_PARENT,
        """The choices: stop the trio; restart it so (a stop or a restart loses the cascor's in-memory network, "2/68/2" by the Lane A traps,
which are unverified, and a resumed snapshot restores it without its metrics history); or let it write under `/tmp` until a named date or
item. Stopping it also ends the cascor primary's freeze (P6, also unverified).""",
        """The choices: stop the trio; restart it so; or let it write under `/tmp` until a named date or item. A stop or a restart loses the cascor's
in-memory network ("2/68/2" by the Lane A traps, which are unverified and also say a resumed snapshot has no metrics history) and the
service legs' backends (`:8052` and `:8053` read its `:8202` and `:8101`): after a stop they have none, after a restart a fresh cascor, so
their drives no longer compare with 2026-10-10. A restart also loads the cascor, canopy and data checkouts as they are then
(`util/isolated_stack.bash:86-88`, `:368`) and keeps the cascor primary's freeze; a stop ends it (P6, also unverified). The same question
asks leave for the four legs to keep logging under `/tmp` until item 35's drives on them end, instead of their restart (item 29).""",
    ),
    (
        H_PARENT,
        """run's own environment, protects every matching Juniper server, item 35's included, and reaps none, repeated before each pass of a caller
that reaps more than once; while the trio or a leg is up, run nothing that kills by pattern or by port (`util/kill_all_pythons.bash`,""",
        """run's own environment, prints PROTECT for every Juniper server its filter matches (the trio's cascor, the legs and item 35's own; one
started as a bare `python` prints nothing) and WOULD REAP for none of them, repeated before each pass of a caller that reaps more than
once, which runs one pass per invocation; while the trio or a leg is up, run nothing that kills by pattern or by port, except the owner's
own stop or restart of the trio under this question (`util/kill_all_pythons.bash`,""",
    ),
    (
        H_PARENT,
        """`util/ad-hoc/e2e_f037_ab_premerge_leg.bash down`, `util/ad-hoc/e2e_canopy_leg_restart.bash`) (rounds 5 to 9 of Phase 16's review).""",
        """`util/ad-hoc/e2e_f037_ab_premerge_leg.bash down`, `util/ad-hoc/e2e_canopy_leg_restart.bash`) (rounds 5 to 10 of Phase 16's review).""",
    ),
    # ==== h1021: sequential-coalescing-boot's ignored files. Lane 16P-R10B MAJOR 1.
    (
        H_1021,
        """Item 9: remove `sequential-coalescing-boot` with
> `git worktree remove` alone, and keep its branch,""",
        """Item 9: remove `sequential-coalescing-boot` with
> `git worktree remove` alone, after copying any work-arc file in its ignored `tmp/` or `logs/` to a non-temporary directory
> (the owner's ruling of 2026-10-26; Phase 16's round 10), and keep its branch,""",
    ),
    (
        H_1021,
        """   worktree with `git worktree remove` alone, never through
   `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`, whose Step 10 deletes the branch, and keep""",
        """   worktree with `git worktree remove` alone, after copying any work-arc file in its ignored `tmp/` or `logs/` to a
   non-temporary directory (the owner's ruling of 2026-10-26; Phase 16's round 10), never through
   `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`, whose Step 10 deletes the branch, and keep""",
    ),
    # ==== The round-8 handoff's banner: its O13 question lives on. Lane 16P-R10A NIT 6.
    (
        H_R8,
        """> owner's directive rules out an `x` line or a pid file under `/tmp`.""",
        """> owner's directive rules out an `x` line or a pid file under `/tmp`; its O13 question's choice, to restart the trio or
> let it write, lives on in the parent's O13 (round 10, Lane 16P-R10A).""",
    ),
    # ==== The PR body draft: the reaper check, the TMPDIR bound, the round-10 handoff, the hand edit. Lane 16P-R10B
    # MAJOR 3, MINORs 1 and 4; Lane 16P-R10A NIT 7.
    (
        PR_DRAFT,
        """listeners; the reaper, or a caller, runs only once each guard matches its listener and its `--dry-run`, in the run's own environment, protects every matching Juniper server, item 35's included, and reaps none.""",
        """listeners;
  the reaper, or a caller, runs only once each guard matches its listener and its `--dry-run`, in the run's own environment, prints PROTECT for every Juniper server its filter matches, item 35's included, and WOULD REAP for none of them, repeated before each pass of a caller that reaps more than once.""",
    ),
    (
        PR_DRAFT,
        """Only a stop, or a restart under the experiment root with a `TMPDIR` outside `/tmp` and under 80 characters, ends that: a leg's restart, with its own launch settings, is owed""",
        """Only a stop, or a restart under the experiment root with an existing `TMPDIR` outside `/tmp` and `/var/tmp` of at most 75 characters, ends that: a leg's restart, with its recorded launch settings, is owed""",
    ),
    (
        PR_DRAFT,
        """`HANDOFF_2026-10-25_canopy-phase16-round6-next.md` and `HANDOFF_2026-10-26_canopy-phase16-round8-next.md` (new; each SUPERSEDED by it);""",
        """`HANDOFF_2026-10-25_canopy-phase16-round6-next.md`, `HANDOFF_2026-10-26_canopy-phase16-round8-next.md` and `HANDOFF_2026-10-26_canopy-phase16-round10-next.md` (new; each SUPERSEDED by it);""",
    ),
    (
        PR_DRAFT,
        """(83 probes: 70 of 2026-10-10 and 13 of rounds 8 and 9, one by hand; reversible)""",
        """(83 probes: 70 of 2026-10-10 and 13 of rounds 8 and 9; the tool's 82 reversible by its `--reverse`, the one by hand by its marker line)""",
    ),
    # ==== The probe-archive record: the G5 literals of rounds 8 and 9, and round 10's run. Lane 16P-R10A MINOR 6.
    (
        ARCHIVE_RUNS,
        """- **Rewritten for G5:** six of lane `b`'s probes (`p02`, `p03`, `p04`, `p05`, `p06`, `p09`), whose scratch path, now
  under the home directory, failed gate G5: 7 assignments, by `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`;
  each carries the marker line, and `--reverse` restores it as archived (recorded in round 9).""",
        """- **Rewritten for G5:** six of lane `b`'s probes (`p02`, `p03`, `p04`, `p05`, `p06`, `p09`), which failed gate G5,
  five for their scratch path, now under the home directory, and `p03` for the turing transcript's path (`p06` also
  for pre-commit's gitleaks binary): 7 assignments, by `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`;
  each carries the marker line, and `--reverse` restores it as archived (recorded in round 9; corrected in round 10).""",
    ),
    (
        ARCHIVE_RUNS,
        """- **Rewritten for G5:** seven of lane `b`'s probes carried their scratch path's home-directory literal: six (`p01`,
  `p02`, `p05`, `p06`, `p07`, `p08`) by `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`, 6 assignments,
  each with its marker line; and `p04`, whose literal is in a chained call the tool refuses, by hand, with a marker
  line that gives the archived text.
- **Markers:** no probe holds a whole `detect-private-key` marker.""",
        """- **Rewritten for G5:** seven of lane `b`'s probes carried a home-directory literal, five their scratch path, `p01`
  this worktree's root and `p04` the parent `Juniper/AGENTS.md`: six (`p01`, `p02`, `p05`, `p06`, `p07`, `p08`) by
  `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`, 6 assignments, each with its marker line; and `p04`,
  whose literal is in a chained call the tool refuses, by hand, with a marker line that gives the archived text
  (corrected in round 10).
- **Markers:** no probe holds a whole `detect-private-key` marker.

## Round 10 (archived 2026-10-26)

- **Lanes:** `a` = Lane 16P-R10A, `b` = Lane 16P-R10B.
- **Blob listings:** round 9's, and juniper-ml `0f552d03`.
- **Excludes:**
  - lane `a`: `replay/*`, `frozen0f/*`, `src_f694/*`, `tree76/*`, `tree0f/*`, `arch0f/*`, `arch_all/*`, `full0f/*`,
    `dl_pr2360/*` (juniper-ml#2360's files, downloaded), `archiver_0f.py`, `fixer_0f.py`, `g5check_0f.py`, `pass8.py`,
    `pass9.py`, `precommit_helper_0f.py`, `prescreen_0f.py`, `rewrite_0f.py`, `triage_0f.py`;
  - lane `b`: `f/*`, `dl_pr2360/*`, `replay/*`, `want/*`, `sockt/*`, `replay_pass_r9.py`, `cascor_constants_main.py`,
    `cascor_constants_model_main.py`, `data_settings_main.py` (the last three downloaded from cascor's and
    juniper-data's `main`).
- **Printed:** `TOTAL archive=21 left-out-copies=0 excluded=8658 refused=0`, of 8,679 files, as its dry run had.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 8,658 excluded, 8,651
  are copies the listings recognise, and 7 are downloads no listing holds: lane `a`'s four juniper-ml#2360 files
  (`dl_pr2360/`) and lane `b`'s three from cascor's and juniper-data's `main`.
- **Names:** lane `b`'s probes sit under its `probes/`, so they are archived as `2026-10-26_phase16_r10_b_probes_*.py`.
- **Fixed:** 11 predicted alerts in 8 files (10 `open()`, 0 import, 1 rename). The twelfth, an `except` that only
  passes (`empty-except`) in lane `b`'s `p09`, has no rule in the fixer, which refused the batch: its `pass` gained a
  comment by hand, with a header line that says so, and the fixer then ran on the rest.
- **G5:** no probe holds a home-directory literal (0 lines in 21 files).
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
