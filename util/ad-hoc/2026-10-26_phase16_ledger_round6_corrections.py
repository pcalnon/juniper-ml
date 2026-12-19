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
"""Round 6's corrections to the canopy E2E ledger's Phase 16 (the port), replayable from the frozen commit ``78e5fd8f``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it (round 6's
reports: ``reports/e2e-canopy-2026-09-02/consensus/2026-10-26_validator_reports_phase16_port_round6.md``). Every
figure, quote and source line was re-derived by the orchestrator before use: the reaper's candidate filter, protection
keys, run-directory default (``:89``) and orphan test applied read-only to the seven listeners (booleans only), with
``systemd --user`` resolved as the reaper resolves it; ``/tmp``'s tmpfiles line (``q /tmp 1777 root root 10d``); the
service-smoke skill's teardown and ``util/ad-hoc/2026-08-10_ea_finish_cells.bash:52``; ``util/isolated_stack.bash``'s
run directory, venv rebuild and launch lines; what ``/tmp/juniper-e2e/.venv-data`` and its logs still hold; each leg's
data URL and demo flag (those two variables alone); the launcher's ``:30-36``, ``:78`` and ``:113``; the f035
worktree and its branch; the five canopy commits' full ids; the two rebases' reflog dates; the reachability tool's
33-entry list; canopy ``main``; round 4's docstring and Supersedes substitution; round 5's report archive's
finding-by-finding list; the parent's sixteen hunks since ``f694a450``; and turing's 2026-10-25 reply, read from the
Linux-host session transcript that received it.

Not part of this pass: turing's freeze-check exchange, archived verbatim as
``reports/e2e-canopy-2026-09-02/phase16-port/turing_messages_2026-10-25.md`` (new); round 6's 25 archived probes, two
of them edited by the CodeQL fixer, its report archive and briefs; and the round-6 handoff,
``prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-round6-next.md`` (a file ``78e5fd8f``
does not hold), with its SUPERSEDED banner. Run from the juniper-ml worktree root on a tree whose files equal
``78e5fd8f``'s:

    python3 util/ad-hoc/2026-10-26_phase16_ledger_round6_corrections.py [--check]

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

SUBS = [
    # ==== Consensus record, round 4's. Lane 16P-R6A NIT 1: the reflog entries, and the two rebases' dates.
    (
        LEDGER,
        """      branches were rebased onto `main`, and git's default 30-day expiry would have reached them from 2026-11-03 (the
      last on 2026-11-07); two local refs, `provenance/canopy-e2e-phase10-freezes` and
      `provenance/canopy-e2e-phase11-freezes`, hold them since 2026-10-25.""",
        """      branches were rebased onto `main`, and git's default 30-day expiry would have dropped their reflog entries from
      2026-11-03, the last reaching them (the two rebases') on 2026-11-04 and 2026-11-07 (round 6); two local refs,
      `provenance/canopy-e2e-phase10-freezes` and `provenance/canopy-e2e-phase11-freezes`, hold them since
      2026-10-25.""",
    ),
    # Lane 16P-R6A MINOR 3 and Lane 16P-R6B MINOR 1: the Supersedes edit is inside round 4's pass, and its docstring
    # names the banner.
    (
        LEDGER,
        """    - outside the pass, which its docstring does not list (round 5, Lanes 16P-R5A and 16P-R5B): the round-4 handoff,
      `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`, lands in the tree with a SUPERSEDED banner, and the new
      handoff's Supersedes line names it; the round-4 briefs and Phase 16's PR body draft land too. The pass's comment
      on the Supersedes substitution names round 3's handoff, not a lane.""",
        """    - the new handoff's Supersedes line, which now names the round-4 handoff; the pass's comment on that substitution
      names round 3's handoff, not a lane (round 5, Lanes 16P-R5A and 16P-R5B);
    - outside the pass: the round-4 handoff, `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`, new to the tree, with
      the SUPERSEDED banner the pass's docstring names; and, unlisted there, the round-4 briefs and Phase 16's PR body
      draft (round 5, Lanes 16P-R5A and 16P-R5B; corrected in round 6, Lanes 16P-R6A and 16P-R6B).""",
    ),
    # ==== Consensus record, round 5's. Lane 16P-R6A MINOR 6: the lane's own list has four.
    (
        LEDGER,
        """    MAJORs, three MINORs and nine NITs. Every round-4 finding was taken, three of them in another form or in part.""",
        """    MAJORs, three MINORs and nine NITs. Every round-4 finding was taken, four of them in another form or in part
    (the lane's summary says three; round 6, Lane 16P-R6A).""",
    ),
    # Lane 16P-R6B NIT 3: the acknowledgement's evidence.
    (
        LEDGER,
        """      landing's stop if Phase 17 lands first (Lane 16P-R5B's MAJOR 3). turing's session had acknowledged item 9's and
      A2's changes on 2026-10-25, by its reply, which the Linux host cannot verify;""",
        """      landing's stop if Phase 17 lands first (Lane 16P-R5B's MAJOR 3). turing's session acknowledged item 9's and
      A2's changes in a reply received 2026-10-25T22:11Z, archived in round 6 as
      `reports/e2e-canopy-2026-09-02/phase16-port/turing_messages_2026-10-25.md`; what turing's own tree holds cannot
      be verified from the Linux host;""",
    ),
    # Lane 16P-R6B NIT 2 (a reason) and MINOR 4, Lane 16P-R6A MINOR 7 (two partial takes).
    (
        LEDGER,
        """    - Lane 16P-R5B's NIT 9: the comma inside the fixer's header list.""",
        """    - Lane 16P-R5B's NIT 9: the comma inside the fixer's header list, which people read and no tool parses; changing
      it now would give the archived probes' headers two forms (reason added in round 6).
    - Lane 16P-R5B's MAJOR 2's interim holds in canopy: no canopy write is made without the owner's yes, so they wait
      on O2 (recorded in round 6, which gives the five commits' full ids in the `gc` note). Its NIT 2 was taken for
      the last date only (round 6 gives the rest).""",
    ),
    # Round 6's record.
    (
        LEDGER,
        """  - **Round 5 changed owed actions** (O13's trio pid files, the refs O2 decides, the messages to turing and the
    landing's steps), so §4 of the consensus procedure requires round 6.""",
        """  - **Round 5 changed owed actions** (O13's trio pid files, the refs O2 decides, the messages to turing and the
    landing's steps), so §4 of the consensus procedure requires round 6.
- **Round 6** (2026-10-26): two lanes on the frozen local commit `78e5fd8f`, briefed on round 5's pass and what came
  with it only (`reports/e2e-canopy-2026-09-02/drafts/lane16PR6_common_brief.md` and
  `lane16PR6{A,B}_phase16_port_brief.md`). The reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-26_validator_reports_phase16_port_round6.md`.
  - **Lane 16P-R6A** (replay and re-derivation of round 5's pass, records and probes): SOUND-WITH-FIXES, one MAJOR,
    seven MINORs and seven NITs. The pass replays byte for byte, its figures re-derive, and round 5's 21 probes
    rebuild from their sources.
  - **Lane 16P-R6B** (adversarial on round 5's changes, the provenance refs, the trio and the landing):
    SOUND-WITH-FIXES, two MAJORs, seven MINORs and nine NITs. Round 5's findings were answered, and A6 is complete on
    the Linux host's evidence.
  - Their own probes are archived as `util/ad-hoc/2026-10-26_phase16_r6_{a,b}_*.py` (25 files: 17 and 8); the 2
    CodeQL alerts the prescreen predicted on them are fixed (1 import, 1 rename).
  - **What round 6 changed** (`util/ad-hoc/2026-10-26_phase16_ledger_round6_corrections.py`, with turing's
    freeze-check exchange archived outside it; each re-derived by the orchestrator before it was applied):
    - the reaper rule (both lanes' MAJOR 1): the four legs are reapable on the trio cascor's terms; a restored pid
      file ages out again, and protects only a reaper run whose run directory is `/tmp/juniper-e2e` (the reaper's
      `:89`); and the service-smoke skill's teardown and `util/ad-hoc/2026-08-10_ea_finish_cells.bash` both reap.
      Nothing may reap until the owner rules on the trio and the legs are stopped;
    - O13 (Lane 16P-R6B's MAJOR 2): the trio's data service runs from a venv under `/tmp/juniper-e2e` that now holds
      no file. Of the legs, only the service-mode `:8052` and `:8053` read it; the demo legs `:8058` and `:8059` read
      `:9`, so the lane's "the 2026-10-10 legs read `:8101`" holds for two of the four;
    - A9's hold on the f035 worktree, `eab7cf43`'s other holder (both lanes); and turing's report of the branches and
      refs holding Phases 12 to 15's freezes, with Phase 14's worktree, which the round-5 session had told turing it
      would add to A6. A6 now records them, and the message at the PR's opening asks turing to keep them (Lane
      16P-R6B's MINOR 3, in another form);
    - the `gc` note: the five canopy commits' full ids, the reachability tool's fixed list, the two rebases' dates and
      wording (Lane 16P-R6B's MINOR 4 and NITs 4 and 7; Lane 16P-R6A's NITs 1 and 2);
    - round 4's and 5's records: the misfiled bullet, "four" taken in another form or in part, turing's
      acknowledgement, now archived with the message it answers
      (`reports/e2e-canopy-2026-09-02/phase16-port/turing_messages_2026-10-25.md`), and the Not taken list's missing
      reason and two partial takes (both lanes);
    - the new handoff: its goal statement's stop condition, the next round's recipe, the compare API's 300-file cap,
      O2's range, the trio's pid-file lines dated, canopy `main`'s move to `da08414f`, its Changed list and the PR
      body draft's Files list, and the round-6 handoff in its Supersedes line (both lanes); and wording.
  - **Not taken:**
    - Lane 16P-R6A's NIT 6: a line over 512 characters in the PR body draft, which no gate reads; a PR body has no
      line limit.
    - Lane 16P-R6B's NIT 9: A6 cites the ledger's lines for the same commits the matrix's rows cite.
    - Lane 16P-R6B's MINOR 3's edit to h1021: turing reports holding those freezes with its own refs, which A6 now
      records.
    - Lane 16P-R6B's NIT 1 in `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`, which is superseded; the ledger's
      two are fixed.
    - Lane 16P-R6A's NITs 3 and 4 as edits, since round 5's pass is a record: its substitution for the cleanup row
      (Lane 16P-R5B's MAJOR 2) sits under the comment of the one before it, and its docstring's "the empty run
      directory" means empty of pid files.
  - **Unresolved dissent.** Unchanged: F-CANOPY-067's (Phase 13, Lane 13-B), as round 2's record states it.
  - **Round 6 changed owed actions** (the reaper rule, O13 and A9's holds), so §4 of the consensus procedure requires
    round 7.""",
    ),
    # ==== Still owed: item 29. Both lanes' MAJOR 1 (the legs, TMPDIR, the tooling) and Lane 16P-R6B MAJOR 2 (the venv).
    (
        LEDGER,
        """    ages it too; stop a leg only by that pid (rounds 4 and 5, Lanes 16P-R4B, 16P-R5A and 16P-R5B). The trio's pid
    files aged out with them, and its cascor (`:8202`) now matches the reaper's candidate filter with neither
    protection key: run the reaper only with `--dry-run` until the owner rules (O13; round 5, Lane 16P-R5B);""",
        """    ages it too; stop a leg only by that pid (rounds 4 and 5, Lanes 16P-R4B, 16P-R5A and 16P-R5B). The trio's pid
    files aged out with them, so its cascor (`:8202`), like the four legs, matches the reaper's candidate filter with
    neither protection key, and its data service's venv under `/tmp/juniper-e2e` holds no file. Until the owner rules
    on the trio (O13) and the legs are stopped, run the reaper only with `--dry-run` and run nothing that reaps (the
    service-smoke skill's teardown does). A restored pid file protects only a reaper run whose run directory is
    `/tmp/juniper-e2e` (the reaper's `:89`), and only for ten days (rounds 5 and 6, Lanes 16P-R5B, 16P-R6A and
    16P-R6B);""",
    ),
    # Lane 16P-R6A NIT 5 and Lane 16P-R6B NIT 1: three provenance refs now exist.
    (
        LEDGER,
        """  - the local branch `docs/canopy-e2e-phase12`, at `1c38266a` like the provenance branch, and named like
    juniper-ml#2263's head: delete it with `git branch -D` once it is checked equal to the provenance branch, never
    through the procedure, whose Step 2 would push it.""",
        """  - the local branch `docs/canopy-e2e-phase12`, at `1c38266a` like `provenance/canopy-e2e-phase12-local-2026-10-10`,
    and named like juniper-ml#2263's head: delete it with `git branch -D` once it is checked equal to that ref, never
    through the procedure, whose Step 2 would push it.""",
    ),
    # ==== The new handoff. The round-6 handoff joins the Supersedes line (that handoff's step 3).
    (
        H_1025,
        """which both now carry a PORTED banner, and `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`, the round-4 handoff
this file's session wrote, which carries a SUPERSEDED banner.""",
        """which both now carry a PORTED banner, and the two round handoffs, `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`
and `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`, which each carry a SUPERSEDED banner.""",
    ),
    # Lane 16P-R6A MINOR 2 and Lane 16P-R6B NIT 8: the goal statement's stop condition.
    (
        H_1025,
        """1. If this session's Phase 16 PR has not merged, land it.""",
        """1. If this session's Phase 16 PR has not merged, finish Phase 16's consensus rounds, then land it (Remaining,
   step 1).""",
    ),
    # Lane 16P-R6B MINOR 7: the next round's recipe.
    (
        H_1025,
        """   disposition or owed action (§4 of the consensus procedure); until then run the next round as
   `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`'s items 1 to 3 describe.""",
        """   disposition or owed action (§4 of the consensus procedure); until then run each next round as
   `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`'s steps 1 to 3 describe, with that round's number, the latest
   freeze and new `lane16PR<N>*` briefs written from the previous round's, leaving out its one-time banner and
   Supersedes edits (round 4 ran from `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`).""",
    ),
    # Lane 16P-R6B NIT 5: the compare API's cap.
    (
        H_1025,
        """     `git diff --name-only f694a450 HEAD`; at 21:18Z on 2026-10-25, `main` at `f823b0b7`, 11 commits and 67 paths,""",
        """     `git diff --name-only f694a450 HEAD`; the compare API lists at most 300 files, so past that fetch and compare
     `git diff --name-only f694a450 origin/main`; at 21:18Z on 2026-10-25, `main` at `f823b0b7`, 11 commits and 67 paths,""",
    ),
    # Lane 16P-R6B MINOR 3, in another form: A6 records turing's holders; the message asks turing to keep them.
    (
        H_1025,
        """       `sequential-coalescing-boot` with `git worktree remove` alone and keeps its branch until O2; and the parent's
       A2 now forbids rebasing a branch whose freezes the ledger cites. Ask for an acknowledgement: an unanswered
       send is not agreement;""",
        """       `sequential-coalescing-boot` with `git worktree remove` alone and keeps its branch until O2; the parent's
       A2 now forbids rebasing a branch whose freezes the ledger cites; and A6 now records the branches and the four
       turing-side refs, `provenance/canopy-e2e-phase12-freezes` to `-phase15-freezes`, that turing reported holding
       Phases 12 to 15's freezes: ask it to keep them until O2. Ask for an acknowledgement: an unanswered send is not
       agreement;""",
    ),
    # Lane 16P-R6A MINOR 5 and Lane 16P-R6B MINOR 5: O2's range, as round 5 corrected the ledger's twin.
    (
        H_1025,
        """     parent's § Context A6 lists it beside the freezes of Phases 9 to 15.""",
        """     parent's § Context A6 lists it beside the local-only commits of Phases 6 to 15.""",
    ),
    # Both lanes' MAJOR 1 (the legs, TMPDIR, the tooling), Lane 16P-R6B MAJOR 2 (the venv), Lane 16P-R6A NIT 7 (lines).
    (
        H_1025,
        """   - **The trio's pid files are gone too.** `util/isolated_stack.bash` wrote
     `/tmp/juniper-e2e/juniper-{data,cascor,canopy}.pid` (`:380`, `:412`, `:522`) when it launched the trio on
     2026-09-22, and `/tmp`'s age removed them with the legs'. Its cascor (`:8202`), started as `uvicorn` in
     `JuniperCascor1` and reparented to `systemd --user`, matches `util/reap_pytest_orphans.bash`'s candidate filter
     (`:161`) and holds neither protection key, so a run of the reaper would kill it. Run the reaper only with
     `--dry-run` until the owner (O13) has those pid files restored or rules on the trio (round 5, Lane 16P-R5B).""",
        """   - **The trio's pid files are gone too.** `util/isolated_stack.bash` wrote
     `/tmp/juniper-e2e/juniper-{data,cascor,canopy}.pid` (today's `:380`, `:412`, `:522`) when it launched the trio
     on 2026-09-22, and `/tmp`'s age removed them with the legs'. Its cascor (`:8202`), started as `uvicorn` in
     `JuniperCascor1` and reparented to `systemd --user`, matches `util/reap_pytest_orphans.bash`'s candidate filter
     (`:161`) and holds neither protection key, so a run of the reaper would kill it (round 5, Lane 16P-R5B).
   - **Nothing may reap while the trio or a leg is up.** The four legs are reapable on the same terms: each runs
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
    ),
    # Lane 16P-R6B NIT 6: canopy main has moved.
    (
        H_1025,
        """- **juniper-canopy.** `main` is `afed03f0`. The two 2026-10-10 verify worktrees remain.""",
        """- **juniper-canopy.** `main` was `afed03f0` at the port, and is `da08414f` (canopy#764, gitleaks only) since
  2026-10-25 22:35Z. The two 2026-10-10 verify worktrees remain.""",
    ),
    # Lane 16P-R6A MINOR 4 and Lane 16P-R6B MINOR 6: the Changed list, with round 5's and round 6's parent changes.
    (
        H_1025,
        """  - this file (new), and `HANDOFF_2026-10-25_canopy-phase16-round4-next.md` (new; SUPERSEDED by this file);""",
        """  - this file (new), and the round handoffs `HANDOFF_2026-10-25_canopy-phase16-round4-next.md` and
    `HANDOFF_2026-10-25_canopy-phase16-round6-next.md` (new; each SUPERSEDED by this file);""",
    ),
    (
        H_1025,
        """  - in `HANDOFF_2026-10-03_canopy-consolidated.md`: the Lane A pointer, O18, O2, the owner batch's header, the goal
    statement's O1–O18 and Lane A queue, the Documents of record, A2's landing line, and in § Context A6 six
    provenance rows and its `gc` note;""",
        """  - in `HANDOFF_2026-10-03_canopy-consolidated.md`: the Lane A pointer, O18, O2, O13, the owner batch's header, the
    goal statement's O1–O18 and Lane A queue, the Documents of record, A2's landing line, A9's holds, the verification
    block's triage comment, a row of its cleanup table, and in § Context A6 seven provenance rows, an amended one, a
    note of turing's holders and its `gc` note;""",
    ),
    # ==== The parent. Lane 16P-R6B MINOR 3, in another form: turing's reply names its holders and refs.
    (
        H_PARENT,
        """

[VERIFIED 2026-10-03: canopy refs and reflog files read directly;""",
        """

**turing's holders** (its reply of 2026-10-25, `reports/e2e-canopy-2026-09-02/phase16-port/turing_messages_2026-10-25.md`;
added in round 6 of Phase 16's review, not verified from the Linux host): branches hold all twelve of Phases 12 to 15's
freezes above — turing's `docs/canopy-e2e-phase12` (#2263's head, not the Linux host's branch of that name), `docs/canopy-e2e-phase13`,
`worktree-serialized-noodling-cray` (Phase 14's worktree is `serialized-noodling-cray`) and `worktree-sequential-coalescing-boot` — and
so do turing's local refs `provenance/canopy-e2e-phase12-freezes` to `provenance/canopy-e2e-phase15-freezes`, each at its branch's tip.

[VERIFIED 2026-10-03: canopy refs and reflog files read directly;""",
    ),
    # Lane 16P-R6B NIT 4: wording.
    (
        H_PARENT,
        """including one `--auto` starts once""",
        """including one that `git gc --auto` starts once""",
    ),
    # Lane 16P-R6B MINOR 4 (full ids) and Lane 16P-R6A NIT 1 (the rebases' dates).
    (
        H_PARENT,
        """and have no hold; a hold is a local
branch at each commit. Phases 10 and 11's, which it would have reached from 2026-11-03 to 2026-11-07, are held by the two
`provenance/` refs above.""",
        """and have no hold; a hold is a local
branch at each commit (in juniper-canopy, `git branch provenance/canopy-e2e-<sha8> <sha>` for
`eab7cf43c7e1b1ce85d48e55ac77e2c4b5118b18`, `78c057e23b09149add0b23ebfc4c0f852fe8f602`, `26bf27b3c0e191d43002f2efaf332fa5d1a72b8e`,
`96e7b1050cfb2b21e4724cc96fc4a54383ece6ea` and `b07943d63bef8d9cb68a9e714e11efcc4dacb130`; round 6). Phases 10 and 11's, whose reflog
entries it would have dropped from 2026-11-03, the last reaching them (the two rebases') on 2026-11-04 and 2026-11-07, are held by the two
`provenance/` refs above.""",
    ),
    # Lane 16P-R6A NIT 2 and Lane 16P-R6B NIT 7: the tool's count is for a fixed list.
    (
        H_PARENT,
        """BRANCH 29 / REFLOG-ONLY 4; its reflog upgrade is unvalidated.""",
        """BRANCH 29 / REFLOG-ONLY 4 for its fixed list of 33 commits, which holds none of `eab7cf43`, `85415f3c` and `a967a5bd`
(round 6); its reflog upgrade is unvalidated.""",
    ),
    # Lane 16P-R6A MINOR 1 and Lane 16P-R6B MINOR 2: A9 holds the f035 worktree.
    (
        H_PARENT,
        """Hold until A6 is answered: `…fix--idle-cuts-round3-wording--20260923-2238--e9053227`,""",
        """Hold until A6 is answered: `…fix--f035-metrics-store-running-guard--20260910-0459--8cfb29ac` (its HEAD reflog and its branch's
hold `eab7cf43`; round 6 of Phase 16's review), `…fix--idle-cuts-round3-wording--20260923-2238--e9053227`,""",
    ),
    # Both lanes' MAJOR 1 and Lane 16P-R6B MAJOR 2: O13.
    (
        H_PARENT,
        """and whether to restore the trio's pid files, which `/tmp` aged out (its cascor is
reapable until then; round 5 of Phase 16's review).""",
        """and what to do about its files under `/tmp/juniper-e2e`, which `/tmp`'s 10-day age keeps
removing: its pid files are gone, so its cascor is reapable, like the four 2026-10-10 legs, and its data service's venv holds no file,
so a dependency it has not yet imported cannot load. A restored file ages out again unless that directory is excluded from aging (an
`x /tmp/juniper-e2e` line in `/etc/tmpfiles.d/`) or the trio is restarted outside `/tmp`, and it protects only a reaper run whose run
directory resolves to `/tmp/juniper-e2e` (`util/reap_pytest_orphans.bash:89`). Until then run the reaper only with `--dry-run`, and
nothing that reaps (rounds 5 and 6 of Phase 16's review).""",
    ),
    # ==== The PR body draft. Lane 16P-R6B MAJOR 1's text for the trio bullet.
    (
        PR_DRAFT,
        """- **The trio's pid files** aged out of `/tmp` with the verify legs', so the trio's cascor is reapable until the owner rules (O13).""",
        """- **The trio's files under `/tmp`** aged out with the verify legs': its pid files, so its cascor is reapable like the four legs, and its data service's venv. Until the owner rules (O13) and the legs are stopped, nothing may reap; the reaper runs only with `--dry-run`.""",
    ),
    # Lane 16P-R6A MINOR 4 and Lane 16P-R6B MINOR 6: the Files list.
    (
        PR_DRAFT,
        """  - `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md` (new), and the round-4 handoff `HANDOFF_2026-10-25_canopy-phase16-round4-next.md` (new; SUPERSEDED by it);""",
        """  - `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md` (new), and the round handoffs `HANDOFF_2026-10-25_canopy-phase16-round4-next.md` and `HANDOFF_2026-10-25_canopy-phase16-round6-next.md` (new; each SUPERSEDED by it);""",
    ),
    (
        PR_DRAFT,
        """the Documents of record, A2's landing line, and in § Context A6 six provenance rows and its `gc` note;""",
        """the Documents of record, A2's landing line, A9's holds, the verification block's triage comment, a row of its cleanup table, and in § Context A6 seven provenance rows, an amended one, a note of turing's holders and its `gc` note;""",
    ),
    (
        PR_DRAFT,
        """the Lane A pointer, O18, O2, the owner batch's header,""",
        """the Lane A pointer, O18, O2, O13, the owner batch's header,""",
    ),
    (
        PR_DRAFT,
        """  - `phase16-port/`: the re-derivation records, among them each round's probe-archive run;""",
        """  - `phase16-port/`: the re-derivation records, among them each round's probe-archive run, and turing's 2026-10-25 freeze-check exchange;""",
    ),
    # ==== The archive record: round 6's run.
    (
        ARCHIVE_RUNS,
        """- **Fixed:** none; the prescreen predicted no alert.""",
        """- **Fixed:** none; the prescreen predicted no alert.

## Round 6 (archived 2026-10-26)

- **Lanes:** `a` = Lane 16P-R6A, `b` = Lane 16P-R6B.
- **Blob listings:** round 5's, and juniper-ml `78e5fd8f`, regenerated in the round-6 session's scratchpad; the
  sixteen round 5 also used are byte-identical to its copies.
- **Excludes:**
  - lane `a`: `replay/*`, `after/*`, `before/*`, `ext/*`, `mylistings/*`, `triage/*`, `pass_r5.py`, `archiver.py`,
    `fixer_78e5fd8f.py`, `reachability_tool.py`;
  - lane `b`: `ext/*`, `out/*`, `sim/*`, `r5probes/*`.
- **Printed:** `TOTAL archive=25 left-out-copies=0 excluded=2235 refused=0`, of 2,260 files, as its dry run had.
- **By content:** all 2,235 excluded are copies the listings recognise.
- **Fixed:** 2 predicted alerts in 2 files (0 `open()`, 1 import, 1 rename).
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
