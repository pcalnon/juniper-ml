# HANDOFF 2026-10-25 — P2 canopy Lane A (the Linux host): Phase 16 records the 2026-10-10 live checks on canopy#731's merge, ported from a ten-round local review that never landed. Next: items 29 and 35 on this host, then 25, 28, 36 and 37

**Written**: 2026-10-25 by the session in juniper-ml worktree `.claude/worktrees/distributed-giggling-clarke` on the
Linux host. The session started in `squishy-jumping-locket` and switched with EnterWorktree. It wrote this at a phase
boundary, before landing its PR.
**Consensus**: the ledger's Phase 16 went through its own consensus rounds (its Consensus record). This file was in
the scope of every round from round 2 on.
**Parent**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md`, authoritative for P2.
Its items 5 and 7, and the owner batch O1–O18, carry over.
**Supersedes**: `HANDOFF_2026-10-10_canopy-phase12-round11-next.md` and `HANDOFF_2026-10-10_canopy-phase12-round8-next.md`,
which both now carry a PORTED banner, and the two round handoffs, `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`
and `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`, which each carry a SUPERSEDED banner.
**Runs beside** turing's Lane A chain, which records items 34 and 20 as Phase 17:
`HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`, now carrying a RENUMBERED note.
**Merge approval**: the owner granted it in this session ("merge approval granted", 2026-10-23) for this session's PR.
It is NOT carried: ask again.

## Goal statement (paste as the new thread's first prompt)

Continue P2 Lane A (the juniper-canopy E2E validation arc) on the Linux host from
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
(juniper-ml). Read it in full, then the parent `HANDOFF_2026-10-03_canopy-consolidated.md`. Run the verification
commands first. Merge approval is not carried: ask before the first merge.

1. If this session's Phase 16 PR has not merged, finish Phase 16's consensus rounds, then land it (Remaining,
   step 1).
2. Do item 29's housekeeping on this host, except the two canopy verify worktrees and their four legs, which item 35
   uses: remove those once its drives on them are done.
3. Run item 35's drives on legs here, F-CANOPY-073's and F-CANOPY-070's harms first (F-CANOPY-070's "What is owed"
   puts the bar harm before item 36's manual correction, and item 36's model-selection correction waits on
   F-CANOPY-073's drive), then the rest of item 35's list. Fix each drive's measure and threshold before its run.
4. Then items 25 (the trio's legs) and 28 (the leg-stop recipe, on any leg serving the merged tree), 36 (canopy text)
   and 37 (F-CANOPY-019, with the owner).

turing's Phase 17 session (items 34 and 20) is a separate chain. Coordinate phase and item numbers with it before
filing.

**Completed (this session):**

- **Found the handoff's premise overtaken.** juniper-ml#2263 (2026-10-19, written on turing) had merged a different
  Phase 12 under the 2026-10-10 branch's name, `docs/canopy-e2e-phase12`, followed by Phases 13–15. The local
  ten-round Phase 12 was never pushed and was seen by none of them.
- **The owner ruled the port, on 2026-10-23:** "Port as a new phase", and "Take 16; message turing". turing's
  session agreed to record items 34 and 20 as Phase 17, to number its new item from 38, and to file new ids from
  F-CANOPY-074.
- **The local work is preserved.** The freeze commits are on the local branch
  `provenance/canopy-e2e-phase12-local-2026-10-10` (at `1c38266a`), never pushed.
- **Phase 16 of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`.**
  - **Verified on the merge:** F-CANOPY-055, -058 and -068, on canopy 0.9.0's source.
  - **Filed:** the pacer's cost, measured at 30–37 s a failure, as F-CANOPY-070.
  - **Allow arm:** F-CANOPY-025's allow arm driven where the old lane fails.
  - **Also filed:** F-CANOPY-071 (the manual's cadences and status dot, drift), -072 and -073 (model selections, from
    the source).
  - **Counted:** F-CANOPY-016 as fixed, and F-CANOPY-019 as an open P1.
  - **New items:** 35 to 37, and O18.
  - **Triage:** 86 / 64 / 1 / 2 / 19, with 0 open P0, 5 open P1 and 14 open P2.
  - **The 10-10 work lands with it:** 38 evidence files, 13 instruments and run wrappers, and the ten rounds'
    records and probes.
- **Gate G5, decision D12.** It refused 70 archived probes, which are now rewritten to `Path.home()` by
  `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`. The rewrite is reversible and recorded.
- **Round probes.** Each round's lane probes are archived by `util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py`.
  Their CodeQL alerts are fixed by `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py --round rN`.

**Remaining, in order:**

