#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-25
# Status      : ad-hoc — one review round's correction pass; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Round 5's corrections to the canopy E2E ledger's Phase 16 (the port), replayable from the frozen commit ``11966d19``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it (round 5's
reports: ``reports/e2e-canopy-2026-09-02/consensus/2026-10-25_validator_reports_phase16_port_round5.md``). Every
figure, quote and source line was re-derived by the orchestrator before use: ``util/isolated_stack.bash``'s run
directory and pid-file writes, the empty run directory and the trio's live logs, the trio cascor's start, parent and
match against ``util/reap_pytest_orphans.bash``'s candidate filter and protection keys (booleans only), that nothing
schedules the reaper on this host, canopy's ``eab7cf43``, ``85415f3c`` and ``a967a5bd`` (their citations, phases,
holders, reflog entries and GitHub's answer), ``ada8e50c``'s only holder, ``main``'s copy of the 2026-10-21 handoff,
the push tool's rebase hint, the fixer's staging directory, the parent's O13, A9 and verification block, and the
current ``MEMORY.md`` line.

Not part of this pass: the CodeQL fixer's docstring (Lane 16P-R5A's NIT 4), round 5's archived probes, report archive
and briefs. Run from the juniper-ml worktree root on a tree whose files equal ``11966d19``'s:

    python3 util/ad-hoc/2026-10-25_phase16_ledger_round5_corrections.py [--check]

``--check`` reports whether every substitution matches once, in order, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
H_1025 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"
H_R4 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-round4-next.md"
H_PARENT = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md"
PR_DRAFT = "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md"
ARCHIVE_RUNS = "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md"

