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
"""Round 7's corrections to the canopy E2E ledger's Phase 16 (the port), replayable from the frozen commit ``9c285e55``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it (round 7's
reports: ``reports/e2e-canopy-2026-09-02/consensus/2026-10-26_validator_reports_phase16_port_round7.md``). Every
figure, quote and source line was re-derived by the orchestrator before use: the reaper's two roots (``:88``,
``:89``) and its depth; ``util/soak_run_probe.py``'s guard path (``:329-342``); the service-smoke and ui-test-author
skills' reaper and last-resort lines and their ``disable-model-invocation``; ``util/kill_all_pythons.bash:4`` and
``util/juniper_worker_kill.bash:4``; ``util/isolated_stack.bash``'s ``:86``, ``:368`` and its ``down``'s pid-file
removal (``:608``); the launcher's run directory (``:53``) and ``down`` (``:133-155``); the cleanup procedure's
fetch and Phase 7 pull; the trio canopy's working directory; ``/usr/lib/tmpfiles.d/tmp.conf``'s bytes; ``/tmp``'s
mount options; #2263's head and commits; the port README's table; h1021's note; and the parent's closed-items table.

Not part of this pass: the orchestrator's four gate helpers, now archived as
``util/ad-hoc/2026-10-26_phase16_orchestrator_{table_cells,email_secret_scan,excluded_by_content,probe_archive_wrapper}.py``
(new; Lane 16P-R7B's MINOR 5); round 7's 20 archived probes, six of them edited by the CodeQL fixer; its report
archive and briefs. Run from the juniper-ml worktree root on a tree whose files equal ``9c285e55``'s:

    python3 util/ad-hoc/2026-10-26_phase16_ledger_round7_corrections.py [--check]

``--check`` reports whether every substitution matches once, in order, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
H_1025 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"
H_PARENT = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md"
H_1021 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md"
H_R4 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-round4-next.md"
H_R6 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-round6-next.md"
PR_DRAFT = "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md"
TURING = "reports/e2e-canopy-2026-09-02/phase16-port/turing_messages_2026-10-25.md"
PORT_README = "reports/e2e-canopy-2026-09-02/phase16-port/README.md"
ARCHIVE_RUNS = "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md"

SUBS = [
    # ==== Still owed: item 29. Lane 16P-R7B MAJOR 2 (the canopy removal), MINOR 4 (the legs' guard files), MAJOR 1
    # and MINOR 1 (the rule ends on protection; the callers and pattern killers), Lane 16P-R7A MINOR 1 and NIT 3.
    (
        LEDGER,
        """    (`:8052`, `:8053`, `:8058`, `:8059`), once item 35's drives have been run there or moved elsewhere. The legs' pid
    files have aged out of `/tmp`, so the launcher's `down` cannot stop them and the reaper's pid-file key no longer
    protects them. Before item 35 uses them, or before stopping them, write each listener's pid back to
    `/tmp/juniper-e2e/canopy-<port>.pid`, only after confirming its working directory is its verify worktree's `src/`
    (`:8052` and `:8058` the merge's, `:8053` and `:8059` the parent's), and within ten days of its use, since `/tmp`
    ages it too; stop a leg only by that pid (rounds 4 and 5, Lanes 16P-R4B, 16P-R5A and 16P-R5B). The trio's pid
    files aged out with them, so its cascor (`:8202`), like the four legs, matches the reaper's candidate filter with
    neither protection key, and its data service's venv under `/tmp/juniper-e2e` holds no file. Until the owner rules
    on the trio (O13) and the legs are stopped, run the reaper only with `--dry-run` and run nothing that reaps (the
    service-smoke skill's teardown does). A restored pid file protects only a reaper run whose run directory is
    `/tmp/juniper-e2e` (the reaper's `:89`), and only for ten days (rounds 5 and 6, Lanes 16P-R5B, 16P-R6A and
    16P-R6B);""",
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
    ),
    # Item 35. Lane 16P-R7B MINOR 2: the guidance for a drive that needs juniper-data.
    (
        LEDGER,
        """    - **Environments.** Install dash 4.4.1, or the wheel with its lock, into a venv of its own, never
      `JuniperCanopy1`, which the four 2026-10-10 legs serve from; Phase 14 kept each dash in a venv of its own.""",
        """    - **Environments.** Install dash 4.4.1, or the wheel with its lock, into a venv of its own, never
      `JuniperCanopy1`, which the four 2026-10-10 legs serve from; Phase 14 kept each dash in a venv of its own. The
      service-mode legs `:8052` and `:8053` read the trio's data service, whose venv has aged out (item 29): fix before
      each run whether the drive needs juniper-data, and if it does, check that a dataset request answers, or point the
      leg at a data service of its own (round 7, Lane 16P-R7B).""",
    ),
    # ==== Consensus record, round 6's. Lane 16P-R7A MINOR 4: the lane said "almost every figure".
    (
        LEDGER,
        """The pass replays byte for byte, its figures re-derive, and round 5's 21 probes
    rebuild from their sources.""",
        """The pass replays byte for byte, almost every figure it adds re-derives, and
    round 5's 21 probes rebuild from their sources.""",
    ),
    # Lane 16P-R7B NIT 1: Lane 16P-R6A's NIT 3 asked only for a record, so it belongs among what round 6 changed.
    (
        LEDGER,
        """      body draft's Files list, and the round-6 handoff in its Supersedes line (both lanes); and wording.""",
        """      body draft's Files list, and the round-6 handoff in its Supersedes line (both lanes); and wording;
    - a record Lane 16P-R6A's NIT 3 asked for: round 5's substitution for the cleanup row (Lane 16P-R5B's MAJOR 2) sits
      under the comment of the one before it (moved here from Not taken in round 7, Lane 16P-R7B's NIT 1).""",
    ),
    (
        LEDGER,
        """    - Lane 16P-R6A's NITs 3 and 4 as edits, since round 5's pass is a record: its substitution for the cleanup row
      (Lane 16P-R5B's MAJOR 2) sits under the comment of the one before it, and its docstring's "the empty run
      directory" means empty of pid files.""",
        """    - Lane 16P-R6A's NIT 4 as an edit, since round 5's pass is a record: its docstring's "the empty run directory"
      means empty of pid files.""",
    ),
    # Consensus record, round 5's. Lane 16P-R7A NIT 1: lanes' probes have parsed the list.
    (
        LEDGER,
        """    - Lane 16P-R5B's NIT 9: the comma inside the fixer's header list, which people read and no tool parses; changing
      it now would give the archived probes' headers two forms (reason added in round 6).""",
        """    - Lane 16P-R5B's NIT 9: the comma inside the fixer's header list, which no review tool parses (only lanes' probes
      have, and Lane 16P-R4A's miscounted it); changing it now would give the archived probes' headers two forms
      (reason added in round 6, corrected in round 7).""",
    ),
    # Round 7's record.
    (
        LEDGER,
        """  - **Round 6 changed owed actions** (the reaper rule, O13 and A9's holds), so §4 of the consensus procedure requires
    round 7.""",
        """  - **Round 6 changed owed actions** (the reaper rule, O13 and A9's holds), so §4 of the consensus procedure requires
    round 7.
- **Round 7** (2026-10-26): two lanes on the frozen local commit `9c285e55`, briefed on round 6's pass and what came
  with it only (`reports/e2e-canopy-2026-09-02/drafts/lane16PR7_common_brief.md` and
  `lane16PR7{A,B}_phase16_port_brief.md`). The reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-26_validator_reports_phase16_port_round7.md`.
  - **Lane 16P-R7A** (replay and re-derivation of round 6's pass, records and probes): SOUND-WITH-FIXES, one MAJOR,
    seven MINORs and six NITs. The pass replays byte for byte, the turing record matches its transcript character for
    character, and round 6's 25 probes rebuild from their sources.
  - **Lane 16P-R7B** (adversarial on round 6's changes: the reaper rule, the trio, the holders and the landing):
    SOUND-WITH-FIXES, two MAJORs, five MINORs and eight NITs. Round 6 answered all of round 6's findings, and A9 holds
    every canopy worktree A6 names as a holder.
  - Their own probes are archived as `util/ad-hoc/2026-10-26_phase16_r7_{a,b}_*.py` (20 files: 13 and 7); the 9 CodeQL
    alerts the prescreen predicted on them are fixed (8 `open()`, 1 import).
  - **What round 7 changed** (`util/ad-hoc/2026-10-26_phase16_ledger_round7_corrections.py`, with the orchestrator's
    four gate helpers archived outside it; each re-derived by the orchestrator before it was applied):
    - the reaper rule now ends on protection, not on a ruling: for the trio's cascor (the owner's, O13) and each leg, a
      stop or a guard pid file under the experiment root, which every reaper run reads, whatever `TMPDIR` is, and
      `/tmp` never ages. Its callers wait on it, the ui-test-author skill's teardown among them, and what kills by
      pattern (`util/kill_all_pythons.bash`, `util/juniper_worker_kill.bash`) waits while the trio or a leg is up. The
      parent's O13, which ended the rule on the owner's answer alone, now agrees (Lane 16P-R7A's MAJOR 1 and MINORs 1
      and 2, Lane 16P-R7B's MAJOR 1 and MINOR 1);
    - item 29: the canopy verify worktrees go by `git worktree remove` alone, since the cleanup procedure's fetch and
      Phase 7 pull reach the canopy primary the trio's canopy runs from (Lane 16P-R7B's MAJOR 2), and the legs' guard
      files go under the experiment root, out of reach of `/tmp`'s age and the trio's `down` (Lane 16P-R7B's MINOR 4);
    - the data venv: what can still load, and item 35's check before a drive that needs juniper-data (Lane 16P-R7B's
      MINOR 2, Lane 16P-R7A's NIT 2);
    - h1021's RENUMBERED note, which turing's provenance ref made false (Lane 16P-R7B's MINOR 3); the round handoffs'
      banners and the next-round recipe, with the rounds each handoff ran (Lane 16P-R7A's MINOR 6, Lane 16P-R7B's NIT
      7);
    - the orchestrator's gate helpers, archived under `util/ad-hoc/` (Lane 16P-R7B's MINOR 5);
    - round 5's and 6's records (Lane 16P-R7A's MINOR 4 and NIT 1, Lane 16P-R7B's NIT 1); the port README's table (Lane
      16P-R7A's MINOR 5); A6's paragraph of turing's holders and the tag above it (Lane 16P-R7A's MINOR 7, Lane
      16P-R7B's NITs 4 and 5); turing's address and the second message's two times (Lane 16P-R7B's NITs 6 and 8, Lane
      16P-R7A's NIT 5); the closed-items table's name (Lane 16P-R7B's NIT 2); and wording (Lane 16P-R7A's NITs 3 and
      4).
  - **Not taken:**
    - Lane 16P-R7A's MINOR 3 and Lane 16P-R7B's NIT 3: `/usr/lib/tmpfiles.d/tmp.conf` reads `q /tmp 1777 root root
      10d`, lowercase, by its bytes on 2026-10-26; the `Q` both lanes quote is the stack's comment's (`:356`).
    - Lane 16P-R7A's NIT 6 as edits, since round 6's pass is a record: its Supersedes comment names the round-6
      handoff's step 3, not a lane; its PR body draft's turing-exchange line sits under a comment naming lanes that did
      not raise it; and its record took Lane 16P-R6B's NIT 7 in Lane 16P-R6A's NIT 2's form without saying so.
    - Lane 16P-R7B's NIT 4 in its proposed form: the paragraph stays beside the table it annotates, and the tag after
      it now names the rows it verified.
  - **Unresolved dissent.** Unchanged: F-CANOPY-067's (Phase 13, Lane 13-B), as round 2's record states it.
  - **Round 7 changed owed actions** (the reaper rule's end, O13's options and item 29's canopy removal), so §4 of the
    consensus procedure requires round 8.""",
    ),
    # ==== The new handoff. Lane 16P-R7A MINOR 6 and Lane 16P-R7B NIT 7: the recipe, and the rounds each handoff ran.
    (
        H_1025,
        """   freeze and new `lane16PR<N>*` briefs written from the previous round's, leaving out its one-time banner and
   Supersedes edits (round 4 ran from `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`).""",
        """   freeze and new `lane16PR<N>*` briefs written from the previous round's. Its banner and Supersedes edits are owed
   again only by a round that writes its own round handoff (rounds 4 and 5 ran from
   `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`, and rounds 6 and 7 from
   `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`).""",
    ),
    # Lane 16P-R7B NIT 8: the recipient's last known address.
    (
        H_1025,
        """by SendMessage to the name `ListAgents` shows for it,""",
        """by SendMessage to the name `ListAgents` shows for it
       (`canopy` on 2026-10-26; its last known address is `bridge:session_011j1znxy4Jepp12tWeSU5VT`),""",
    ),
    # Lane 16P-R7B MAJOR 2: the canopy verify worktrees go by `git worktree remove` alone.
    (
        H_1025,
        """     (the legs serve from their `src/`). Both are detached; their `logs/` is gitignored.""",
        """     (the legs serve from their `src/`). Both are detached; their `logs/` is gitignored. Remove each with
     `git -C "$HOME/Development/python/Juniper/juniper-canopy" worktree remove <path>` alone, never through the
     procedure: its Step 3 fetches in canopy, and its Phase 7 ("always") pulls the canopy primary, the trio canopy's
     source (`:8051` runs from `juniper-canopy/src`), which is O13's to pull; a fetch or pull can also start
     `git gc --auto` while canopy's five reflog-only commits have no hold (O2) (round 7, Lane 16P-R7B).""",
    ),
    # Lane 16P-R7B MINOR 4: the legs' guard files under the experiment root.
    (
        H_1025,
        """     reaper's pid-file protection no longer covers them. Before item 35 uses them, or before stopping them, write
     each listener's pid back to `/tmp/juniper-e2e/canopy-<port>.pid`: take it from `ss -ltnpH 'sport = :<port>'`, and""",
        """     reaper's pid-file protection no longer covers them. Before item 35 uses them, or before stopping them, write
     each listener's pid to a guard file under the experiment root,
     `~/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.pid`: take it from `ss -ltnpH 'sport = :<port>'`, and""",
    ),
    (
        H_1025,
        """     `…control--pre-731-main--20261010-0600--4f69524b`). `/tmp` ages those files at 10 days too, so write them within
     ten days of their use. Once item 35's drives on a leg are done, stop it with
     `CANOPY_VERIFY_RUN_DIR=/tmp/juniper-e2e bash util/ad-hoc/2026-09-04_canopy_verify_instance.bash down <port>`,
     which kills by that pid, never by port, and check `ss -ltnH` (rounds 4 and 5, Lanes 16P-R4B, 16P-R5A and
     16P-R5B).""",
        """     `…control--pre-731-main--20261010-0600--4f69524b`). A file there never ages and every reaper run reads it; one
     under `/tmp/juniper-e2e` ages out, is read only by a run whose run directory resolves there, and is deleted by the
     trio's own `down` (`util/isolated_stack.bash:608`). Once item 35's drives on a leg are done, stop it with
     `CANOPY_VERIFY_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10 bash util/ad-hoc/2026-09-04_canopy_verify_instance.bash down <port>`,
     which kills by that pid, never by port, and check `ss -ltnH` (rounds 4 to 7, Lanes 16P-R4B, 16P-R5A, 16P-R5B and
     16P-R7B).""",
    ),
    # Lane 16P-R7A NIT 4: the lines are dated.
    (
        H_1025,
        """(today's `:380`, `:412`, `:522`) when it launched the trio""",
        """(`:380`, `:412`, `:522` at `f694a450`) when it launched the trio""",
    ),
    # Both lanes' MAJOR 1, Lane 16P-R7A MINOR 1 (one end condition), Lane 16P-R7B MINORs 1 and 2, Lane 16P-R7A NITs 2, 3.
    (
        H_1025,
        """   - **Nothing may reap while the trio or a leg is up.** The four legs are reapable on the same terms: each runs
     `JuniperCanopy1`'s python (the launcher's `:113`), which the filter matches, under `systemd --user` with no pid
     file. Until the owner rules on the trio (O13) and the legs are stopped, run the reaper only with `--dry-run`, and
     run nothing that reaps: the service-smoke skill's teardown (`.claude/skills/service-smoke/SKILL.md:155-158`) and
     `util/ad-hoc/2026-08-10_ea_finish_cells.bash:52` both do. A restored pid file does not end this: `/tmp` ages it
     again after ten days, and the reaper reads `${JUNIPER_E2E_RUN_DIR:-${TMPDIR:-/tmp}/juniper-e2e}` (`:89`), so a
     run with `TMPDIR` set elsewhere never sees it (rounds 5 and 6, Lanes 16P-R5B, 16P-R6A and 16P-R6B).
   - **The trio's data service has aged out too.** It runs from `/tmp/juniper-e2e/.venv-data`
     (`util/isolated_stack.bash:116`, `:361-380`). On 2026-10-26 that venv held no file and `logs/juniper-data.log` was
     gone, the state the stack's own comment (`:355-360`) records for 2026-09-22. A dependency it has not yet imported
     cannot load, and the stack's next `up` on its default run directory deletes the venv (`:361-363`). The
     service-mode legs `:8052` and `:8053` read it (the demo legs `:8058` and `:8059` read `:9`): treat a data error on
     either as possibly this (round 6, Lane 16P-R6B).""",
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
     to 7, Lanes 16P-R5B, 16P-R6A, 16P-R6B, 16P-R7A and 16P-R7B).
   - **The trio's data service has aged out too.** It runs from `/tmp/juniper-e2e/.venv-data`
     (`util/isolated_stack.bash:116`, `:361-380`), which on 2026-10-26 held no file, its `bin/` gone with the rest,
     and `logs/juniper-data.log` was gone; the stack's comment (`:355-360`) records an earlier venv emptied the same
     way on 2026-09-22. So a third-party module the service has not yet imported cannot load, nor can anything that
     re-runs its interpreter; by the stack's editable install (`:86`, `:368`), a `juniper_data` module would load from
     the juniper-data checkout as it is now. The stack's next `up` on its default run directory deletes the venv
     (`:361-363`). Only the service-mode legs `:8052` and `:8053` read it (the demo legs `:8058` and `:8059` read
     `:9`): item 35 says what a drive does about it (rounds 6 and 7, Lanes 16P-R6B and 16P-R7B).""",
    ),
    # Item 35. Lane 16P-R7B MINOR 2: the check before a drive that needs juniper-data.
    (
        H_1025,
        """     pre-#731 tree, every leg on dash 4.x: any tree before canopy#760 has a floor that admits dash 3.x, which is inert
     (F-CANOPY-069).""",
        """     pre-#731 tree, every leg on dash 4.x: any tree before canopy#760 has a floor that admits dash 3.x, which is inert
     (F-CANOPY-069). The service-mode legs `:8052` and `:8053` read the trio's data service, whose venv has aged out
     (item 29): fix before each run whether the drive needs juniper-data, and if it does, check that a dataset request
     answers, or point the leg at a data service of its own (round 7, Lane 16P-R7B).""",
    ),
    # Lane 16P-R7B NIT 2: the parent's row is in its Dispositioned / closed items table.
    (
        H_1025,
        """    block's triage comment, a row of its cleanup table, and in § Context A6 seven provenance rows, an amended one, a""",
        """    block's triage comment, the f054 row of its Dispositioned / closed items table, and in § Context A6 seven
    provenance rows, an amended one, a""",
    ),
    # Lane 16P-R7B MINOR 5: the gate helpers land with this file's PR.
    (
        H_1025,
        """    passes, and its rounds' archived probes.""",
        """    passes, its rounds' archived probes, and the orchestrator's four gate helpers
    (`2026-10-26_phase16_orchestrator_*.py`).""",
    ),
    # ==== The parent. Lane 16P-R7B NIT 4, in another form: the tag names the rows it verified.
    (
        H_PARENT,
        """[VERIFIED 2026-10-03: canopy refs and reflog files read directly;""",
        """[VERIFIED 2026-10-03, for the table's rows of that date: canopy refs and reflog files read directly;""",
    ),
    # Lane 16P-R7A MINOR 7 and Lane 16P-R7B NIT 5: #2263's commits hold neither freeze.
    (
        H_PARENT,
        """turing's `docs/canopy-e2e-phase12` (#2263's head, not the Linux host's branch of that name),""",
        """turing's local `docs/canopy-e2e-phase12` (named like #2263's head, whose commits hold neither freeze; not the Linux host's branch of that name),""",
    ),
    # Both lanes' MAJOR 1, Lane 16P-R7A MINOR 2, Lane 16P-R7B MINORs 1 and 2: O13.
    (
        H_PARENT,
        """removing: its pid files are gone, so its cascor is reapable, like the four 2026-10-10 legs, and its data service's venv holds no file,
so a dependency it has not yet imported cannot load. A restored file ages out again unless that directory is excluded from aging (an
`x /tmp/juniper-e2e` line in `/etc/tmpfiles.d/`) or the trio is restarted outside `/tmp`, and it protects only a reaper run whose run
directory resolves to `/tmp/juniper-e2e` (`util/reap_pytest_orphans.bash:89`). Until then run the reaper only with `--dry-run`, and
nothing that reaps (rounds 5 and 6 of Phase 16's review).""",
        """removing. Its pid files are gone, so its cascor is reapable, like the four 2026-10-10 legs. Its data service's venv holds no file, so a
third-party module the service has not yet imported cannot load, nor can anything that re-runs its interpreter; only restarting the data
service refills it. A guard pid file under the experiment root (`~/.local/state/juniper-experiments/<dir>/`,
`util/reap_pytest_orphans.bash:88`), as `util/soak_run_probe.py` writes for its probes, protects the cascor from every reaper run, never
ages, and needs no root and no restart. A file restored to `/tmp/juniper-e2e` protects only a run whose run directory resolves there
(`:89`), and ages out ten days after it was last read or written unless an `x /tmp/juniper-e2e` line in `/etc/tmpfiles.d/` excludes the
directory. A trio restarted outside `/tmp` is guarded only if its run directory is under the experiment root. Until the cascor and each
leg is stopped or so guarded, run the reaper only with `--dry-run`, and nothing that reaps; while the trio or a leg is up, run nothing
that kills by pattern (`util/kill_all_pythons.bash`, `util/juniper_worker_kill.bash`) (rounds 5 to 7 of Phase 16's review).""",
    ),
    # ==== h1021's RENUMBERED note. Lane 16P-R7B MINOR 3: turing's provenance ref holds Phase 15's freezes too.
    (
        H_1021,
        """> `git worktree remove` alone, and keep its branch, the only ref holding Phase 15's freezes (`6f933d07`, `f65541a5`,
> `71417d33`), which Phase 15's Consensus record cites;""",
        """> `git worktree remove` alone, and keep its branch, which, with turing's local `provenance/canopy-e2e-phase15-freezes`
> (added 2026-10-25, by turing's reply; the parent's § Context A6), holds Phase 15's freezes (`6f933d07`, `f65541a5`,
> `71417d33`), which Phase 15's Consensus record cites;""",
    ),
    # ==== The round handoffs' banners. Lane 16P-R7A MINOR 6.
    (
        H_R4,
        """line names this file. A later session ran Phase 16's rounds from round 4 on, from this file (Phase 16's Consensus""",
        """line names this file. A later session ran Phase 16's rounds 4 and 5 from this file, and rounds 6 and 7 ran from
> `HANDOFF_2026-10-25_canopy-phase16-round6-next.md` (Phase 16's Consensus""",
    ),
    (
        H_R6,
        """line names this file. A later session ran round 6 from this file on 2026-10-26 (Phase 16's Consensus record, in""",
        """line names this file. A later session ran rounds 6 and 7 from this file on 2026-10-26 (Phase 16's Consensus record, in""",
    ),
    # ==== The PR body draft. Both lanes' MAJOR 1: the rule's end.
    (
        PR_DRAFT,
        """Until the owner rules (O13) and the legs are stopped, nothing may reap; the reaper runs only with `--dry-run`.""",
        """Until the cascor and each leg is stopped or guarded by a pid file under the experiment root (the cascor's guard is the owner's, O13), the reaper runs only with `--dry-run`; nothing that kills by pattern runs while the trio or a leg is up.""",
    ),
    # Lane 16P-R7B NIT 2.
    (
        PR_DRAFT,
        """a row of its cleanup table,""",
        """the f054 row of its Dispositioned / closed items table,""",
    ),
    # Lane 16P-R7B MINOR 5: the gate helpers land too.
    (
        PR_DRAFT,
        """its round passes, and its rounds' archived probes.""",
        """its round passes, its rounds' archived probes, and the orchestrator's four gate helpers.""",
    ),
    # ==== The turing record. Lane 16P-R7A NIT 5 and Lane 16P-R7B NIT 6: the second message's two times.
    (
        TURING,
        """  one (received 2026-10-26T06:37:36Z), and the Linux host's answer to that (sent 2026-10-26T06:41:08Z).""",
        """  one (received 2026-10-26T06:37:36Z), and the Linux host's answer to that (sent 2026-10-26T06:41:08Z; its own
  opening gives "~06:55Z", the time the round-6 handoff repeats).""",
    ),
    # ==== The port README. Lane 16P-R7A MINOR 5: the turing record's row.
    (
        PORT_README,
        """| `census_totals_rerun.jsonl` |""",
        """| `turing_messages_2026-10-25.md` | The 2026-10-25 freeze-check exchange with turing's Phase 17 session, verbatim with its timestamps: the Linux host's message and turing's reply (round 6 of Phase 16's review). | copied from the Linux-host session transcript `537acbf9-3e35-4f0c-987e-c0012459ad15` |
| `census_totals_rerun.jsonl` |""",
    ),
    # ==== The archive record: round 7's run.
    (
        ARCHIVE_RUNS,
        """- **Markers:** no probe holds a whole `detect-private-key` marker.""",
        """- **Markers:** no probe holds a whole `detect-private-key` marker.

## Round 7 (archived 2026-10-26)

- **Lanes:** `a` = Lane 16P-R7A, `b` = Lane 16P-R7B.
- **Blob listings:** round 6's, and juniper-ml `9c285e55`.
- **Excludes:**
  - lane `a`: `replay/*`, `before/*`, `after/*`, `ext/*`, `frozen_probes/*`, `rebuild_prefix/*`, `triage/*`,
    `pass_r6.py`;
  - lane `b`: `out/*`, `mdlint/*`, `gl/*`.
- **Printed:** `TOTAL archive=20 left-out-copies=0 excluded=256 refused=0`, of 276 files, as its dry run had.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 256 excluded, 254 are
  copies the listings recognise, and 2 are lane `a`'s reconstructions (`rebuild_prefix/`) of round 6's two
  fixer-edited probes as they were before the fixer.
- **Fixed:** 9 predicted alerts in 6 files (8 `open()`, 1 import, 0 rename).
- **Markers:** no probe holds a whole `detect-private-key` marker; `2026-10-26_phase16_r7_a_p08_markers.py` builds each
  from parts.""",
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