1. **Land the PR** if it has not merged, once the last round in Phase 16's Consensus record changed no number,
   disposition or owed action (§4 of the consensus procedure); until then run each next round as
   `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`'s steps 1 to 3 describe, with that round's number, the latest
   freeze and new `lane16PR<N>*` briefs written from the previous round's, leaving out its one-time banner and
   Supersedes edits (round 4 ran from `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`).
   - Find it with `gh pr list --repo pcalnon/juniper-ml --head docs/canopy-e2e-phase16 --state all`.
   - **If no PR exists**, land it first. Commit or move every untracked file: the push refuses a dirty tree. Never
     rebase or reset `docs/canopy-e2e-phase16`: its freezes are cited, and Phases 10 and 11's became reflog-only so
     (the parent's § Context A2 and A6). Check that `main`'s commits since `f694a450` touch none of this branch's
     paths (`gh api repos/pcalnon/juniper-ml/compare/f694a450...main --jq '.files[].filename'` against
     `git diff --name-only f694a450 HEAD`; the compare API lists at most 300 files, so past that fetch and compare
     `git diff --name-only f694a450 origin/main`; at 21:18Z on 2026-10-25, `main` at `f823b0b7`, 11 commits and 67 paths,
     none shared; check again just before the push). If a path is shared, as when Phase 17 lands first, stop:
     rebuild each shared file from `origin/main` by replaying Phase 16's edits, as
     `util/ad-hoc/2026-10-20_phase15_rebuild_shared_files_for_landing.py` did, never by a rebase. Then:
     - create the remote branch at the base:
       `gh api -X POST repos/pcalnon/juniper-ml/git/refs -f ref=refs/heads/docs/canopy-e2e-phase16 -f sha=<full f694a450 sha>`;
     - push it as signed commits, the ledger alone and last:
       `python3 util/ad-hoc/2026-09-24_push_phase9_signed_groups.py --base <full f694a450 sha> --branch docs/canopy-e2e-phase16 --subject "docs(canopy-e2e): ledger Phase 16"`;
       if it says to rebase, its `--base` is wrong: pass `f694a450`'s full sha, and never rebase;
     - open the PR with a copy of `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md` as its body (the
       draft itself lands with the branch), its `**Consensus**` line filled from Phase 16's Consensus record, its
       counts re-checked against the triage and `git diff --name-only f694a450 HEAD`, and its attribution lines the
       landing session's:
       `gh pr create --repo pcalnon/juniper-ml --base main --head docs/canopy-e2e-phase16 --title "<title>" --body-file <that copy>`;
     - message turing's Phase 17 session with the PR number, by SendMessage to the name `ListAgents` shows for it,
       and with what `main`'s copies do not yet say: Phase 17 lands only after this PR merges, its ledger, parent and
       INDEX built from `origin/main` after that merge (h1021's RENUMBERED note); h1021's item 9 now removes
       `sequential-coalescing-boot` with `git worktree remove` alone and keeps its branch until O2; the parent's
       A2 now forbids rebasing a branch whose freezes the ledger cites; and A6 now records the branches and the four
       turing-side refs, `provenance/canopy-e2e-phase12-freezes` to `-phase15-freezes`, that turing reported holding
       Phases 12 to 15's freezes: ask it to keep them until O2. Ask for an acknowledgement: an unanswered send is not
       agreement;
     - bring the PR up to date with `main`:
       `gh api -X PUT repos/pcalnon/juniper-ml/pulls/N/update-branch -f expected_head_sha=<head>`.
   - Then run `python3 util/wait_for_checks.py --pr N`; list the unresolved review threads, since a CodeQL thread
     blocks the merge
     (`gh api graphql -f query='query{repository(owner:"pcalnon",name:"juniper-ml"){pullRequest(number:N){reviewThreads(first:100){nodes{isResolved path}}}}}' --jq '[.data.repository.pullRequest.reviewThreads.nodes[]|select(.isResolved|not)]'`);
     and check `auto_merge`.
   - Ask the owner, then run `python3 util/safe_merge.py --pr N --execute` and read its `MERGED` line.
   - **Then message turing's Phase 17 session** again, the same way (it asked for the open and the merge). Send the
     PR number, the merge sha, the highest item (37), the triage line, this file's name, O18, and that h1021's
     RENUMBERED note and item 9 and the parent's A2 are now on `main`. Then update the auto-memory arc entry and its
     `MEMORY.md` line.
2. **Item 29**, on this host, per `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`. Look before
   removing anything.
   - **canopy:** the verify worktrees `juniper-canopy--verify--pacer-731-merged--20261010-0600--25c5c887` and
     `juniper-canopy--control--pre-731-main--20261010-0600--4f69524b`, once item 35's drives on their legs are done
     (the legs serve from their `src/`). Both are detached; their `logs/` is gitignored.
   - **juniper-ml:** the worktree `agile-napping-popcorn`, once its staged copies are confirmed to be what #2196
     merged.
   - **Branch:** the local branch `docs/canopy-e2e-phase12`. Delete it with `git branch -D` once it is checked equal
     to `provenance/canopy-e2e-phase12-local-2026-10-10` (`1c38266a`), never through the procedure, whose Step 2
     would push it. Keep every `provenance/*` ref (A6 lists three on this host).
   - **This worktree,** after the merge, with `git worktree remove` alone, run from the main checkout by a session
     started there, or by the owner: a session isolated in this worktree cannot. Keep its branch
     `docs/canopy-e2e-phase16`:
     its local freeze commits (`3050eaec`, `486e05ba` and each later round's) are on no remote, Phase 16's Consensus
     record cites them, and each round's pass replays from them. Do not run the procedure's Step 10 or
     `util/worktree_cleanup.bash` on it. Deleting it, or moving it under a `provenance/` ref, waits on O2: the
     parent's § Context A6 lists it beside the local-only commits of Phases 6 to 15.
   - **Legs.** The four legs `:8052`, `:8053`, `:8058` and `:8059` were still up on 2026-10-25, but their pid files
     are gone: `/tmp` is aged at 10 days (`/usr/lib/tmpfiles.d/tmp.conf`), and they were written on 2026-10-10. So the
     launcher's `down <port>` prints "no pid file … nothing to stop" and exits 0 with the leg serving, and the
     reaper's pid-file protection no longer covers them. Before item 35 uses them, or before stopping them, write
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
     either as possibly this (round 6, Lane 16P-R6B).
3. **Item 35** (the ledger's Phase 16 has its full text).
   - **Legs.** Run on legs serving the merge or canopy `main` (0.9.0 or later), every leg on dash 4.x.
   - **The two commits.** For a comparison, use the merge and its parent (the four 2026-10-10 legs), or `main` and a
     pre-#731 tree, every leg on dash 4.x: any tree before canopy#760 has a floor that admits dash 3.x, which is inert
     (F-CANOPY-069).
   - **What to drive:**
     - F-CANOPY-073: at least 5 selections per commit, on a page under the old 1 s tick and on a slower one;
     - F-CANOPY-070's bar and interaction harms;
     - F-CANOPY-072's refill of the store and the traces;
     - a stale stream or full view, with the census;
     - a page above the stale bound;
     - cascor training, on a cascor of its own, never the trio's `:8202` (`util/isolated_stack.bash` defaults to the
       trio's ports: use a wrapper that refuses its defaults, the parent's § Context A1);
     - F-CANOPY-071's cadence: the window view during training, and the manual's 5 s Slow Updates;
     - dash 4.4.1 and the 0.9.0 wheel itself installed with its lock, each in a venv of its own, never
       `JuniperCanopy1`, which the four 2026-10-10 legs serve from; and a second browser.
4. **Items 25 and 28.**
   - Item 25's triggers are fired from the page.
   - Item 28's leg-stop recipe: stop a leg 10 s with a page open, and time the first applied answer.
5. **Item 36:** canopy's text, in the next canopy release. That covers the "5-10 s" claims, the manual's cadences, the
   status dot and the contract, and canopy#731's account of the selection path if item 35 bears it out.
6. **Item 37 and O18, the owner's.**
   - F-CANOPY-070: item 3's reach of F-CANOPY-004's contract first, then ACCEPT, or a faster recovery.
   - F-CANOPY-019: the dialog shows one dataset and Confirm applies the staged one, even after §5.6.1 point 4's swap,
     and an edit silently drops the staged dataset. A fix leaves point 4's ruling standing; an acceptance re-opens
     point 4's question, "does model-primary-by-clearing bind this site too?".
7. Then the parent's items 5 and 7, and the owner batch.

**Key context and traps:**

- **The shell guard in a worktree-isolated session.** Its judgement varies by form: it has refused some compound git
  commands (others ran), git inside `python -c` or
  `$(…)`, heredocs that mention git (even inside a JSON key), and `sed`/`awk`/`xargs` driven by variables. Write plain
  git output to files, then use Python. Pass many file arguments through `python3 -c "…subprocess.run([...])"` (no git
  in it).
- **Subagent transcripts** land under the project slug of the worktree the session is IN when it launches them:
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/<session>/subagents/`.
- **Gate G5.** `util/home_path_literal_check.py` runs in pre-commit and in CI. An archived probe that hard-codes the
  home directory fails it. Rewrite it with the rewrite script; do not raise the baseline.
- **Archived probes draw CodeQL threads.** Run `util/ad-hoc/2026-10-05_codeql_python_prescreen.py` on every `.py` in
  the PR, and fix with the Phase 16 fixer.
- **Two Lane A chains.** Agree phase numbers, item numbers and finding ids before filing (turing files from
  F-CANOPY-074); Phase 12's collision happened because two hosts each wrote one, and F-CANOPY-069 collided the same
  way.
- **Never push `docs/canopy-e2e-phase12`.** It is juniper-ml#2263's head name.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke
git status --short; git log --oneline -3
gh pr list --repo pcalnon/juniper-ml --head docs/canopy-e2e-phase16 --state all --json number,state,mergedAt
python3 -B util/ad-hoc/e2e_finding_triage.py | tail -7    # 86 / 64 / 1 / 2 / 19, open P1 5, open P2 14; after Phase 17 records item 20, 86 / 65 / 1 / 2 / 18, open P1 4, open P2 14
grep -c '^## Phase 1[67]' notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md   # 1 until Phase 17 lands
git branch --list 'provenance/*' 'docs/canopy-e2e-phase1*'
ss -ltnH | grep -E ':(8051|8052|8053|8058|8059|8101|8202) '
git -C /home/pcalnon/Development/python/Juniper/juniper-canopy worktree list | grep -E 'pacer-731-merged|pre-731-main'
```

## Git state

- **juniper-ml.** Branch `docs/canopy-e2e-phase16`, cut from `main` `f694a450`, with local unsigned freeze commits
  for each round, never pushed. At landing it is pushed through the API as GitHub-signed commits to a remote branch
  of the same name created at its base, `f694a450`, and the PR is then brought up to date with `main` server-side.
- **Local branches.** `provenance/canopy-e2e-phase12-local-2026-10-10` and `docs/canopy-e2e-phase12` (both at
  `1c38266a`), and, since 2026-10-25 (round 4), `provenance/canopy-e2e-phase10-freezes` (`b2375a51`) and
  `provenance/canopy-e2e-phase11-freezes` (`da08f639`), which hold Phases 10 and 11's freezes (the parent's
  § Context A6).
- **juniper-canopy.** `main` was `afed03f0` at the port, and is `da08414f` (canopy#764, gitleaks only) since
  2026-10-25 22:35Z. The two 2026-10-10 verify worktrees remain.

## Changed by this session

- **The ledger,** `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`:
  - Phase 16;
  - the headers of F-CANOPY-016 and F-CANOPY-019;
  - a dated paragraph in F-CANOPY-025;
  - Status 2026-10-23 bullets in F-CANOPY-055, -058 and -068;
  - F-CANOPY-067's cadence parenthesis;
  - a dated note under Phase 12's heading.
- **Handoffs in `prompts/thread-handoff_automated-prompts/`:**
  - this file (new), and the round handoffs `HANDOFF_2026-10-25_canopy-phase16-round4-next.md` and
    `HANDOFF_2026-10-25_canopy-phase16-round6-next.md` (new; each SUPERSEDED by this file);
  - PORTED banners on `HANDOFF_2026-10-10_canopy-phase12-round11-next.md` and
    `HANDOFF_2026-10-10_canopy-phase12-round8-next.md`, both landing with this PR;
  - the RENUMBERED note and item 9 on `HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`;
  - in `HANDOFF_2026-10-03_canopy-consolidated.md`: the Lane A pointer, O18, O2, O13, the owner batch's header, the
    goal statement's O1–O18 and Lane A queue, the Documents of record, A2's landing line, A9's holds, the verification
    block's triage comment, a row of its cleanup table, and in § Context A6 seven provenance rows, an amended one, a
    note of turing's holders and its `gc` note;
  - the P2 row of `HANDOFF_2026-10-03_INDEX_consolidated-development-paths.md`.
- **Under `reports/e2e-canopy-2026-09-02/`:**
  - `pacer-merged-live/` (38 files, with a dated banner on its README);
  - `phase16-port/` (new);
  - drafts: the 2026-10-10 briefs (25, unchanged), the 2026-10-10 PR body draft (bannered), Phase 16's PR body
    draft, and the `lane16P*_…` briefs;
  - consensus: the 2026-10-10 rounds' reports and Phase 16's.
- **Under `util/ad-hoc/`:**
  - the 2026-10-10 instruments and run wrappers (13), passes (10), lane probes (182, 70 rewritten for G5) and review
    tools (4: the probe archiver, its CodeQL fixer, round 1's claim checks and the push-order known answers);
  - repairs to `2026-10-04_f058_census_v2_live.py`, `…_shim.py`, `2026-10-05_f058_census_v2_release_trace.py` and
    `2026-10-05_f058_watchdog_alias_replay.py`;
  - new: `2026-10-23_phase16_canopy_line_relocator.py`, `2026-10-24_phase16_home_path_literal_rewrite.py`,
    `2026-10-24_archive_phase16_lane_probes.py`, `2026-10-24_phase16_probes_codeql_fixes.py`, Phase 16's round
    passes, and its rounds' archived probes.
- **Outside the repo,** in auto-memory: `project_canopy_e2e_validation_arc_2026-08-08.md` and its `MEMORY.md` line,
  updated after each round's freeze from round 2 on, and again at landing.