SUBS = [
    # ==== Consensus record: round 4's. Lanes 16P-R5A NIT 2 and 16P-R5B NIT 2 (tense, last date); Lane 16P-R5B MAJOR 2
    # (A6 missed one reflog-only canopy commit).
    (
        LEDGER,
        """      branches were rebased onto `main`, and git's default 30-day expiry reached them from 2026-11-03; two local
      refs, `provenance/canopy-e2e-phase10-freezes` and `provenance/canopy-e2e-phase11-freezes`, hold them since
      2026-10-25. canopy's four reflog-only commits are past that expiry and have no hold. O2 names Phases 9 to 16,""",
        """      branches were rebased onto `main`, and git's default 30-day expiry would have reached them from 2026-11-03 (the
      last on 2026-11-07); two local refs, `provenance/canopy-e2e-phase10-freezes` and
      `provenance/canopy-e2e-phase11-freezes`, hold them since 2026-10-25. The four reflog-only canopy commits A6 then
      listed are past that expiry and have no hold (five, with one A6 missed: round 5). O2 names Phases 9 to 16,""",
    ),
    # Lane 16P-R5B NIT 6 and Lane 16P-R5A MINOR 3: what round 4 changed outside its pass; then round 5's record.
    (
        LEDGER,
        """    - round 3's record, its Not taken line and a credit (Lane 16P-R4A), and wording (both lanes).
  - **Not taken:** Lane 16P-R4A's NIT 5 in its proposed form, a line number in the fixer's header. The fixer's
    docstring now states what the header records instead, and round 4's one deleted import line was its import
    block's first.
  - **Unresolved dissent.** Unchanged: F-CANOPY-067's (Phase 13, Lane 13-B), as round 2's record states it.
  - **Round 4 changed owed actions** (the refs O2 decides and their holders, item 29's legs and order, and A2's
    landing rule), so §4 of the consensus procedure requires round 5.""",
        """    - round 3's record, its Not taken line and a credit (Lane 16P-R4A), and wording (both lanes);
    - outside the pass, which its docstring does not list (round 5, Lanes 16P-R5A and 16P-R5B): the round-4 handoff,
      `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`, lands in the tree with a SUPERSEDED banner, and the new
      handoff's Supersedes line names it; the round-4 briefs and Phase 16's PR body draft land too. The pass's comment
      on the Supersedes substitution names round 3's handoff, not a lane.
  - **Not taken:** Lane 16P-R4A's NIT 5 in its proposed form, a line number in the fixer's header. The fixer's
    docstring now states what the header records instead, and round 4's one deleted import line was its import
    block's first.
  - **Unresolved dissent.** Unchanged: F-CANOPY-067's (Phase 13, Lane 13-B), as round 2's record states it.
  - **Round 4 changed owed actions** (the refs O2 decides and their holders, item 29's legs and order, and A2's
    landing rule), so §4 of the consensus procedure requires round 5.
- **Round 5** (2026-10-25): two lanes on the frozen local commit `11966d19`, briefed on round 4's pass and what came
  with it only (`reports/e2e-canopy-2026-09-02/drafts/lane16PR5_common_brief.md` and
  `lane16PR5{A,B}_phase16_port_brief.md`). The reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-25_validator_reports_phase16_port_round5.md`.
  - **Lane 16P-R5A** (replay and re-derivation of round 4's pass, records and probes): SOUND-WITH-FIXES, three MINORs
    and six NITs. The pass replays byte for byte, every figure it adds re-derives, and round 4's 46 probes rebuild
    from their sources but for the three recorded edits.
  - **Lane 16P-R5B** (adversarial on round 4's changes, the provenance refs and the landing): SOUND-WITH-FIXES, three
    MAJORs, three MINORs and nine NITs. Every round-4 finding was taken, three of them in another form or in part.
  - Their own probes are archived as `util/ad-hoc/2026-10-25_phase16_r5_{a,b}_*.py` (21 files: 14 and 7); the
    prescreen predicted no CodeQL alert on them.
  - **What round 5 changed** (`util/ad-hoc/2026-10-25_phase16_ledger_round5_corrections.py`, with the fixer's
    docstring outside it; each re-derived by the orchestrator before it was applied):
    - the trio's pid files: `/tmp`'s age removed them with the legs', and the trio's cascor (`:8202`, running since
      2026-09-22 and reparented to `systemd --user`) matches the reaper's candidate filter with neither protection
      key, so a reaper run without `--dry-run` would kill it. Nothing schedules the reaper on this host. O13 now asks
      for those files (Lane 16P-R5B's MAJOR 1);
    - three local-only canopy commits the ledger cites, now in A6: `eab7cf43` (Phase 6), on reflogs alone and past
      git's expiry since 2026-10-10, and `85415f3c` and `a967a5bd` (Phase 8's v2 and v3 freezes), which only
      `fix/f054-replay-block-clientside` holds. canopy's unheld reflog-only commits are five, and O2 names Phases 6 to
      16 (Lane 16P-R5B's MAJOR 2);
    - the messages to turing that superseding the round-4 handoff had dropped, with an acknowledgement asked, and the
      landing's stop if Phase 17 lands first (Lane 16P-R5B's MAJOR 3). turing's session had acknowledged item 9's and
      A2's changes on 2026-10-25, by its reply, which the Linux host cannot verify;
    - the new handoff's landing: the rounds' stop condition, the PR body's filling, the push tool's rebase hint, the
      review-thread query and the memory update (Lane 16P-R5B's MINOR 1 and NITs 3 and 4);
    - the legs: a leg-to-worktree map, the pid-file restore before any stop, the stop only after item 35's drives,
      and the restored files' own ten-day age (Lane 16P-R5B's MINOR 2, Lane 16P-R5A's MINOR 1);
    - A9's hold on `partitioned-twirling-stream`, the only holder of `ada8e50c` (Lane 16P-R5B's MINOR 3);
    - the archive record's 20 staged copies (Lane 16P-R5A's MINOR 2); round 4's record (both lanes); the round-4
      handoff's banner, the PR body draft's Files list, every `provenance/*` ref kept, the `gc` note's `--auto` and
      the parent's stale triage comment (both lanes); and wording.
  - **Not taken:**
    - Lane 16P-R5A's NIT 3: the `MEMORY.md` line was updated after round 4's freeze, before the lanes launched; the
      lane read an earlier snapshot.
    - Its NIT 5: a table row over 512 characters in a directory no gate reads, beside two rows already over.
    - Its NIT 6: a split row at the ledger's `:3584`, on `main` before this branch and outside this phase.
    - Lane 16P-R5B's NIT 9: the comma inside the fixer's header list.
    - Lane 16P-R5A's MINOR 3 as a docstring edit: round 4's pass is a record, so round 4's record names what it
      omits instead.
  - **Unresolved dissent.** Unchanged: F-CANOPY-067's (Phase 13, Lane 13-B), as round 2's record states it.
  - **Round 5 changed owed actions** (O13's trio pid files, the refs O2 decides, the messages to turing and the
    landing's steps), so §4 of the consensus procedure requires round 6.""",
    ),
    # ==== Still owed: item 29. Lanes 16P-R5B MINOR 2 and 16P-R5A MINOR 1 (the restore), Lane 16P-R5B MAJOR 1 (the trio).
    (
        LEDGER,
        """    (`:8052`, `:8053`, `:8058`, `:8059`), once item 35's drives have been run there or moved elsewhere. The legs' pid
    files have aged out of `/tmp`, so the launcher's `down` cannot stop them and the reaper's pid-file key no longer
    protects them: write each listener's pid back to `/tmp/juniper-e2e/canopy-<port>.pid` before item 35 uses them,
    after confirming its working directory is its verify worktree's `src/`, and stop a leg only by that pid (round
    4, Lane 16P-R4B);""",
        """    (`:8052`, `:8053`, `:8058`, `:8059`), once item 35's drives have been run there or moved elsewhere. The legs' pid
    files have aged out of `/tmp`, so the launcher's `down` cannot stop them and the reaper's pid-file key no longer
    protects them. Before item 35 uses them, or before stopping them, write each listener's pid back to
    `/tmp/juniper-e2e/canopy-<port>.pid`, only after confirming its working directory is its verify worktree's `src/`
    (`:8052` and `:8058` the merge's, `:8053` and `:8059` the parent's), and within ten days of its use, since `/tmp`
    ages it too; stop a leg only by that pid (rounds 4 and 5, Lanes 16P-R4B, 16P-R5A and 16P-R5B). The trio's pid
    files aged out with them, and its cascor (`:8202`) now matches the reaper's candidate filter with neither
    protection key: run the reaper only with `--dry-run` until the owner rules (O13; round 5, Lane 16P-R5B);""",
    ),
    # Lane 16P-R5B NIT 1 (three provenance refs) and MAJOR 2 (A6 now lists Phases 6 to 15's local-only commits).
    (
        LEDGER,
        """    run from the main checkout by a session started there or by the owner: keep the local provenance branch, and the
    local branch `docs/canopy-e2e-phase16`, the only ref holding this phase's freeze commits (`3050eaec`, `486e05ba`
    and each later round's), which its Consensus record cites and its passes replay from. Their removal waits on O2:
    the parent's § Context A6 lists both branches, beside the freezes of Phases 9 to 15 (rounds 3 and 4);""",
        """    run from the main checkout by a session started there or by the owner: keep every local `provenance/*` ref (A6
    lists three on the Linux host), and the local branch `docs/canopy-e2e-phase16`, the only ref holding this phase's
    freeze commits (`3050eaec`, `486e05ba` and each later round's), which its Consensus record cites and its passes
    replay from. Their removal waits on O2: the parent's § Context A6 lists them, beside the local-only commits of
    Phases 6 to 15 (rounds 3 to 5);""",
    ),
    # ==== The new handoff. Lane 16P-R5B MINOR 1: the rounds come first.
    (
        H_1025,
        """1. **Land the PR** if it has not merged.""",
        """1. **Land the PR** if it has not merged, once the last round in Phase 16's Consensus record changed no number,
   disposition or owed action (§4 of the consensus procedure); until then run the next round as
   `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`'s items 1 to 3 describe.""",
    ),
    # Lane 16P-R5B MAJOR 3: if Phase 17 lands first.
    (
        H_1025,
        """     none shared; check again just before the push). Then:""",
        """     none shared; check again just before the push). If a path is shared, as when Phase 17 lands first, stop:
     rebuild each shared file from `origin/main` by replaying Phase 16's edits, as
     `util/ad-hoc/2026-10-20_phase15_rebuild_shared_files_for_landing.py` did, never by a rebase. Then:""",
    ),
    # Lane 16P-R5B NIT 3: the push tool's rebase hint.
    (
        H_1025,
        """       `python3 util/ad-hoc/2026-09-24_push_phase9_signed_groups.py --base <full f694a450 sha> --branch docs/canopy-e2e-phase16 --subject "docs(canopy-e2e): ledger Phase 16"`;""",
        """       `python3 util/ad-hoc/2026-09-24_push_phase9_signed_groups.py --base <full f694a450 sha> --branch docs/canopy-e2e-phase16 --subject "docs(canopy-e2e): ledger Phase 16"`;
       if it says to rebase, its `--base` is wrong: pass `f694a450`'s full sha, and never rebase;""",
    ),
    # Lane 16P-R5B MINOR 1 (the PR body) and MAJOR 3 (what the open message must carry).
    (
        H_1025,
        """     - open the PR, with its body made from `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`, which
       lands with the branch:
       `gh pr create --repo pcalnon/juniper-ml --base main --head docs/canopy-e2e-phase16 --title "<title>" --body-file <body>`;
     - message turing's Phase 17 session with the PR number, by SendMessage to the name `ListAgents` shows for it;""",
        """     - open the PR with a copy of `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md` as its body (the
       draft itself lands with the branch), its `**Consensus**` line filled from Phase 16's Consensus record, its
       counts re-checked against the triage and `git diff --name-only f694a450 HEAD`, and its attribution lines the
       landing session's:
       `gh pr create --repo pcalnon/juniper-ml --base main --head docs/canopy-e2e-phase16 --title "<title>" --body-file <that copy>`;
     - message turing's Phase 17 session with the PR number, by SendMessage to the name `ListAgents` shows for it,
       and with what `main`'s copies do not yet say: Phase 17 lands only after this PR merges, its ledger, parent and
       INDEX built from `origin/main` after that merge (h1021's RENUMBERED note); h1021's item 9 now removes
       `sequential-coalescing-boot` with `git worktree remove` alone and keeps its branch until O2; and the parent's
       A2 now forbids rebasing a branch whose freezes the ledger cites. Ask for an acknowledgement: an unanswered
       send is not agreement;""",
    ),
    # Lane 16P-R5B NIT 4: `reviewThreads` takes no `isResolved` argument.
    (
        H_1025,
        """   - Then run `python3 util/wait_for_checks.py --pr N`, query `reviewThreads(isResolved:false)` (a CodeQL thread
     blocks the merge), and check `auto_merge`.""",
        """   - Then run `python3 util/wait_for_checks.py --pr N`; list the unresolved review threads, since a CodeQL thread
     blocks the merge
     (`gh api graphql -f query='query{repository(owner:"pcalnon",name:"juniper-ml"){pullRequest(number:N){reviewThreads(first:100){nodes{isResolved path}}}}}' --jq '[.data.repository.pullRequest.reviewThreads.nodes[]|select(.isResolved|not)]'`);
     and check `auto_merge`.""",
    ),
    # Lane 16P-R5B MAJOR 3 and MINOR 1: the merge message, then the memory.
    (
        H_1025,
        """   - **Then message turing's Phase 17 session** again, the same way (it asked for the open and the merge). Send the
     PR number, the merge sha, the highest item (37), the triage line, this file's name, and O18.""",
        """   - **Then message turing's Phase 17 session** again, the same way (it asked for the open and the merge). Send the
     PR number, the merge sha, the highest item (37), the triage line, this file's name, O18, and that h1021's
     RENUMBERED note and item 9 and the parent's A2 are now on `main`. Then update the auto-memory arc entry and its
     `MEMORY.md` line.""",
    ),
    # Item 29. Lane 16P-R5B NIT 1.
    (
        H_1025,
        """     would push it. Keep the provenance branch.""",
        """     would push it. Keep every `provenance/*` ref (A6 lists three on this host).""",
    ),
    # Lanes 16P-R5B MINOR 2 and 16P-R5A MINOR 1: the restore and its map; the stop only after item 35. Lane 16P-R5B
    # MAJOR 1: the trio's pid files.
    (
        H_1025,
        """     reaper's pid-file protection no longer covers them. Before item 35 uses them, write each listener's pid back to
     `/tmp/juniper-e2e/canopy-<port>.pid`, after confirming its working directory is its verify worktree's `src/`.
     Then stop a leg with `CANOPY_VERIFY_RUN_DIR=/tmp/juniper-e2e bash util/ad-hoc/2026-09-04_canopy_verify_instance.bash down <port>`,
     which kills by that pid, never by port, and check `ss -ltnH` (round 4, Lane 16P-R4B).
   - **Never touch the trio** (`:8051`, `:8101`, `:8202`).""",
        """     reaper's pid-file protection no longer covers them. Before item 35 uses them, or before stopping them, write
     each listener's pid back to `/tmp/juniper-e2e/canopy-<port>.pid`: take it from `ss -ltnpH 'sport = :<port>'`, and
     write it only if `readlink /proc/<pid>/cwd` is the leg's verify worktree's `src/` (`:8052` and `:8058` the
     merge's, `…verify--pacer-731-merged--20261010-0600--25c5c887`; `:8053` and `:8059` the parent's,
     `…control--pre-731-main--20261010-0600--4f69524b`). `/tmp` ages those files at 10 days too, so write them within
     ten days of their use. Once item 35's drives on a leg are done, stop it with
     `CANOPY_VERIFY_RUN_DIR=/tmp/juniper-e2e bash util/ad-hoc/2026-09-04_canopy_verify_instance.bash down <port>`,
     which kills by that pid, never by port, and check `ss -ltnH` (rounds 4 and 5, Lanes 16P-R4B, 16P-R5A and
     16P-R5B).
   - **Never touch the trio** (`:8051`, `:8101`, `:8202`).
   - **The trio's pid files are gone too.** `util/isolated_stack.bash` wrote
     `/tmp/juniper-e2e/juniper-{data,cascor,canopy}.pid` (`:380`, `:412`, `:522`) when it launched the trio on
     2026-09-22, and `/tmp`'s age removed them with the legs'. Its cascor (`:8202`), started as `uvicorn` in
     `JuniperCascor1` and reparented to `systemd --user`, matches `util/reap_pytest_orphans.bash`'s candidate filter
     (`:161`) and holds neither protection key, so a run of the reaper would kill it. Run the reaper only with
     `--dry-run` until the owner (O13) has those pid files restored or rules on the trio (round 5, Lane 16P-R5B).""",
    ),
    # ==== The round-4 handoff. Lane 16P-R5B NIT 7: its banner against its own Scope line.
    (
        H_R4,
        """> **SUPERSEDED 2026-10-25** by `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
> (h1025), whose Supersedes line names this file. A later session ran round 4 from this file on 2026-10-25, and the
> rounds after it (Phase 16's Consensus record, in `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`).
> The landing and the work after it are h1025's.""",
        """> **SUPERSEDED** by `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md` (h1025), which
> lands with Phase 16's PR and, as this file's Scope line says, supersedes it once that PR merges; h1025's Supersedes
> line names this file. A later session ran Phase 16's rounds from round 4 on, from this file (Phase 16's Consensus
> record, in `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`). The landing and the work after it
> are h1025's.""",
    ),
    # ==== The parent: A6. Lane 16P-R5B MAJOR 2: the three canopy commits A6 missed.
    (
        H_PARENT,
        """| canopy | **reflog only** of `fix/idle-cuts-round3-wording` (+ its worktree HEAD) | `26bf27b3`, `96e7b105`, `b07943d6` |""",
        """| canopy | **reflog only** of `fix/idle-cuts-round3-wording` (+ its worktree HEAD) | `26bf27b3`, `96e7b105`, `b07943d6` |
| canopy | **reflog only** of `fix/f035-metrics-store-running-guard` (+ its worktree HEAD, `…fix--f035-metrics-store-running-guard--20260910-0459--8cfb29ac`), amended to `6f04da6e` on 2026-09-10 (added 2026-10-25, round 5 of Phase 16's review) | `eab7cf43` (Phase 6's `:8053` leg) |""",
    ),
    (
        H_PARENT,
        """| canopy | branch `fix/f054-replay-block-clientside` | `723ee812` (two branches hold it) |""",
        """| canopy | branch `fix/f054-replay-block-clientside` (+ its worktree HEAD) | `723ee812` (two branches hold it), and alone Phase 8's frozen local commits `85415f3c` (v2) and `a967a5bd` (v3), which the ledger cites (`:8381`, `:8520`; added 2026-10-25, round 5 of Phase 16's review) |""",
    ),
    # The gc note. Lane 16P-R5A NIT 1 (`--auto` runs only past its limits); Lane 16P-R5B MAJOR 2 (five) and NIT 2.
    (
        H_PARENT,
        """16P-R4B): gc config is default, so any `git gc`, `--auto` included, drops a reflog entry whose commit its ref's tip does not reach once
the entry is 30 days old (`gc.reflogExpireUnreachable`), in every worktree, and can then prune the commit. canopy's four reflog-only
commits above are past that (their last entries are of 2026-09-23/24) and have no hold; a hold is a local branch at each commit.
Phases 10 and 11's, which it would have reached from 2026-11-03, are held by the two `provenance/` refs above.""",
        """16P-R4B): gc config is default, so any `git gc` that runs, including one `--auto` starts once `gc.auto`'s 6,700 loose objects or
`gc.autoPackLimit`'s 50 packs are exceeded, drops a reflog entry whose commit its ref's tip does not reach once the entry is 30 days
old (`gc.reflogExpireUnreachable`), in every worktree, and can then prune the commit (round 5, Lane 16P-R5A). canopy's five
reflog-only commits above are past that (their last entries are of 2026-09-10 and 2026-09-23/24) and have no hold; a hold is a local
branch at each commit. Phases 10 and 11's, which it would have reached from 2026-11-03 to 2026-11-07, are held by the two
`provenance/` refs above.""",
    ),
    # A9. Lane 16P-R5B MINOR 3: hold, not eligible.
    (
        H_PARENT,
        """(owner-run, C1). Also `bubbly-meandering-pie` (the combined session; its draft is
superseded by this file) and `lively-humming-pixel`, `partitioned-twirling-stream` (earlier Phase 7/8 sessions; the latter holds `ada8e50c`).""",
        """(owner-run, C1). Also hold until A6 is answered: `bubbly-meandering-pie` (the combined session; its draft is
superseded by this file), and `lively-humming-pixel` and `partitioned-twirling-stream` (earlier Phase 7/8 sessions; the latter's branch is
the only holder of `ada8e50c`, which GitHub does not have; round 5 of Phase 16's review, Lane 16P-R5B).""",
    ),
    # O2 (Lane 16P-R5B MAJOR 2) and O13 (MAJOR 1).
    (
        H_PARENT,
        """O2 A6 provenance refs, Phases 9 to 16 and the 2026-10-10 review (urgent
before any cleanup or `gc`: canopy's reflog-only rows are past git's 30-day expiry).""",
        """O2 A6 provenance refs, Phases 6 to 16 and the 2026-10-10 review (urgent
before any cleanup or `gc`: canopy's five reflog-only commits are past git's 30-day expiry).""",
    ),
    (
        H_PARENT,
        """O13 who may stop the
trio and who pulls primaries under the freeze.""",
        """O13 who may stop the
trio and who pulls primaries under the freeze, and whether to restore the trio's pid files, which `/tmp` aged out (its cascor is
reapable until then; round 5 of Phase 16's review).""",
    ),
    # Lane 16P-R5B NIT 8: the verification block's triage is of 2026-10-03.
    (
        H_PARENT,
        """# 70 / 48 / 1 / 2 / 19; P0 1; P1 6; P2 12""",
        """# 70 / 48 / 1 / 2 / 19; P0 1; P1 6; P2 12 on 2026-10-03 (86 / 64 / 1 / 2 / 19 on 2026-10-25)""",
    ),
    (
        H_PARENT,
        """HELD by A6 (branch holds `723ee812`)""",
        """HELD by A6 (branch holds `723ee812`, and alone `85415f3c` and `a967a5bd`)""",
    ),
    # ==== The PR body draft. Lane 16P-R5B MAJOR 2, MAJOR 1 and NIT 5; Lane 16P-R5A NIT 2.
    (
        PR_DRAFT,
        """A6 now lists the holders of every freeze the ledger cites, from Phase 9 to this phase. Phases 10 and 11's eleven freezes had been reflog-only since their branches were rebased, which git's default gc would have pruned from 2026-11-03. Two local refs on the Linux host, `provenance/canopy-e2e-phase10-freezes` and `provenance/canopy-e2e-phase11-freezes`, have held them since 2026-10-25. canopy's four reflog-only commits are past the 30-day expiry and have no hold (O2).""",
        """A6 now lists the holders of every local-only commit the ledger cites, from Phase 6 to this phase. Phases 10 and 11's eleven freezes had been reflog-only since their branches were rebased; git's default gc would have expired their reflog entries from 2026-11-03 to 2026-11-07, and then pruned them. Two local refs on the Linux host, `provenance/canopy-e2e-phase10-freezes` and `provenance/canopy-e2e-phase11-freezes`, have held them since 2026-10-25. canopy's five reflog-only commits are past the 30-day expiry and have no hold (O2).
- **The trio's pid files** aged out of `/tmp` with the verify legs', so the trio's cascor is reapable until the owner rules (O13).""",
    ),
    (
        PR_DRAFT,
        """  - PORTED banners on the two 2026-10-10 handoffs;""",
        """  - the two 2026-10-10 handoffs, new here, each with a PORTED banner;""",
    ),
    (
        PR_DRAFT,
        """  - the 2026-10-10 review's and Phase 16's briefs and verbatim reports, and this PR body's draft.""",
        """  - the 2026-10-10 review's and Phase 16's briefs and verbatim reports, the 2026-10-10 review's PR body draft (`phase12_pr_body_draft.md`, bannered), and this PR body's draft.""",
    ),
    (
        PR_DRAFT,
        """  - the 2026-10-10 instruments, passes and 182 lane probes;
  - repairs to four census instruments (item 24's push-order comparison, and T-apply's clamp record);""",
        """  - the 2026-10-10 instruments and run wrappers, passes, 182 lane probes and four review tools;
  - repairs to four census instruments (item 24's push-order comparison, T-apply's clamp record, and the shim's docstring);""",
    ),
    # ==== The archive record. Lane 16P-R5A MINOR 2: the fixer's staged copies, not its self-test; then round 5's run.
    (
        ARCHIVE_RUNS,
        """  under lane `a`'s `work/` (the fixer's test forms, a planted G5 literal and a prescreen canary), 20 under its `tmp/`
  (the fixer's self-test files), and lane `b`'s canary.""",
        """  under lane `a`'s `work/` (the fixer's test forms, a planted G5 literal and a prescreen canary), 20 under its `tmp/`
  (the fixer's staged copies of those test forms, from the check it runs before writing; `--self-test` writes no
  file: round 5, Lane 16P-R5A), and lane `b`'s canary.""",
    ),
    (
        ARCHIVE_RUNS,
        """  and its header says so; the list's values are unchanged, and no other line differs from the lane's source.""",
        """  and its header says so; the list's values are unchanged, and no other line differs from the lane's source.

## Round 5 (archived 2026-10-25)

- **Lanes:** `a` = Lane 16P-R5A, `b` = Lane 16P-R5B.
- **Blob listings:** round 4's, and juniper-ml `11966d19`.
- **Excludes:**
  - lane `a`: `after/*`, `replay/*`, `pass_r4.py`, `t1196/*`, `fixrun/*`, `out/*`, `mylistings/*`, `triage/*`;
  - lane `b`: `ext/*`, `ext45/*`, `replay/*`, `sim/*`.
- **Printed:** `TOTAL archive=21 left-out-copies=0 excluded=2249 refused=0`, of 2,270 files, as its dry run had.
- **By content:** of the 2,249 excluded, 2,247 are copies the listings recognise, and 2 are lane `a`'s extractions of
  canopy's `dashboard_manager.py` at commits no listing covers (`v0.5.0`, `fbf01dff`).
- **Fixed:** none; the prescreen predicted no alert.""",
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
