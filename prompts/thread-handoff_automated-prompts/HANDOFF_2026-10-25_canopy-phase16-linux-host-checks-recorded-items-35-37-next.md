# HANDOFF 2026-10-25 — P2 canopy Lane A (the Linux host): Phase 16 records the 2026-10-10 live checks on canopy#731's merge, ported from a ten-round local review that never landed. Next: items 29 and 35 on this host, then 25, 28, 36 and 37

**Written**: 2026-10-25 by the session in juniper-ml worktree `.claude/worktrees/distributed-giggling-clarke` on the
Linux host. The session started in `squishy-jumping-locket` and switched with EnterWorktree. It wrote this at a phase
boundary, before landing its PR.
**Consensus**: the ledger's Phase 16 went through its own consensus rounds (its Consensus record). This file was in
the scope of every round from round 2 on.
**Parent**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md`, authoritative for P2.
Its items 5 and 7, and the owner batch O1–O18, carry over.
**Supersedes**: `HANDOFF_2026-10-10_canopy-phase12-round11-next.md` and
`HANDOFF_2026-10-10_canopy-phase12-round8-next.md`, which both now carry a PORTED banner, and the thirty-three round
handoffs, `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`, `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`,
`HANDOFF_2026-10-26_canopy-phase16-round8-next.md`, `HANDOFF_2026-10-26_canopy-phase16-round10-next.md`,
`HANDOFF_2026-10-26_canopy-phase16-round12-next.md`,
`HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md`,
`HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md`,
`HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md`,
`HANDOFF_2026-10-28_canopy-phase16-round14-frozen-round15-next.md`,
`HANDOFF_2026-10-28_canopy-phase16-round15-frozen-round16-next.md`,
`HANDOFF_2026-10-29_canopy-phase16-round16-frozen-round17-next.md`,
`HANDOFF_2026-10-29_canopy-phase16-round18-frozen-round19-next.md`,
`HANDOFF_2026-10-29_canopy-phase16-round19-frozen-round20-next.md`,
`HANDOFF_2026-10-30_canopy-phase16-round20-reports-in-pass-next.md`,
`HANDOFF_2026-10-30_canopy-phase16-round21-reports-in-pass-next.md`,
`HANDOFF_2026-11-01_canopy-phase16-round22-reports-in-pass-next.md`,
`HANDOFF_2026-11-01_canopy-phase16-round23-reports-in-pass-next.md`,
`HANDOFF_2026-11-03_canopy-phase16-round23-sources-written-build-next.md`,
`HANDOFF_2026-11-03_canopy-phase16-round24-reports-in-pass-next.md`,
`HANDOFF_2026-11-03_canopy-phase16-round24-frozen-round25-next.md`,
`HANDOFF_2026-11-04_canopy-phase16-round25-reports-in-pass-next.md`,
`HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md`,
`HANDOFF_2026-11-04_canopy-phase16-round26-reports-in-pass-next.md`,
`HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md`,
`HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md`,
`HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md`,
`HANDOFF_2026-11-07_canopy-phase16-round29-frozen-round30-next.md`,
`HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md`,
`HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md`,
`HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md`,
`HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md`,
`HANDOFF_2026-11-09_canopy-phase16-round32-reports-in-pass-next.md` and
`HANDOFF_2026-11-09_canopy-phase16-round33-reports-in-pass-next.md`, which each carry a SUPERSEDED banner.
**Runs beside** turing's Lane A chain, which records items 34 and 20 as Phase 17:
`HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`, now carrying a RENUMBERED note.
**Merge approval**: the owner granted it in this session ("merge approval granted", 2026-10-23) for this session's PR,
and again on 2026-10-26, in the session that ran round 10 (`8f251e5a-b99a-4166-a0bc-57ef62ceceed`), for its landing. It
is NOT carried: ask again.

## Goal statement (paste as the new thread's first prompt)

Continue P2 Lane A (the juniper-canopy E2E validation arc) on the Linux host from
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
(juniper-ml). Read it in full, then the parent `HANDOFF_2026-10-03_canopy-consolidated.md`. Run the verification
commands first. Merge approval is not carried: ask before the first merge.

1. If this session's Phase 16 PR has not merged, finish Phase 16's consensus rounds, then land it (Remaining,
   step 1).
2. Do item 29's housekeeping on this host, except the two canopy verify worktrees and their four legs, which item 35
   uses: remove those once its drives on them are done.
3. Run item 35's drives on legs here, restarting each 2026-10-10 leg first as item 29's Legs bullet says,
   F-CANOPY-073's and F-CANOPY-070's harms first (F-CANOPY-070's "What is owed"
   puts the bar harm before item 36's manual correction, and item 36's model-selection correction waits on
   F-CANOPY-073's drive), then the rest of item 35's list. Fix each drive's measure and threshold before its run.
4. Then items 25 (on legs with a backend: the trio's legs `:8052` and `:8053` have had none since its stop of
   2026-10-30, item 35) and 28 (the leg-stop recipe, on a leg serving the merged tree whose feeders answer: a demo
   leg, or one with a stack of its own), 36 (canopy text) and 37 (F-CANOPY-019, with the owner).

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
- **Gate G5, decision D12.** It refused 123 archived probes: 70 of 2026-10-10, six of round 8's, seven of round 9's,
  two of round 11's, one of round 17's lane `o`, two of round 20's, of its lanes `b` and `o`, three of round 22's, two
  of its lane `b` and one of its lane `o`, two of round 23's lane `a`, two of round 25's, of its lanes `a` and `b`,
  two of round 27's, of its lanes `a` and `b`, one of round 29's lane `a`, one of round 31's lane `a`, eight of round
  32's lane `a`, and sixteen of round 33's, fifteen of its lane `a` and one of its lane `b`, which are now rewritten
  to `Path.home()` (one each of rounds 9, 11, 17, 22, 23 and 33, round 22's in its lane `o`, round 23's in its lane
  `a` (`p08`) and round 33's in its lane `a` (`a_reflogs`), and both of round 20's, by hand) by
  `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`. The tool's rewrites are reversible by its
  `--reverse`, and the eight hand edits by their marker lines; each is recorded (round 18, Lane 16P-R18A; rounds 20,
  22, 23, 25, 27, 29, 31, 32 and 33; round 30, Lane 16P-R30A's MAJOR 1 and Lane 16P-R30B's MAJOR 1). Since round 12
  the tool places the import it adds after the module's last top-level import as `ast` finds it (round 12, Lane
  16P-R12A's MAJOR 1; the totals, Lane 16P-R12B's MAJOR 4), and since round 13 it refuses three shapes that would
  leave a probe raising `NameError` (round 13, Lane 16P-R13A), and since round 14 a fourth (round 14, Lane 16P-R14A).
- **Round probes.** Each round's lane probes are archived by `util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py`.
  Their CodeQL alerts are fixed by `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py --round rN`.

**Remaining, in order:**

1. **Land the PR** if it has not merged, once the last round in Phase 16's Consensus record changed no number,
   disposition or owed action (§4 of the consensus procedure); until then run each next round as
   `HANDOFF_2026-10-26_canopy-phase16-round8-next.md`'s steps 1 to 3 describe (blob listings: the archive record's
   latest round's, plus the latest freeze), with that round's number, the latest
   freeze and new `lane16PR<N>*` briefs written from the previous round's. Put every scratch file (the lanes', the
   blob listings, the archive runs') under this worktree's gitignored `tmp/phase16-round<N>/`, never in a session
   scratchpad under `/tmp` (the owner's directive, 2026-10-26); run the CodeQL fixer with `TMPDIR` set to that `tmp/`,
   since it stages its check in `mktemp -d` (`util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py`'s `main()`,
   `:327` at `5c27a3a6`; round 21, Lane 16P-R21B's MINOR 7); and run the gates with the archived
   `util/ad-hoc/2026-10-26_phase16_orchestrator_*.py` helpers, not re-created ones (round 8, Lanes 16P-R8A and
   16P-R8B). Run pre-commit with `SKIP=juniper-check-doc-links`, and the link checker separately with the hook's
   arguments (`.pre-commit-config.yaml:264-284`) and `--exclude tmp`: the hook is given no paths and walks the whole
   tree (`pass_filenames: false`, `:285`; `juniper-doc-tools/juniper_doc_tools/cli.py:91`, `:95`;
   `check_doc_links.py:191`), so the lanes' scratch under `tmp/` fails it (rounds 9 and 10, Lanes 16P-R9A, 16P-R9B and
   16P-R10A). A round that writes its own round handoff gives it a SUPERSEDED banner and names it in this file's
   Supersedes line and Changed list, the PR body draft's Files, and its round's ledger record (rounds 4 and 5 ran from
   `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`, rounds 6 and 7 from
   `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`, round 8 from
   `HANDOFF_2026-10-26_canopy-phase16-round8-next.md`, round 9 from this step, rounds 10 and 11 from
   `HANDOFF_2026-10-26_canopy-phase16-round10-next.md`, and round 12 from
   `HANDOFF_2026-10-26_canopy-phase16-round12-next.md`, its pass from
   `HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md`, round 13 from
   `HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md`, round 14 from
   `HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md`, round 15 from
   `HANDOFF_2026-10-28_canopy-phase16-round14-frozen-round15-next.md`, round 16 from
   `HANDOFF_2026-10-28_canopy-phase16-round15-frozen-round16-next.md`, rounds 17 and 18 from
   `HANDOFF_2026-10-29_canopy-phase16-round16-frozen-round17-next.md`, round 19 from
   `HANDOFF_2026-10-29_canopy-phase16-round18-frozen-round19-next.md`, and round 20 from
   `HANDOFF_2026-10-29_canopy-phase16-round19-frozen-round20-next.md`, its pass from
   `HANDOFF_2026-10-30_canopy-phase16-round20-reports-in-pass-next.md`, and round 21 from that file too, its pass from
   `HANDOFF_2026-10-30_canopy-phase16-round21-reports-in-pass-next.md`, and round 22 from that file too, its pass from
   `HANDOFF_2026-11-01_canopy-phase16-round22-reports-in-pass-next.md`, and round 23 from that file too, its pass from
   `HANDOFF_2026-11-01_canopy-phase16-round23-reports-in-pass-next.md` and
   `HANDOFF_2026-11-03_canopy-phase16-round23-sources-written-build-next.md`, and round 24 from that file too, its
   pass from `HANDOFF_2026-11-03_canopy-phase16-round24-reports-in-pass-next.md`, and round 25 from
   `HANDOFF_2026-11-03_canopy-phase16-round24-frozen-round25-next.md`, its pass from
   `HANDOFF_2026-11-04_canopy-phase16-round25-reports-in-pass-next.md`, and round 26 from
   `HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md`, its pass from
   `HANDOFF_2026-11-04_canopy-phase16-round26-reports-in-pass-next.md`, and round 27 from that file too, its pass from
   `HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md`, and round 28 from that file too, its pass from
   `HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md`, and round 29 from that file too, its pass from
   `HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md`, and round 30 from
   `HANDOFF_2026-11-07_canopy-phase16-round29-frozen-round30-next.md`, its pass from
   `HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md`, and round 31 from
   `HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md`, its pass from
   `HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md`, and round 32 from
   `HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md`, its pass from
   `HANDOFF_2026-11-09_canopy-phase16-round32-reports-in-pass-next.md`, and round 33 from that file too, its pass from
   `HANDOFF_2026-11-09_canopy-phase16-round33-reports-in-pass-next.md`) (rounds 10 and 12, Lanes 16P-R10B and
   16P-R12B).
   - Find it with `gh pr list --repo pcalnon/juniper-ml --head docs/canopy-e2e-phase16 --state all`.
   - **Gate G-TMP.** juniper-ml#2360 (open on 2026-10-26) adds `util/tmp_path_literal_check.py` to pre-commit and to
     the required Pre-commit and Regression Tests jobs: a tracked `.bash`, `.sh`, `.py`, `.yml`, `.yaml`, `.toml`,
     `.service` or `.timer` file under `util/`, `scripts/`, `tests/`, `conf/`, `.claude/` or one of the six sub-package
     directories that `conf/tmp_path_literal_baseline.json` does not list may hold no line with a system
     temp-directory path (its `:100-101`). Its baseline lists none of this branch's files, which at `76d5f2c7` hold 222
     such lines in 84 files under `util/ad-hoc/`, 123 of them in seven of the round passes (Phase 16's rounds 4 to 8
     and the 2026-10-10 passes of rounds 2 and 4; 115 inside their substitution strings, 8 in their docstrings), at
     `0f552d03` 293 in 94 files, 177 in eight (the same and Phase 16's round 9; 168 and 9), and at `6a098df8` 347 in
     107, 217 in nine (206 inside their strings, 10 in their docstrings, 1 in a comment of round 10's pass); each
     round's pass and probes add more, so recount on the final tree. Read its state
     (`gh pr view 2360 --repo pcalnon/juniper-ml --json state,mergedAt,mergeStateStatus,autoMergeRequest` with
     `--jq '{state,mergedAt,mergeStateStatus,am:(.autoMergeRequest|{mergeMethod,enabledAt})}'`, which prints no email
     address; round 18, Lane 16P-R18B; round 19, Lanes 16P-R19A and 16P-R19B) before the push, before each
     `update-branch` and before the merge: `main` is strict, so #2360 merging at any point first makes this PR update
     again. If it has not merged, land first (the owner's order, 2026-10-26, repeated on 2026-10-27 and 2026-10-28:
     #2360 merges last). Its auto-merge (squash) has been armed since 2026-10-27 19:19:55Z, and the owner chose on
     2026-10-27 to leave it armed. It was BEHIND from juniper-ml#2376's merge (2026-10-28 01:21:06Z), and is DIRTY
     since juniper-ml#2381's (03:23:15Z, `c77b7be5`): its head (`96c54b9f`, and since 2026-11-04 01:26:01Z `0b256139`,
     a signed one-line `ci.yml` change outside the conflicted hunks) conflicts with `main` in
     `.github/workflows/ci.yml`, `docs/REFERENCE.md` and, since juniper-ml#2402 merged (2026-11-03 14:42:02Z,
     `ab5eda6d`), `CHANGELOG.md`, where both sides add entries at the same place
     (`git merge-tree --write-tree --name-only <its head> origin/main`, the head from
     `gh pr view 2360 --repo pcalnon/juniper-ml --json headRefOid`, both fetched first, by
     `git fetch origin main pull/2360/head`, since this repository's `origin/main` moves only when something here
     fetches or pulls (as the pulls of 2026-11-04 at 01:21:42Z and 09:16:01Z did) and a head pushed from elsewhere is
     not held here; round 23; the same three at `0b256139` against `0368c3a2`, round 25; the fetch, round 26, Lane
     16P-R26B's MINOR 2; the pulls, round 27, Lane 16P-R27A's NIT 7 and Lane 16P-R27B's NIT 2), and did in `AGENTS.md`
     too until juniper-ml#2391 merged (2026-10-30 10:28:16Z, `2e2a65cc`; it replaced juniper-ml#2389, closed unmerged
     at 10:16:14Z), after which that file merged clean (round 20) until juniper-ml#2516 merged (2026-11-08 01:16:31Z,
     `147263ec`), which took `main`'s suite count to 228, so it conflicts there again (round 30's record). While it is
     DIRTY nothing moves it: `update-branch`, from a session or the owner's PR sweeper, cannot merge a conflicting
     branch, and the auto-merge waits; but the first resolution of its conflicts, by anyone, lets the auto-merge land
     it once its checks pass. So resolve none of its conflicts and run no `update-branch` on it before this PR has
     merged, and if #2360 merges first, follow "If it has merged" below (rounds 12 and 13, Lanes 16P-R12A, 16P-R12B,
     16P-R13A and 16P-R13B). Tell the owner that #2360 must regenerate its baseline
     (`python3 util/tmp_path_literal_check.py --update-baseline`) on a fresh checkout of its head once `main`, with
     these files, has been merged into it (by `update-branch` once it is clean; while it is DIRTY, never by a local
     merge commit, which a session here can only make unsigned, since signing needs the owner's key (round 14, Lane
     16P-R14A), but either by the owner's resolution in GitHub's conflict editor, which commits a merge GitHub signs,
     as `96c54b9f` was at 2026-10-27 19:20:49Z, or by three GitHub-signed commits: `createCommitOnBranch` putting the
     merge base `ff6cc37d`'s text back in the conflicted hunks, `update-branch`, then clean, and
     `createCommitOnBranch` restoring #2360's lines beside `main`'s, each built from the branch's head at its step,
     once both have been fetched and `git merge-tree` of that head and `origin/main` has been run again, so that every
     file it then names is resolved (an open PR that shares a path with #2360 can add a conflicted file by merging
     first, as 23 of the 41 open on 2026-11-04 at 14:27Z could; round 25, Lane 16P-R25A's MINOR 1 and Lane 16P-R25B's
     MINOR 3; round 26, Lane 16P-R26B's MINOR 2); either way `ci.yml` and `docs/REFERENCE.md` keep #2360's two suites
     and `main`'s new ones, `CHANGELOG.md` keeps both sides' entries (round 23), and `AGENTS.md`'s suite count adds
     #2360's two to `main`'s (228 at `c77b7be5`, 229 at `2e2a65cc`, 230 at `147263ec`, 234 at `7bc9d3e2` and still at
     `05f534b4`; read `main`'s figure from its own `AGENTS.md`, "the full ordered list of N", after the last fetch,
     never from `ci.yml`'s `python3 -m unittest` lines, which number two more, a `-k RealEngine` run in the Security
     Scan job and the macOS host-tooling loop, both re-running suites the list already counts; round 31, Lane
     16P-R31A's MAJOR 1 and Lane 16P-R31B's MAJOR 1; the two lines, round 32, Lane 16P-R32B's NIT 4; the job, round
     33, Lane 16P-R33B's NIT 4), set so even where `AGENTS.md` merges clean: from juniper-ml#2391 to juniper-ml#2516
     `main`'s count was 227, the figure #2360's head already gives, so `AGENTS.md` did not conflict and its clean
     merge kept 227 where 229 was right, and no test reads the count (round 20, Lane 16P-R20B's MINOR 5; `main`'s 228
     at #2516's `147263ec`, round 30's record, and 232 at juniper-ml#2517's `7bc9d3e2`, merged 2026-11-08 01:49:41Z,
     and still at `05f534b4`, round 31's record); a head between those commits leaves two suites unwired, which
     `tests/test_ci_test_wiring_drift.py` fails, so the armed auto-merge cannot land it) (round 13, Lane 16P-R13B),
     never in a worktree still at an older head; else its whole-scope step and baseline test
     (`tests/test_tmp_path_literal_check.py:503-506`) fail on them. Push that baseline last, as a signed commit of its
     own, after everything else #2360 still owes: its figures in the convention doc's §4.6 ("314 files and 452 lines;
     289 … 260 …"), in `docs/REFERENCE.md`'s G-TMP entry (the same figures, `:3905` at `96c54b9f`) and in its
     CHANGELOG entry ("314 files, 452 lines"), each read from that regeneration (its
     `baseline: wrote … (N files, M literal lines, …)` line gives the files and lines, never the check's `summary:`
     line, whose files are the whole scope's; the `util/ad-hoc/` and dated counts are the keys of the written
     `conf/tmp_path_literal_baseline.json`'s `files` map under `util/ad-hoc/`, and those of them whose path begins
     `util/ad-hoc/YYYY-MM-DD_`, files in dated subdirectories included, while a regeneration that changes nothing
     prints `baseline: … is current` instead, `:201`; round 16, Lane 16P-R16B; round 17, Lanes 16P-R17A and 16P-R17B),
     and the CHANGELOG's "(227 suites)" made `main`'s count plus #2360's two (228 while `main` ran 226, 229 while it
     ran 227 from `2e2a65cc`, 230 while it ran 228 from `147263ec`, 234 at `7bc9d3e2` and still at `05f534b4`
     (`main`'s 232), the figure read as for `AGENTS.md` above; round 17, Lane 16P-R17B; round 20; round 30's record;
     round 31, Lane 16P-R31A's MAJOR 1 and Lane 16P-R31B's MAJOR 1; the tense, round 32, Lane 16P-R32B's NIT 4); and
     its `AGENTS.md` **Last Updated** set to that day's UTC date (the AGENTS.md Date Check, not a required check,
     fails without it) (round 15, Lane 16P-R15B). #2360's auto-merge (squash, armed since 2026-10-27 19:19:55Z) lands
     the first head whose required checks pass: once this PR is on `main`, every head before the regenerated baseline
     fails G-TMP on this PR's files, and the first one carrying it passes and merges at once, so nothing pushed after
     it reaches #2360. If `main` moves before the baseline lands, bring #2360 up to date and run the regeneration
     again before pushing it, with the figures, and the suite count in `AGENTS.md` and the CHANGELOG, again if they
     changed (round 15, Lane 16P-R15B; the suite count, round 31, Lane 16P-R31B's MAJOR 1). Its squash message is the
     body stored when it was armed: the messages of its six commits then (the repository squashes with
     `COMMIT_MESSAGES`), `edb1d0fe`'s "G-TMP whole scope PASS (2656 files, 452 lines)" among them. Once the
     regeneration has given the new figures, and before pushing them, the **Last Updated** and the baseline in quick
     succession, ask the owner whether to re-arm it with the new figures; if so, disable it and enable it again with
     that body given explicitly (`gh pr merge 2360 --disable-auto`, then `gh pr merge 2360` again with
     `--auto --squash --body-file <file>`, each with `--repo pcalnon/juniper-ml`; by GraphQL,
     `enablePullRequestAutoMerge` needs the PR's node id as `pullRequestId` (its `id`, read by `gh pr view 2360` with
     `--json id` and the same `--repo`) and `mergeMethod: SQUASH`, since it defaults to MERGE, with `commitBody` and
     with no `commitHeadline`; an `expectedHeadOid` is optional and is checked only when the arm is made, so the
     pushes after the re-arm cannot drop it (`util/safe_merge.py:69-72`, `:707-716`); round 16, Lane 16P-R16B; round
     18, Lanes 16P-R18A and 16P-R18B; round 19, Lane 16P-R19B). The body is given explicitly because an arm given no
     body stores the commits' messages again, `edb1d0fe`'s stale line among them, and once the baseline's head passes,
     the stored body is the one that lands (rounds 14 and 15, Lanes 16P-R14B and 16P-R15B). Then read the request back
     without printing an email address: its `mergeMethod` and `commitHeadline` (by `gh pr view 2360` with
     `--json autoMergeRequest`, the same `--repo` and `--jq '.autoMergeRequest|{mergeMethod,commitHeadline}'`) for
     `SQUASH` and the PR's title with `(#2360)`, and its `commitBody`, whose commit messages carry `Co-Authored-By`
     addresses, only into a file under the juniper-ml primary checkout's `tmp/` (by the same command with
     `--jq '.autoMergeRequest.commitBody'`), compared with the body file by a command that prints only whether the two
     match, trailing whitespace aside (`diff -q -Z` is not one: on this host's GNU diffutils 3.12 it passes a missing
     final newline but counts two or more trailing blanks (spaces, tabs or both) on a line of the first file named as
     a difference, though not a single one, nor any on a line of the second; round 20, Lane 16P-R20B's NIT 4; round
     21, Lane 16P-R21B's MINOR 2; round 22, Lane 16P-R22B's NIT 4), since `gh pr merge --help` does not say that
     `--body-file` is stored with an auto-merge (round 17, Lane 16P-R17B; the filter, round 18, Lanes 16P-R18A and
     16P-R18B, and round 19, Lanes 16P-R19A and 16P-R19B). If `main` moves after a re-arm and the figures change, ask
     the owner again before the baseline is pushed (round 16, Lane 16P-R16A; placed after the re-arm in round 17, Lane
     16P-R17B). #2360 keeps the canopy E2E drivers' `/tmp/juniper-e2e` defaults on purpose: its convention doc's §10
     ("They operate the LIVE stack … Move them with the next relaunch of the stack") and its PR body, which leaves
     their documented defaults in `docs/REFERENCE.md` and the cheat sheet with them. So add none of them to #2360,
     `util/ad-hoc/e2e_seg17_topology_driver.py:122` and `util/ad-hoc/e2e_w3_params_driver.py:45` among them, whose
     defaults `docs/REFERENCE.md` gives (`:2148`, `:2268-2269` at `9b1f4db7`), before the owner has ruled where they
     point, by the menu below, which since the trio's stop of 2026-10-30 the owner can answer with no relaunch, and
     then only as that ruling says (round 16, Lane 16P-R16B; round 21, Lane 16P-R21B's MAJOR 2). Of 34 `util/ad-hoc/`
     scripts at `c77b7be5` that default a path under it, seven of them only when `TMPDIR` is unset, 14 are #2360's
     undated `e2e_*` drivers, 11 default a run directory and 23 a results file, log or screenshot directory; #2360
     rewrites one, the leg launcher, which then no longer defaults there, and leaves the other 33 within its baseline
     (round 15, Lanes 16P-R15A and 16P-R15B). Since the trio's stop of 2026-10-30 no stack runs where these defaults
     point (`:8051`, `/tmp/juniper-e2e`), though the four legs still log in that directory and
     `e2e_f037_ab_premerge_leg.bash` defaults to the `:8052` leg (`:27`, `:32`; round 21, Lane 16P-R21B's NIT 10), and
     a relaunch under O13 would put it in `e2e-trio-2026-09-22`, which no such default names. So every driver run,
     against a leg or a relaunched trio, names on its command the canopy it drives (`JUNIPER_E2E_CANOPY_URL`,
     `e2e_w3_params_driver.py:44`) and that canopy's own log, never the stopped trio's
     `/tmp/juniper-e2e/logs/juniper-canopy.log` (a 2026-10-10 leg's is `/tmp/juniper-e2e/canopy-<port>.log`, a
     restarted leg's `canopy-<port>.log` in its guard directory; `JUNIPER_E2E_CANOPY_LOG` for
     `e2e_w3_params_driver.py:45` and for the drivers that read it through w3: `e2e_p1wave_redrive.py` at `:85`, and
     `e2e_seg13_modals_driver.py`, `e2e_seg14_snapshots_driver.py` and `e2e_w6_dataset_driver.py` through its
     `log_size` and `log_since`, `:50-51`, `:61-62`, `:45-46`; round 18, Lane 16P-R18B; round 20, Lane 16P-R20B's
     MAJOR 3), for `e2e_p1wave_redrive.py` the cascor that canopy reads (`JUNIPER_E2E_CASCOR_URL`, `:84`, which `:742`
     queries; round 21, Lane 16P-R21B's MINOR 6), for `e2e_f039_await_cascade.bash` the cascor it polls (its first
     argument, else the stopped trio's `:8202`, `:30`), for `e2e_poll_status.py` the status URL it polls (its `--url`,
     else the stopped trio's `:8051`, `:70`), for `e2e_seg16_dataset_driver.py`'s demo-badge step a demo canopy, never
     the `:8053` its docstring names (`:568`), a service-mode leg (round 22, Lane 16P-R22B's NIT 6), for the `report`
     of `e2e_m16_glow_instrument.py`, `e2e_f039_rebuild_instrument.py` and `e2e_f039_topoprobe_instrument.py` the log
     of the canopy it reports on (`--log`, else the stopped trio's `/tmp/juniper-e2e/logs/juniper-canopy.log`, whose
     ten days a read restarts, the canopy primary's `logs/system.log`, which the trio's canopy wrote until its stop,
     and the absent `/tmp/juniper-e2e/juniper-canopy-ab.log`, `:261`, `:200`, `:300`; round 23, Lane 16P-R23B's MINOR
     6), and its outputs, outside `/tmp` and outside both guard directories: `JUNIPER_E2E_RUN_DIR` for
     `e2e_seg17_topology_driver.py` and `e2e_p1wave_redrive.py`, which write under it whatever their results variable
     says (`:761`, `:1009`, `:1974`; `:88`, `:642`), `--out` for the three `e2e_f039_*` probes,
     `JUNIPER_E2E_SHOTS_DIR` for `e2e_f027_redrive.py`, and for `e2e_p1wave_redrive.py`,
     `e2e_seg17_topology_driver.py` and `e2e_f037_render_census.py`, which save their screenshots through its `shot`
     (`:61`, `:232-236`; p1wave's `:80`, seg17's `:119`; the census runs seg17's `topodiag`, which takes one at
     seg17's `:886`, with the census's own environment, `:49-50`, `:58-64`; round 19, Lane 16P-R19B), and each dated
     probe's own `*_RESULTS` (round 17, Lane 16P-R17B), with `TMPDIR` an existing directory it can write, outside
     `/tmp` and `/var/tmp`, of at most 75 characters (item 29), which `e2e_f037_render_census.py`'s temporary
     directory follows (`:229`; round 18, Lane 16P-R18B; round 19, Lane 16P-R19B); never run `e2e_p1wave_redrive.py`
     with `f008` among its `--step` names (`:1064` takes a comma-separated list) while the trio or a leg is up,
     whichever canopy it drives: its `f008` step (`:647`) runs `e2e_canopy_leg_restart.bash`, which kills the canopy
     listening on `JUNIPER_E2E_CANOPY_PORT`, the trio's `:8051` unless that is set, whatever `JUNIPER_E2E_CANOPY_URL`
     names (`:36`, `:50-70`; its two checks, the pid's owner and `main.py` in its command line, pass for the trio's
     canopy and all four legs), starts canopy again from the canopy primary's `src/` in service mode (`:40-42`, `:96`,
     `:101`), and writes the new pid and log under `JUNIPER_E2E_RUN_DIR` (`:38`, `:110-111`); and never run the
     `apply` or the `revert` of `e2e_m16_glow_instrument.py`, `e2e_f039_rebuild_instrument.py` or
     `e2e_f039_topoprobe_instrument.py` on the canopy primary or a leg's worktree (the latter two rewrite
     `network_visualizer.py` and `dashboard_manager.py` there, `:58`, `:118-122`; `:71`, `:196-202`): m16, unless
     `--checkout` names another checkout, rewrites `src/frontend/components/network_visualizer.py` in the canopy
     primary (`:55`, `:260`), keeps the original in that checkout's git directory (`:106`, `:124`), and its probe is
     read only from a canopy restarted on that source (`:128`), and each `revert` writes the same file too, moving the
     backup over it or stripping the probe by pattern (m16's `:132-147`, rebuild's `:126-141`, topoprobe's `:207-227`)
     (rounds 13 to 18, Lanes 16P-R13B, 16P-R14A, 16P-R14B, 16P-R15B, 16P-R16B, 16P-R17B, 16P-R18A and 16P-R18B; round
     19, Lane 16P-R19B); and never run `e2e_f039_relaunch_canopy.bash` while the trio or a leg is up, and when neither
     is, only with `RUN_DIR` naming a directory of its own, outside `/tmp` and both guard directories: whatever
     `RUN_DIR` names, it starts a canopy from `CANOPY_SRC_DIR`, by default the canopy primary's `src/` (`:30`, `:36`,
     `:76`), which the trio's canopy ran from until the trio's stop of 2026-10-30, opening that checkout's
     `logs/system.log` (canopy's `src/main.py:118` and `src/logger/logger.py:253-257` at `7fb3a159`), on `:8051`
     against `:8202` and `:8101`, free since the stop, so that a later `--up` of the trio takes its health answer for
     its own (`util/isolated_stack.bash:231-244`), unless `JUNIPER_E2E_CANOPY_PORT`, `JUNIPER_E2E_CASCOR_PORT` and
     `JUNIPER_E2E_DATA_PORT` name others (`:39-41`, `:85-89`), and while another canopy holds its port that canopy
     answers its first health check (`:102-116`); it reads its run directory from `RUN_DIR`, default
     `/tmp/juniper-e2e`, not `JUNIPER_E2E_RUN_DIR` (`:37`), stops the pid in `${RUN_DIR}/juniper-canopy.pid`
     (`:60-73`), checks no port, and starts canopy with `>` into `${RUN_DIR}/logs/juniper-canopy.log` (`:38`, `:93`),
     writing its pid to `${RUN_DIR}/juniper-canopy.pid` (`:99`); under its default that log is the stopped trio's
     canopy log, left in `/tmp` after its copy (round 18, Lane 16P-R18B; round 19, Lanes 16P-R19A and 16P-R19B; round
     20, Lane 16P-R20B's MINOR 1). A relaunch under O13 would also be the one at which #2360 owes the 14 undated
     drivers' move: its §10 and its PR body's follow-up 2 ("move their defaults to the fixed run dir when the live
     stack is next relaunched", the juniper-ml primary checkout's `tmp/juniper-e2e`), a directory O13's relaunch does
     not use. The owner had the trio stopped on 2026-10-30 instead (the parent's O13), so no live stack runs where the
     defaults point (the legs aside, above) and §10's reason for keeping them no longer holds: the owner can rule now,
     and the options below that name O13's relaunch apply if one is made (round 20, Lane 16P-R20B's MINOR 3). So the
     owner rules, with O13, where they default: `e2e-trio-2026-09-22`, only with item 29's guard-directory rule and
     this step's outputs rule rewritten to match, since, once the trio is relaunched there, a bare
     `e2e_f039_relaunch_canopy.bash` stops the trio's canopy by its guard (`:37`, `:60-73`; round 21, Lane 16P-R21B's
     NIT 11), `e2e_canopy_leg_restart.bash`, `e2e_cascor_leg_restart.bash` and `e2e_cascor_leg_supervise.bash` write
     the trio's pid names there (`:111`, `:51`, `:98`), and `e2e_p1wave_redrive.py` and `e2e_seg17_topology_driver.py`
     their outputs (`:87-89`, `:122-123`); the fixed run dir, as #2360's follow-up 2 says, with the trio relaunched in
     `e2e-trio-2026-09-22` as O13 says, the defaults then pointing away from the live stack (the cost #2360's §10
     names) and each run against it naming the trio's log and its outputs on its command, as above; the fixed run dir,
     with the trio relaunched there instead, as #2360's §4.4 and §10 intend, once #2360 has merged, whose reaper
     protects that directory in a run that leaves `JUNIPER_E2E_RUN_DIR` unset or names it, and in one whose `TMPDIR`
     is that primary's `tmp/` (its `:110-115` and `:180-186` at `96c54b9f`), or before then with its new pids also
     written as guards under the experiment root (until #2360 merges, the reaper protects that directory only in a run
     whose `JUNIPER_E2E_RUN_DIR` names it or, with that unset, whose `TMPDIR` is that `tmp/`,
     `util/reap_pytest_orphans.bash:88-89`; round 19, Lane 16P-R19B; round 20, Lanes 16P-R20A and 16P-R20B), its old
     guards gone (the 2026-10-30 `--down` removed them) and item 29, O13 and this step's outputs rule rewritten to
     match; no default, each driver refusing to run until every path it defaults is named; or the old default kept,
     against the 2026-10-26 rule, with each run naming its own. The ruling is recorded in #2360's follow-up 2 while it
     is open, and in a follow-up issue once it has merged (round 15, Lane 16P-R15B; round 16, Lane 16P-R16B; round 17,
     Lane 16P-R17B; round 18, Lane 16P-R18B). If it has merged, this PR's checks fail after `update-branch`: never
     append the allow pragma inside a pass's strings (the pass would no longer replay, and the ledger would carry the
     comment); ask the owner whether to list these files in the baseline or to rewrite their literals reversibly as
     G5's were, and record the choice in Phase 16's Consensus record. To list them, push and `update-branch` without
     the baseline (it is absent at `f694a450`, so a copy pushed first is an add/add conflict with `main`'s), then run
     `--update-baseline` on a checkout of the PR's head, check that its diff only adds this branch's files (it may
     also lower entries for files `main` has cleaned, which is harmless), push that one file as a further signed
     commit, and add it to the PR body's Files. Never run it in this worktree, whose other files are `f694a450`'s: it
     would raise ten files #2360 cleaned back to their old counts, write 20 for `tests/test_claude_agent_guard.py` (23
     on `main`) and drop #2360's three `util/ad-hoc/2026-10-26_*` entries, which then fail after `update-branch`
     (rounds 9 and 10, Lanes 16P-R9B, 16P-R10A and 16P-R10B).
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
       if it says to rebase, its `--base` is wrong: pass `f694a450`'s full sha, and never rebase; read the REST budget
       first (`gh api rate_limit --jq '.resources.core|{remaining,reset}'`, 5,000 calls an hour for the account,
       shared by every session): the run makes one REST call to start, six for each group and two for each path, which
       it reads back after its group and again in its last step (`:142-151`), 4,359 at `36ef1019` (2,008 paths in 57
       groups), more with each round's files, and a refused call stops it (its `_out` raises, `:53`), so start with
       that many remaining, else after the `reset`, and if it needs more than 5,000, expect it to stop at the limit
       and resume as below (round 33, Lane 16P-R33B's MINOR 3); the ledger's group is one `createCommitOnBranch` call
       carrying the whole file base64-encoded, 1,581,537 bytes at `36ef1019` (2,108,716 encoded; it grows with each
       round's record, and `git cat-file -s` of the ledger at `HEAD` gives it; round 33, Lane 16P-R33B's NIT 3), more
       than the ledger has been on `main`, Phase 15's 1,126,985 bytes, which juniper-ml#2303 took in one call
       (`8bed2b44`), so only the call shows whether it fits; if the script stops at any group, after its five attempts
       there (`:121`) or at the rate limit, never run it again, since it refuses a branch not at `--base`
       (`:108-110`): read the branch's head
       (`gh api repos/pcalnon/juniper-ml/branches/docs/canopy-e2e-phase16 --jq .commit.sha`), push that group and each
       later one, the ledger alone and last, by
       `python3 util/push_signed_commit.py --repo juniper-ml --branch docs/canopy-e2e-phase16` with
       `--expected-head <that full sha>`, one `--add` of this worktree's file to its own repository path for each of
       the group's paths (the script's `--dry-run` lists each group's), and
       `--message "<subject>, signed upload N/N -- <the group>"`, each pinned to the head before it, re-reading the
       head before any retry; then compare the branch head's tree with `HEAD`'s
       (`gh api repos/pcalnon/juniper-ml/git/commits/<head> --jq .tree.sha` against `git rev-parse 'HEAD^{tree}'`, one
       call where `:142-151` makes one for each path; equal trees mean every path matches, blob and mode), and only if
       they differ, compare path by path as `:142-151` does; if no call takes the ledger, ask the owner before any
       other route (round 32, Lane 16P-R32B's MINOR 3; any group, the budget and the tree, round 33, Lane 16P-R33B's
       MINOR 3);
     - open the PR with a copy of `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md` as its body (the
       draft itself lands with the branch), its `**Consensus**` line filled from Phase 16's Consensus record, its
       counts re-checked against the triage and `git diff --name-only f694a450 HEAD`, and its attribution lines the
       landing session's:
       `gh pr create --repo pcalnon/juniper-ml --base main --head docs/canopy-e2e-phase16 --title "<title>" --body-file <that copy>`;
     - message turing's Phase 17 session with the PR number, by SendMessage to the name `ListAgents` shows for it
       (`canopy` on 2026-10-26; its last known address is `bridge:session_011j1znxy4Jepp12tWeSU5VT`),
       and with what `main`'s copies do not yet say: Phase 17 lands only after this PR merges, its ledger, parent and
       INDEX built from `origin/main` after that merge (h1021's RENUMBERED note); h1021's item 9 now removes
       `sequential-coalescing-boot` with `git worktree remove` alone, only after copying any work-arc file in its
       ignored `tmp/` or `logs/` to a non-temporary directory, and keeps its branch until O2, and removes the trees
       `…/trees/juniper-canopy-item34`, `-f065`, `-f069` and `-f028` only after copying each one's `logs/` to a
       non-temporary directory, unless Phase 17's evidence already holds what it needs; the owner's 2026-10-26 `tmp/`
       rulings (retention, and counting scripts that exclude `tmp/` or search only it) are in the Linux host's
       `Juniper/AGENTS.md`, which turing cannot see, and in §1 of juniper-ml#2360's
       `notes/JUNIPER_2026-10-26_JUNIPER-ECOSYSTEM_REPO-TMP-DIRECTORY-CONVENTION.md`, which it can read on GitHub
       (round 12, Lanes 16P-R12A and 16P-R12B); the parent's
       A2 now forbids rebasing a branch whose freezes the ledger cites; and A6 now records the branches and the four
       turing-side refs, `provenance/canopy-e2e-phase12-freezes` to `-phase15-freezes`, that turing reported holding
       Phases 12 to 15's freezes: ask it to keep them until O2. Ask for an acknowledgement: an unanswered send is not
       agreement;
     - bring the PR up to date with `main`:
       `gh api -X PUT repos/pcalnon/juniper-ml/pulls/N/update-branch -f expected_head_sha=<head>`.
   - Then run `python3 util/wait_for_checks.py --pr N`. If Regression Tests fail only in
     `tests/test_duplicati_scheduled_backup.py`, on "… is tmpfs (RAM-backed)", juniper-ml#2376's fix to that fixture
     (`efab1e08`, 2026-10-28) no longer holds: a run of this PR tests its head merged into `main`'s tip, which holds
     the fix (`ci.yml` runs `push` only on `main` and `develop`, and no checkout sets `ref:`), so read `main`'s latest
     CI/CD Pipeline run, tell the owner, and change neither the test nor the script here (rounds 12 and 13, Lanes
     16P-R12A, 16P-R12B and 16P-R13A). List the unresolved review threads, since a CodeQL thread
     blocks the merge
     (`gh api graphql -f query='query{repository(owner:"pcalnon",name:"juniper-ml"){pullRequest(number:N){reviewThreads(first:100){nodes{isResolved path}}}}}' --jq '[.data.repository.pullRequest.reviewThreads.nodes[]|select(.isResolved|not)]'`);
     and check `auto_merge` (`gh pr view N` with `--json autoMergeRequest`, the same `--repo` and
     `--jq '.autoMergeRequest|{mergeMethod,enabledAt}'`, which prints no email address; round 19, Lane 16P-R19B).
   - Ask the owner, then run `python3 util/safe_merge.py --pr N --execute` and read its `MERGED` line.
   - **Then message turing's Phase 17 session** again, the same way (it asked for the open and the merge). Send the
     PR number, the merge sha, the highest item (37), the triage line, this file's name, O18, and that h1021's
     RENUMBERED note and item 9 and the parent's A2 are now on `main`. Then update the auto-memory arc entry and its
     `MEMORY.md` line.
2. **Item 29**, on this host, by the commands below, never through a cleanup procedure (for canopy's worktrees, the parent's A9). Look before
   removing anything.
   - **canopy:** the verify worktrees `juniper-canopy--verify--pacer-731-merged--20261010-0600--25c5c887` and
     `juniper-canopy--control--pre-731-main--20261010-0600--4f69524b`, once item 35's drives on their legs are done
     and the legs are stopped (the legs serve from their `src/`). Both are detached; their `logs/` is gitignored and holds the legs'
     own canopy logs since 2026-10-10 (`src/logs` links to `../logs`, which canopy's `.gitignore:14` ignores): `git
     worktree remove` deletes it, so copy it to a non-temporary directory first (where and how: the parent's A9; the
     ledger's own rule, its `:2638-2639`; rounds 10 and 12, Lanes 16P-R10B and 16P-R12B). Remove each with
     `git -C "$HOME/Development/python/Juniper/juniper-canopy" worktree remove <path>` alone, never through the
     procedure: its Step 3 fetches in canopy, and its Phase 7 ("always") pulls the canopy primary, the trio canopy's
     source until its stop of 2026-10-30, and a restart's (`:8051` ran from `juniper-canopy/src`), which is O13's to
     pull; a fetch or pull can also start `git gc --auto` while canopy's five reflog-only commits have no hold (O2)
     (round 7, Lane 16P-R7B).
   - **juniper-ml:** the worktree `agile-napping-popcorn`, once its staged copies are confirmed to be what #2196
     merged and any work-arc file in its ignored `tmp/` or `logs/` is copied to a non-temporary directory (where and
     how: the parent's A9; the owner's ruling of 2026-10-26) (round 11, Lane 16P-R11B), with
     `git worktree remove --force` (without it the command refuses the staged tree; it also deletes the untracked and
     ignored files, hence the copy of its ignored `tmp/` and `logs/` first, after a check that no other untracked
     file holds work an arc still needs (round 13, Lane 16P-R13B); the tree is not locked, so one `--force` suffices)
     (round 12, Lanes 16P-R12A and 16P-R12B), from the main checkout by a session started there, or by the owner (its
     branch's tip, `0174c3dd`, is an ancestor of `f694a450`, so deleting the branch loses no commit).
   - **Branch:** the local branch `docs/canopy-e2e-phase12`. Delete it with `git branch -D` once it is checked equal
     to `provenance/canopy-e2e-phase12-local-2026-10-10` (`1c38266a`), never through the procedure, whose Step 2
     would push it. Keep every `provenance/*` ref (A6 lists three on this host).
   - **This worktree,** after the merge, and only once each file under its gitignored `tmp/` (from round 8 on: each
     round's lane scratch, `blobs/`, archive-run, pre-commit, link-check, pass-diff and path-list outputs, and the
     orchestrator's own scratch, which the rounds' records, briefs and archived probes cite or read, the archiver
     copying `.py` probes only; and the `/tmp` directive's `ceiling-test/`, `tmp-rule-2360/` and
     `tmp-rulings-2026-10-26/`, which juniper-ml#2360 and its ten sibling PRs, open on 2026-10-26, used: the ten
     merged by 2026-10-28 01:32Z, and #2360 still uses them; rounds 11 and 12, Lanes 16P-R11B, 16P-R12A and 16P-R12B)
     is no longer used by this or any other work arc and no longer
     needed for documentation or reference, and has been archived in a non-temporary directory where needed: archiving
     the `.py` probes alone does not meet it (the owner's ruling of 2026-10-26; `git worktree remove` deletes ignored
     files) (round 10, Lanes 16P-R10A and 16P-R10B). Then remove it with `git worktree remove` alone, run from the main
     checkout by a session
     started there, or by the owner: a session isolated in this worktree cannot. Keep its branch
     `docs/canopy-e2e-phase16`:
     its local freeze commits (`3050eaec`, `486e05ba` and each later round's) are on no remote, Phase 16's Consensus
     record cites them, and each round's pass replays from them. Do not run the procedure's Step 10 or
     `util/worktree_cleanup.bash` on it. Deleting it, or moving it under a `provenance/` ref, waits on O2: the
     parent's § Context A6 lists it beside the local-only commits of Phases 6 to 15.
   - **Legs.** The four legs `:8052`, `:8053`, `:8058` and `:8059` were still up on 2026-10-26, but their pid files
     are gone: `/tmp` is aged at 10 days (`/usr/lib/tmpfiles.d/tmp.conf`), and they were written on 2026-10-10. So the
     launcher's default `down <port>` prints "no pid file … nothing to stop" and exits 0 with the leg serving. Since
     2026-10-26 19:26:55Z, after round 7's freeze (`33d3605e`), each listener's pid is in a guard file under the
     experiment root, `~/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.pid` (`:8052` 2902773,
     `:8053` 2913427, `:8058` 2913613, `:8059` 2913899), written only after `readlink /proc/<pid>/cwd` was the leg's
     verify worktree's `src/` (`:8052` and `:8058` the merge's, `…verify--pacer-731-merged--20261010-0600--25c5c887`;
     `:8053` and `:8059` the parent's, `…control--pre-731-main--20261010-0600--4f69524b`) and its interpreter the
     launch's. Before item 35 uses a leg, and again before stopping or restarting it, check that
     `ss -ltnpH 'sport = :<port>'` still shows the file's pid. A file there never ages, and every reaper run whose
     `JUNIPER_EXP_RUN_ROOT` names that root, or is unset with `HOME` set, reads it; one under `/tmp/juniper-e2e` aged
     out, was read only by a run whose run directory resolved there, and is deleted by a stack `--down` whose run
     directory is `/tmp/juniper-e2e` (`util/isolated_stack.bash:608`; round 13, Lane 16P-R13B). The legs still log to
     `/tmp/juniper-e2e/canopy-<port>.log` (the launcher's `:64`), which the owner's directive of 2026-10-26 forbids.
     Restart a leg before item 35 uses it, serving its worktree, with the commands below run from a juniper-ml
     checkout's root: first `test -e /tmp/juniper-e2e/canopy-<port>.log`, and if it fails (the demo legs' logs can go
     from 2026-11-11, below), once its guard's pid is the one `ss -ltnpH` shows, the `/proc/<pid>/fd/1` copy below, in
     place of the copy after the `down` (round 24, Lane 16P-R24B's MINOR 3; round 25, Lane 16P-R25B's NIT 4); then its
     `down` with
     `CANOPY_VERIFY_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10 bash util/ad-hoc/2026-09-04_canopy_verify_instance.bash down <port>`,
     which kills by that pid, never by port, and deletes the guard file (`:136-154`; an `up` exits 0 as "already up"
     while the guard's pid lives, `:67-70`, and an `up` elsewhere takes the old leg's health answer for its own,
     `:122-127`); then, if that `test -e` passed (round 25, Lane 16P-R25A's NIT 4), copy its 2026-10-10 stdout log,
     `/tmp/juniper-e2e/canopy-<port>.log`, which the `down` leaves in place and `/tmp` ages out, to
     `$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.2026-10-10-stdout.log` (for `:8058` and
     `:8059`, whose 2026-11-01 copies hold that name, `canopy-<port>.2026-10-10-to-<its stop date>-stdout.log`, never
     over them; round 23, Lane 16P-R23B's MAJOR 1) or the juniper-ml primary checkout's `tmp/` (`git worktree remove`
     deletes a worktree's; round 14, Lane 16P-R14B), never as `canopy-<port>.log` in the run directory, which the `up`
     truncates (`:64`, `:113`), and check it with `cmp -s <source> <copy>`, as A9 checks its copies by content (rounds
     12 and 13, Lanes 16P-R12A, 16P-R12B and 16P-R13B); then, with `TMPDIR` an existing directory it can write,
     outside `/tmp` and `/var/tmp`, of at most 75 characters (item 29's ledger text gives why), its `up` in the same
     run directory with the 2026-10-10 launch's recorded settings and no others
     (`reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md:21-26`):
     `CANOPY_VERIFY_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10 bash util/ad-hoc/2026-09-04_canopy_verify_instance.bash up <worktree>/src <port>`,
     adding for `:8058` and `:8059` only `CANOPY_VERIFY_DEMO_MODE=1 JUNIPER_CANOPY_CASCOR_SERVICE_URL=http://127.0.0.1:9 JUNIPER_CANOPY_JUNIPER_DATA_URL=http://127.0.0.1:9`
     (otherwise the trio's backends, `:77-78`, `:97`, which have had no listener since the trio's stop of 2026-10-30,
     so a restarted `:8052` or `:8053` serves with no cascor and no data: item 35). Pass the port: without it the
     launcher uses 8052 (`:58`) and exits 0 as "already up" (`:67-70`). Set neither `JUNIPER_CANOPY_GIT_SHA` nor
     `JUNIPER_CANOPY_BUILD_DATE`, which it stamps only when unset or empty (`:108-109`; round 30, Lane 16P-R30B's NIT
     2), and never use `util/ad-hoc/restart_leg_preserving_env.py`, which replays the old environment, those two
     included, and writes no pid file. The `up`'s pid file is the leg's guard from then on (`:114`); check it against
     `ss -ltnpH`. Beside it the `up` writes `canopy-<port>.sha` (named at `:110`, written at `:115`), which the reaper
     ignores, reading only `*.pid` (its `:103`) (round 14, Lane 16P-R14B; round 15, Lanes 16P-R15A and 16P-R15B). A
     demo leg starts its simulated training at launch (`:92-96`): unless the drive needs it, stop it with
     `curl -s --max-time 10 -X POST http://127.0.0.1:<port>/api/train/stop`, as the 2026-10-10 wrappers did
     (`util/ad-hoc/2026-10-10_pacer_demo_training_census_pair.bash:59`, `:65`; the README's `:111-113`); it answers
     `{"status": "stopped"}`, or 409 when the stop is refused (canopy's `src/main.py:3794-3812` at `25c5c887`), and,
     sent without `X-API-Key` as above, succeeds only while the leg has no API key configured
     (`src/security.py:589-591`) (round 12, Lane 16P-R12B). A restarted leg is a new process (item 35). Stopping a leg
     only once its drives are done keeps its log under `/tmp` while they run, which needs the owner's leave (O13 asks
     it). The copy is owed at each leg's last stop too, and for the two demo legs, whose logs were last written on
     2026-10-27 (`:8058` at 12:33:36Z, `:8059` at 13:53:01Z), it was made early, on 2026-11-01 at 18:10:24Z, to
     `canopy-<port>.2026-10-10-stdout.log` in their guard directory, each checked with `cmp -s` (round 21), since
     `systemd-tmpfiles-clean` deletes a file under `/tmp` ten days after it was last read, written or changed
     (`tmpfiles.d(5)`: its age-by defaults to all of a file's times; `/tmp` is mounted `strictatime`), here its last
     write, even while a leg holds it open (`/usr/lib/tmpfiles.d/tmp.conf`), so either could have gone from
     2026-11-06, and the copy's own read restarted the ten days, to 2026-11-11; keep both copies, which lie outside
     any repository's `tmp/`, as the trio-stop copies are kept, their records being the ledger's item 29, its round-21
     to round-24 records, this bullet, this file's Changed list, the round handoffs from round 22's on and the banners
     of the six round handoffs that owed them, and any other record that names them
     (`git grep -l -e 2026-10-10-stdout -e 2026-10-10-to-` finds them; round 25, Lane 16P-R25B's NIT 2), besides Phase
     16's verbatim reports, briefs, passes and archived scripts (round 24, both lanes' MINOR 1), and keep every later
     copy of a leg's log made into that directory likewise; the copy still owed at each demo leg's last stop, its
     restart's included, goes to `canopy-<port>.2026-10-10-to-<its stop date>-stdout.log` beside the 2026-11-01 copy,
     never over it (round 22, Lane 16P-R22B's NIT 3; round 23, Lane 16P-R23B's MAJOR 1); a service leg's log, written
     continuously, is copied after its `down`, and a later `up` truncates a restarted leg's own log, so read that
     leg's start before its `down`, from its `/v1/health` `build_date`, which the `up` stamps in UTC (`:109`), or,
     once it no longer answers, from the mtime of its `canopy-<port>.sha`, read in UTC
     (`date -u -r <file> +%Y-%m-%dT%H%M%SZ`; `ls` and `stat` print local time), which the `up` writes just after the
     launch (`:115`), as a rule within a second after `build_date`, though the launcher bounds neither that gap nor
     `build_date` itself, which `:109` takes from `JUNIPER_CANOPY_BUILD_DATE` when that is inherited non-empty, and
     the `down` leaves (`:154`), since the guard goes with the `down` and `ps -o lstart=` prints local time unless
     `TZ=UTC` is set, and a second before `build_date` for each 2026-10-10 leg; and copy its log out after its `down`
     and before the next `up`, to `canopy-<port>.<that start, as YYYY-MM-DDTHHMMSSZ>-stdout.log` beside the 2026-10-10
     copy, never over it or another copy there (round 24, Lane 16P-R24B's MINOR 2; round 25, Lane 16P-R25B's MINOR 1;
     round 26, Lane 16P-R26B's NIT 5; round 27, Lane 16P-R27B's NIT 1; round 28, Lane 16P-R28B's NIT 8; round 29, Lane
     16P-R29B's NIT 8), and check it with `cmp -s`; a restarted leg logs in its guard directory, which nothing ages
     (the launcher's `:53`, `:64`). If a 2026-10-10 leg's `/tmp` log is gone by its last stop, copy
     `/proc/<pid>/fd/1`, the launcher's redirect (`:113`), before its `down`, as the data service's, to the name its
     log's copy would take (for a demo leg, `canopy-<port>.2026-10-10-to-<its stop date>-stdout.log`; round 23, Lane
     16P-R23B's MAJOR 1), and check it with `cmp -s /proc/<pid>/fd/1 <copy>` before the `down`, since the link goes
     with the process; that copy cannot hold the leg's shutdown output (round 13, Lane 16P-R13B; round 14, Lane
     16P-R14B; round 15, Lane 16P-R15B). After a stop, check `ss -ltnH` (rounds 4 to 11, Lanes 16P-R4B, 16P-R5A,
     16P-R5B, 16P-R7B, 16P-R8A, 16P-R8B, 16P-R9A, 16P-R9B, 16P-R10A, 16P-R10B, 16P-R11A and 16P-R11B).
   - **Never touch the trio** (`:8051`, `:8101`, `:8202`), nor start a server on its ports, as any script that
     defaults a server to one of them would (`git grep -n -w -E '8051|8101|8202' -- util/` finds them among its
     matches): `util/ad-hoc/e2e_cascor_leg_restart.bash`, `e2e_cascor_leg_supervise.bash` and
     `2026-09-08_cascor_leg_swap.bash up` start a cascor on `:8202` by default (`:22-25`, `:61-64`, `:71`), as
     `2026-09-08_relay_repair_sequence.bash` does through the last (`:53-54`), `e2e_canopy_leg_restart.bash` and
     `e2e_f039_relaunch_canopy.bash` a canopy on `:8051` (`:36`, `:39`), and `util/isolated_stack.bash --up` all three
     (`:94-96`), as `e2e_p1wave_redrive.py`'s `f008` step (`:647`) does a canopy on `:8051` through
     `e2e_canopy_leg_restart.bash`; the service legs' cascor and data URLs point at the trio's `:8202` and `:8101`
     (round 24, Lane 16P-R24B's NIT 9; round 25, Lane 16P-R25B's MINOR 2; round 26, Lane 16P-R26B's NIT 1; the cite's
     place, round 27, Lane 16P-R27A's NIT 2).
   - **The trio's pid files are gone too.** `util/isolated_stack.bash` wrote
     `/tmp/juniper-e2e/juniper-{data,cascor,canopy}.pid` (`:380`, `:412`, `:522` at `f694a450`) when it launched the trio
     on 2026-09-22, and `/tmp`'s age removed them with the legs'. Its cascor (`:8202`), started as `uvicorn` in
     `JuniperCascor1` and reparented to `systemd --user`, matches `util/reap_pytest_orphans.bash`'s candidate filter
     (`:161`) and held neither protection key, so a run of the reaper would have killed it until its guard was
     written (round 5, Lane 16P-R5B). From 2026-10-26 19:26:55Z guard files held its three listeners' pids,
     `~/.local/state/juniper-experiments/e2e-trio-2026-09-22/juniper-{data,cascor,canopy}.pid` (2856834, 2857489 and
     2858037), and the reaper's dry run protected the cascor (round 8, Lanes 16P-R8A and 16P-R8B), until the owner's
     stop on 2026-10-30, whose `--down` removed them (the parent's O13; round 20, Lane 16P-R20B's MAJOR 2).
   - **Nothing may reap unless each live server's guard holds its current pid.** Unguarded, the four legs are
     reapable on the same terms as the trio's cascor: each runs `JuniperCanopy1`'s python (the launcher's `:113`),
     which the filter matches, under `systemd --user` with no pid file of its own. A guard is a pid file under the
     experiment root, `~/.local/state/juniper-experiments/<dir>/` (the reaper's `:88`), as `util/soak_run_probe.py`
     writes for its probes: every reaper run whose `JUNIPER_EXP_RUN_ROOT` names that root, or is unset with `HOME`
     set, reads it, and nothing ages it. A file under `/tmp/juniper-e2e` protects, at `f694a450`, only a run whose run
     directory resolves there (`:89`; juniper-ml#2360, open, makes every run read it), and only until ten days after it
     was last read or written, and the owner's directive of 2026-10-26 forbids writing one. Since 2026-10-26 19:26:55Z
     each leg is guarded, and the cascor was until the trio's stop on 2026-10-30 (the two bullets above), which meets
     the rule's end. Before any run of the reaper or of its callers, check, in the environment the run will have (its
     roots come from `JUNIPER_EXP_RUN_ROOT`, `HOME`, `JUNIPER_E2E_RUN_DIR` and `TMPDIR`, `:88-89`, and its dry run
     prints none), each guard against `ss -ltnpH`, and that `--dry-run` prints PROTECT for every Juniper server then
     up whose command line the filter matches (`:161`): each leg, each of item 35's processes that it matches, and a
     restarted trio's cascor (one started as a bare `python`, as the stack starts its data service and canopy,
     `util/isolated_stack.bash:379`, `:521`, is no candidate and prints nothing), and WOULD REAP for none of them. A
     caller that reaps more than once runs one pass per invocation, with the check before each:
     `util/ad-hoc/2026-08-10_ea_finish_cells.bash` reaps before every cell in one unattended loop (`:50-52`) and takes
     its cells as arguments (`:35-36`); its usage line sends the output to `/tmp/ea_finish.log` (`:16`), so send it
     under a repository's `tmp/` instead (rounds 10 and 11, Lanes 16P-R10A, 16P-R10B and 16P-R11B). Its callers are
     the service-smoke and ui-test-author skills' teardowns (`.claude/skills/service-smoke/SKILL.md:155-158`,
     `.claude/skills/ui-test-author/SKILL.md:100`) and `util/ad-hoc/2026-08-10_ea_finish_cells.bash:52`. While the
     trio or a leg is up, run nothing that kills by pattern or by port, which no guard stops:
     `util/kill_all_pythons.bash` (the two skills' last resort), `util/juniper_worker_kill.bash`,
     `util/isolated_stack.bash --down` on its default ports (`:599-602`), `util/isolated_stack.bash --up` on its
     default ports (it pre-checks no port, or only `:8211` under `--with-recurrence`, `:556-560`, and a failed
     bring-up runs `--down`, `:572-576`), `util/ad-hoc/e2e_f037_ab_premerge_leg.bash down` (`fuser -k` on `:8052` by
     default, `:27`, `:84`) and `util/ad-hoc/e2e_canopy_leg_restart.bash` (it stops the `:8051` listener by default,
     `:36`, `:50-70`, and `util/ad-hoc/e2e_p1wave_redrive.py`'s `f008` step runs it, alone or in a `--step` list,
     `:647`, `:1064`; rounds 17 and 18, Lanes 16P-R17B, 16P-R18A and 16P-R18B); and point no other stack tool's run
     directory at a guard directory (the owner's `--down` and `--up` of the trio below, and a leg's `down` and `up`
     with `CANOPY_VERIFY_RUN_DIR` set to `e2e-legs-2026-10-10` as the Legs bullet gives, are the two exceptions;
     rounds 13 and 14, Lanes 16P-R13A, 16P-R13B and 16P-R14B), where `util/ad-hoc/2026-09-08_cascor_leg_swap.bash` and
     `util/ad-hoc/e2e_f039_relaunch_canopy.bash` kill the pid they find; and never run the latter while the trio or a
     leg is up, and when neither is, only with `RUN_DIR` naming a directory of its own, outside `/tmp` and both guard
     directories: it ignores `JUNIPER_E2E_RUN_DIR` (`:37`), under its default it truncates
     `/tmp/juniper-e2e/logs/juniper-canopy.log` (`:93`), the stopped trio's canopy log, copied on 2026-10-30 (below),
     and whatever `RUN_DIR` names, it starts a canopy from `CANOPY_SRC_DIR`, by default the canopy primary's `src/`,
     on the trio's ports, free since its stop, unless others are named (`:36`, `:39-41`, `:76`), so it would hold the
     one a relaunch needs (round 18, Lane 16P-R18B; round 19, Lane 16P-R19B; round 20, Lane 16P-R20B's MINOR 1). Guard
     every process item 35 starts the same way before any reaper run. The trio's restart is the owner's (O13), and so
     is the stop of a restarted trio, each with its two pid stops below (a listener `ss -ltnpH` still shows on a held
     port after `--down`, and one of the three old pids or cascor's two noted children still alive a minute after it;
     round 17, Lanes 16P-R17A and 16P-R17B), and only by `util/isolated_stack.bash --down` and `--up` on its default
     ports, the recurrence port aside, whose port kills reach only the stack's four ports, the trio's 8051, 8202 and
     8101 and its optional recurrence leg's port, 8211 unless `JUNIPER_E2E_RECURRENCE_PORT` names another (round 14,
     Lane 16P-R14B), where `--down` signals only a pid `ss -ltnpH` shows, so one of the owner's own, and leaves a
     root-owned listener such as juniper-deploy's docker-proxy, whose pid `ss` does not show (`:213-224`, `:531-542`,
     `:596-602`): check `ss -ltnpH` for `:8211` first (`:556-557`), and if it shows a pid, set
     `JUNIPER_E2E_RECURRENCE_PORT` to a port `ss -ltnH` shows free (`:105`) on both commands. Run them from the
     juniper-ml primary checkout, whatever branch it stands on, once the `util/isolated_stack.bash` that `bash` will
     run there, its working file and not its HEAD's blob, is checked equal to `f694a450`'s, whose lines this step
     cites (in that checkout `git diff --quiet f694a450 -- util/isolated_stack.bash`, exit 0; from a worktree-isolated
     session, which may not run git there, `git show f694a450:util/isolated_stack.bash` into its own `tmp/` and
     `cmp -s` of that copy with the checkout's file), and, if `--up` is given `--with-recurrence`, its
     `util/recurrence_env_preflight.bash` the same way (`:112`, `:322-323`) (round 31, Lane 16P-R31B's MINOR 1; the
     method, round 32, Lane 16P-R32B's MINOR 2), with `TMPDIR` an existing directory it can write, outside `/tmp` and
     `/var/tmp`, of at most 75 characters (O13; item 29's ledger text gives why), and with
     `JUNIPER_E2E_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-trio-2026-09-22`, the trio's own guard directory,
     never `e2e-legs-2026-10-10`, each set on the command itself and never exported, since
     `util/ad-hoc/2026-09-08_cascor_leg_swap.bash` reads the same variable and kills the pid in its
     `juniper-cascor.pid` (`:41`, `:43`, `:54-60`) (round 13, Lanes 16P-R13A and 16P-R13B): `--down` kills by
     port first (`:599-602`), then deletes `data/`, the data
     venv and `*.pid` there (`:607-608`), retiring the trio's three guards, and `--up` builds a new data venv there,
     starts the data service in it with an empty store and writes the new pids under the same names (`:361-380`,
     `:412`, `:522`), so the guards follow the trio (from a worktree under `.claude/worktrees/` the stack takes the
     wrong ecosystem root, `:79-88`, finds no juniper-data, `:368`, and a failed `--up` leaves the trio down,
     `:572-576`); run `--up` only once `ss -ltnH` shows 8051, 8202 and 8101 free, since `--down` signals without
     waiting (`:538`) and `--up` checks no port and takes any listener's health answer for its own (`:231-244`,
     `:556-560`); `--down` also deletes the canopy primary's `src/snapshots/snapshot_*.h5` (`:623`) (round 12, Lanes
     16P-R12A and 16P-R12B); if a port stays held after `--down`, stop that listener's pid from `ss -ltnpH`, never
     by pattern; before the `--down`, copy the data service's log, deleted from `/tmp` while it serves, from its
     `/proc/<pid>/fd` link, and after it, once the three old pids and cascor's two children (its multiprocessing
     resource tracker and forkserver, which hold `juniper-cascor.log` open and listen on no port; note their pids
     before the `--down`, 2904570 and 2904571 on 2026-10-29) have exited, which `--down` does not wait for (`:538`;
     stop one still alive a minute after it, a wait this text sets and the stack does not, by its noted pid, never by
     pattern; round 16, Lane 16P-R16B), and no `/proc/*/fd` link this user can read names either log (round 15, Lane
     16P-R15B), the trio's own logs, `/tmp/juniper-e2e/logs/juniper-cascor.log` and `juniper-canopy.log` (537 MB and
     10.8 MB on 2026-10-28), which `--down` leaves for `/tmp` to age out (`:604-608`), into the trio's guard
     directory, or the juniper-ml primary checkout's `tmp/`, under dated names such as
     `juniper-cascor.2026-09-22-stdout.log`, never into its `logs/`, whose files each `--up` truncates (`:379`,
     `:411`, `:521`), checking each with `cmp -s`; a copy made while any of them lives can miss its shutdown output
     and still pass `cmp -s` (round 13, Lane 16P-R13B; round 14, Lane 16P-R14B); never by `util/kill_all_pythons.bash`
     (`sudo kill -9` on every `python`, `:4`, the legs among them) or `util/ad-hoc/e2e_f037_ab_premerge_leg.bash down`
     (it kills the `:8052` leg) (rounds 5 to 11, Lanes 16P-R5B, 16P-R6A, 16P-R6B, 16P-R7A, 16P-R7B, 16P-R8A, 16P-R8B,
     16P-R9B, 16P-R10A, 16P-R10B and 16P-R11B). The owner's stop of 2026-10-30 was made so at 08:25:52Z, with `:8211`
     free and every old pid gone by 08:26:12Z, so neither pid stop was needed; its data log was read through
     `/proc/2856834/fd/1` before it, and its cascor and canopy logs copied after it and checked with `cmp`, all three
     to the juniper-ml primary checkout's `tmp/2026-10-30-trio-stop/`, with a `MANIFEST.tsv` of their sizes and
     sha256: keep them under the owner's retention ruling of 2026-10-26: until they are no longer needed, no work arc
     uses them, the arc that made them included, they are no longer needed for documentation or reference (the
     parent's O13 names the records that cite them), and, where they need archiving, they have been archived in an
     appropriate non-temporary directory (the parent's O13; round 20, Lanes 16P-R20A and 16P-R20B; round 21, Lane
     16P-R21B's MAJOR 1; round 22, Lane 16P-R22B's MINOR 1).
   - **The trio's data service has aged out too.** It ran from `/tmp/juniper-e2e/.venv-data` until it stopped with the
     trio on 2026-10-30 (`util/isolated_stack.bash:116`, `:361-380`); on 2026-10-26 that venv held no file, its `bin/`
     gone with the rest, and `logs/juniper-data.log` was gone; the stack's comment (`:355-360`) records an earlier
     venv emptied the same way on 2026-09-22. So a third-party module the service had not yet imported could not load,
     nor could anything that re-ran its interpreter; by the stack's editable install (`:86`, `:368`), a `juniper_data`
     module would load from the juniper-data checkout as it is now. An `up` whose run directory is `/tmp/juniper-e2e`
     deletes the venv (`:361-363`); since 2026-10-26 a session started on this host has its repository's `tmp/` as
     `TMPDIR` (a SessionStart hook), so in it the stack's default run directory (`:115`) is no longer
     `/tmp/juniper-e2e`. The service-mode legs `:8052` and `:8053` read its service, and since the stop they have no
     data service and no cascor (the demo legs `:8058` and `:8059` read `:9`; round 20, Lane 16P-R20B's MAJOR 2): item
     35 says what a drive does about it (rounds 6 to 8, Lanes 16P-R6B, 16P-R7B and 16P-R8A).
3. **Item 35** (the ledger's Phase 16 has its full text).
   - **Legs.** Run on legs serving the merge or canopy `main` (0.9.0 or later), every leg on dash 4.x.
   - **The two commits.** For a comparison, use the merge and its parent (the four 2026-10-10 legs' worktrees; a
     restarted leg is a new process, item 29), or `main` and a pre-#731 tree, every leg on dash 4.x: any tree before
     canopy#760 has a floor that admits dash 3.x, which is inert
     (F-CANOPY-069). The service-mode legs `:8052` and `:8053` read the trio's cascor `:8202` and data `:8101`, which
     have had no listener since the owner's stop of 2026-10-30 (the parent's O13): they serve with neither, logging
     each refused reconnect to `:8202`, a restart by item 29's recipe points them at the same ports (the launcher's
     `:77-78`), and none of their drives now compares with 2026-10-10. Fix before each run whether the drive needs
     cascor or juniper-data. If it does, run it on legs started for it from the same worktrees against a stack of
     their own, both commits' legs against the same one, since a running leg's backend URLs are fixed at launch, each
     leg's `up` naming that stack's cascor and data in `JUNIPER_CANOPY_CASCOR_SERVICE_URL` and
     `JUNIPER_CANOPY_JUNIPER_DATA_URL` (the launcher's `:77-78` default them to the trio's `:8202` and `:8101`; round
     21, Lane 16P-R21B's MINOR 6), and that stack started with `JUNIPER_E2E_CASCOR_WS_EXTRA_ORIGINS` naming each leg's
     origin, `http://127.0.0.1:<port>`, the one a leg presents unless `JUNIPER_CANOPY_CASCOR_WS_ORIGIN` names another
     (the launcher's `:90`): that stack's cascor admits only its own canopy's origin and the ones that variable names
     (`util/isolated_stack.bash:60-66`, `:128`), and refuses any other leg's control stream, retried at 1, 2, 5 and 10
     s and then every 30 s (F-E2E-008); such a leg's hot parameters then skip that stream and land through cascor's
     REST `PATCH` instead, and, while its relay is up, its stream-health badge reads `degraded` (canopy's
     `src/backend/cascor_service_adapter.py:239`, `:1003-1033`, `:1365-1373` and `:1817-1820` at `25c5c887`, the same
     file at its parent `4f69524b`), so no drive listed here depends on it, though a real Apply takes the stream only
     where it is admitted, and not for a stream that connects or reconnects while that cascor blocks `127.0.0.1`, the
     address of every leg and of its stack's own canopy, as it does for 300 s once it has refused ten of that
     address's control handshakes within 60 s, which two refused legs' retries do in their first minute (cascor's
     `src/api/websocket/control_stream.py:149-163`, checked only before a stream is accepted, `:142` and `:376`,
     against a cooldown each process holds, `:106-107`; `control_security.py:95` and `:140-143`; and
     `src/api/settings.py:641-643`; all at `d042de23`). A stack already started without a leg's origin, a relaunched
     trio among them, admits that leg's stream only after a restart, or, for a leg started for item 35 against a stack
     of its own (item 29's restart takes no other setting, and the trio's `:8202` is read-only to every leg), if its
     `up` sets `JUNIPER_CANOPY_CASCOR_WS_ORIGIN` to that stack's canopy origin, `http://127.0.0.1:<its canopy port>`,
     as the launcher's comment says (`:79-89`) (round 22, Lane 16P-R22B's MINOR 2; round 23, Lane 16P-R23B's MINOR 1;
     round 24, Lane 16P-R24B's NITs 1 to 3; round 25, Lane 16P-R25B's NIT 1). If the trio is relaunched, make on
     `:8052` or `:8053` each request the drive will make first, and none that creates a dataset: a request that
     answers proves only the modules it loaded, and a relaunched data service writes a created dataset into its store
     under its run directory (`util/isolated_stack.bash:378`), a write the parent's § Context A4 forbids a leg (round
     20, Lane 16P-R20B's MAJOR 3). Start every new leg or service with its run directory under the experiment root,
     never under `/tmp` (the owner's directive, 2026-10-26), and with `TMPDIR` an existing directory it can write,
     outside `/tmp` and `/var/tmp`, of at most 75 characters (item 29; a cascor's forkserver and a data venv's builds
     follow it) (rounds 7, 8 and 10, Lanes 16P-R7B, 16P-R8A, 16P-R8B and 16P-R10B).
   - **What to drive:**
     - F-CANOPY-073: at least 5 selections per commit, on a page under the old 1 s tick and on a slower one;
     - F-CANOPY-070's bar and interaction harms;
     - F-CANOPY-072's refill of the store and the traces;
     - a stale stream or full view, with the census;
     - a page above the stale bound;
     - cascor training, on a cascor of its own, never the trio's `:8202` (`util/isolated_stack.bash` defaults to the
       trio's ports: use a wrapper that refuses its defaults, the parent's § Context A1, and sets `JUNIPER_E2E_RUN_DIR`
       to a fixed directory of its own under the experiment root, where its pid files guard it from the reaper, never
       `e2e-trio-2026-09-22` or `e2e-legs-2026-10-10`, whose pid files its `--down` would delete (`:608`), with ports
       clear of the trio's and the legs', and with `TMPDIR` an existing directory it can write, outside `/tmp` and
       `/var/tmp`, of at most 75 characters (item 29); it also starts its own data service and canopy; A1's example,
       `util/ad-hoc/2026-09-23_a_n2_stack.bash`, runs under a `/tmp` scratchpad, `:42`, `:49-50`, so not as it stands);
     - F-CANOPY-071's cadence: the window view during training, and the manual's 5 s Slow Updates;
     - dash 4.4.1 and the 0.9.0 wheel itself installed with its lock, each in a venv of its own, never
       `JuniperCanopy1`, which the four 2026-10-10 legs serve from; and a second browser.
4. **Items 25 and 28**, on the legs the goal statement's step 4 names: item 25 on legs with a backend (`:8052` and
   `:8053` have had none since the trio's stop of 2026-10-30; item 35), item 28 on a leg serving the merged tree whose
   feeders answer (`:8058`, the merge's demo leg, or one with a stack of its own; round 21, Lane 16P-R21B's MINOR 6).
   - Item 25's triggers are fired from the page.
   - Item 28's leg-stop recipe: stop a leg 10 s with a page open, and time the first applied answer.
5. **Item 36:** canopy's text, in the next canopy release. That covers the "5-10 s" claims, the manual's cadences, the
   status dot and the contract, and canopy#731's account of the selection path if item 35 bears it out.
6. **Item 37 and O18, the owner's.**
   - F-CANOPY-070: item 3's reach of F-CANOPY-004's contract first, then ACCEPT, or a faster recovery.
   - F-CANOPY-019, by the source at `afed03f0`: the dialog shows one dataset and Confirm applies the staged one,
     even after §5.6.1 point 4's swap, and an edit silently drops the staged dataset. canopy#776 (2026-10-27) has
     since made an untouched Confirm after the swap re-stage the dataset shown on canopy `main`, which meets point
     4's premise but drops the staged dataset with no word of it, as an edit does (item 37; rounds 13 and 14, Lanes
     16P-R13B and 16P-R14B). A fix leaves point 4's ruling standing; an acceptance re-opens
     point 4's question, "does model-primary-by-clearing bind this site too?".
7. **O13's narrowing in the consolidated plan, its arc's: done on 2026-11-06.** The owner's answer of 2026-11-06 at
   09:40:25Z keeps who pulls the canopy primary open and asks that the plan's next version narrow its O13 wording to
   the four primaries. That version, v1.15.12 (juniper-ml#2467), merged at 12:54:35Z without the narrowing. As the
   owner chose at 13:17:53Z, the session that wrote round 28's pass sent the answer by SendMessage at 13:18:10Z to the
   plan's arc, session `recurrence-equities-0-8-1-published-owner-rulings-recorded-ml-floor-next`
   (`61859b4a-13c4-4a05-a074-9e8f8e659d96`). That session acknowledged at 13:18:49Z that v1.15.13 would narrow the
   plan's `:614`, `:828` and `:1076` (at `87181fed`) to cascor, data, data-client and recurrence, said that who may
   pull the canopy primary stays open under O13, and cited the answer; v1.15.13, juniper-ml#2498, opened at 14:08:12Z,
   merged at 14:34:19Z (`2fa15d25`) with those three places narrowed (`:615`, `:836` and `:1085` there) and the canopy
   primary kept open. The branch changes nothing in the plan, and nothing in this step remains (the parent's O13;
   round 28, Lane 16P-R28B's MAJOR 1 and Lane 16P-R28A's MINOR 2; round 29, Lane 16P-R29B's MAJOR 1).
8. Then the parent's items 5 and 7, and the owner batch.

**Key context and traps:**

- **The shell guard in a worktree-isolated session.** Its judgement varies by form: it has refused some compound git
  commands (others ran), git inside `python -c` or
  `$(…)`, heredocs that mention git (even inside a JSON key), and `sed`/`awk`/`xargs` driven by variables. Write plain
  git output to files, then use Python. Pass many file arguments through `python3 -c "…subprocess.run([...])"` (no git
  in it).
- **Subagent transcripts** land in `<session>/subagents/` beside the session's own transcript, under the project slug
  that transcript records in, which need not be the worktree's: round 20's `eec35eb6-c787-41e9-8d9d-aaa9d6d0d351`,
  which ran in this worktree, records under the primary's
  (`~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/`), and round 21's
  `916ad374-16e5-4bfe-9f20-2d68681d1e8a` under this worktree's; find one with
  `find ~/.claude/projects -maxdepth 2 -name '<session>*'` (round 21, Lane 16P-R21A's MINOR 3).
- **Gate G5.** `util/home_path_literal_check.py` runs in pre-commit and in CI. An archived probe that hard-codes the
  home directory fails it. Rewrite it with the rewrite script; do not raise the baseline.
- **Gate G-TMP** (juniper-ml#2360, open on 2026-10-26): see Remaining step 1.
- **Line citations.** juniper-ml's are `f694a450`'s, which this branch leaves unchanged; juniper-ml#2360 moves the
  reaper's, the stack's and the leg launcher's (the ledger's Phase 16, "Who, and from what"; round 10, Lane 16P-R10B).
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
ss -ltnpH | grep -E ':(8051|8052|8053|8058|8059|8101|8202) '   # each leg's pid; the trio's ports free since its stop
grep -H . ~/.local/state/juniper-experiments/e2e-trio-2026-09-22/*.pid ~/.local/state/juniper-experiments/e2e-legs-2026-10-10/*.pid   # 4 guards, each its leg's listener (the trio's glob matches nothing since its stop on 2026-10-30)
git -C /home/pcalnon/Development/python/Juniper/juniper-canopy worktree list | grep -E 'pacer-731-merged|pre-731-main'
```

## Git state

- **juniper-ml.** Branch `docs/canopy-e2e-phase16`, cut from `main` `f694a450`, with local unsigned freeze commits for
  each round, never pushed. At landing it is pushed through the API as GitHub-signed commits to a remote branch of the
  same name created at its base, `f694a450`, and the PR is then brought up to date with `main` server-side. The
  juniper-ml primary checkout, from which step 2 runs the trio's `--down` and `--up`, stood at round 31's re-read
  (2026-11-08 14:46:58Z) on the branch `feat/article-draft_backup-fix-notes`, at `c6bdfd16`, the head of
  juniper-ml#2520, merged at 14:39:09Z (round 31's record; round 31, Lane 16P-R31B's MINOR 1), then on `main` from
  2026-11-09 09:46:15Z, pulled to `4bae7520` at 09:46:20Z (round 32's record), and from 10:40:25Z on the branch
  `feat/wrote-quick-ad-hoc-pid-attribute-search`, at `b9d74619` from 10:43:45Z, a signed commit adding only
  `util/ad-hoc/get_process_pid_groups.bash`, where it stood at round 33's first re-read, 14:06:32Z (round 33, Lane
  16P-R33B's MINOR 4 and Lane 16P-R33A's NIT 17), and on `main` again from 14:19:28Z, pulled to `a03680c8` at
  14:19:32Z, where it stood at round 33's final re-read, 15:08:53Z (round 33, the orchestrator's); each commit it
  stood on holds `f694a450`'s `util/isolated_stack.bash` by blob id, `7b1496cb`, its working file not read (the
  working file, round 32, Lane 16P-R32B's MINOR 2).
- **Local branches.** `provenance/canopy-e2e-phase12-local-2026-10-10` and `docs/canopy-e2e-phase12` (both at
  `1c38266a`), and, since 2026-10-25 (round 4), `provenance/canopy-e2e-phase10-freezes` (`b2375a51`) and
  `provenance/canopy-e2e-phase11-freezes` (`da08f639`), which hold Phases 10 and 11's freezes (the parent's
  § Context A6).
- **juniper-canopy.** `main` was `afed03f0` at the port, `da08414f` (canopy#764, gitleaks only) from 2026-10-25
  22:35Z, `3f0fb949` from 2026-10-27 22:58:55Z, six commits later, canopy#776 (the restart dialog, item 37) among
  them, `86e831f8` from 2026-10-28 20:56:50Z, after three dependency bumps (canopy#767, #765 and #770: its workflows,
  a CI floor and one lock pin), `7fb3a159` from 2026-10-29 19:41:23Z (canopy#766, a `setup-python` bump in seven
  workflows), these last four touching nothing under `src/`, and `18a49c85` from 23:41:18Z, two commits later
  (canopy#779 and canopy#780: CI, the CHANGELOG, `util/memory_budget_check.py` and two tests under `src/tests/`), as
  read at round 17's pass; the canopy primary, the trio canopy's source until the trio's stop, was at `da08414f` from
  2026-10-26 22:25:04Z and at `7fb3a159` from 2026-10-29 20:48:20Z, and the cascor and data primaries at `e8e8bf4d`
  and `95ce8190` from 20:48:58Z and 20:49:35Z, each a `pull origin: Fast-forward` in its reflog, made while the trio
  ran and before round 16's freeze, with no actor recorded (juniper-ml#2386 records the cascor one); the trio's canopy
  and cascor served the modules they imported on 2026-09-22 (`9bffaba1`, `05c13d5`; the ledger's Phase 7) until the
  owner had the trio stopped on 2026-10-30 at 08:25:52Z (the parent's O13), and a restart under O13 would load the
  pulled code. All three primaries were pulled again at 2026-10-30 18:18:33–34Z, after the stop, with no actor
  recorded: canopy to `18a49c85` (CI, the CHANGELOG, `util/memory_budget_check.py` and two tests under `src/tests/`),
  cascor to `d042de23` and data to `95163c47` (CI, documentation, tests and tools: nothing in cascor's `src/` outside
  `src/tests/`, nothing in `juniper_data/` outside its tests); all three again on 2026-11-06, among nine primaries
  pulled from 13:20:47Z to 13:21:41Z with no actor recorded: canopy to `af650373`, eleven commits, canopy#788 among
  them (closing issue canopy#778; round 29, Lane 16P-R29A's MINOR 1 and Lane 16P-R29B's MINOR 1), which changes four
  modules under `src/` outside `src/tests/`, and cascor to `f3dfee8c` and data to `28078558` (CI, documentation,
  configuration, lock files and tools, two of cascor's files under `src/tests/`: nothing in cascor's `src/` outside
  `src/tests/`, nothing in `juniper_data/`; round 28's record; round 29, Lane 16P-R29A's MINOR 2 and Lane 16P-R29B's
  MINOR 2); canopy and data again on 2026-11-08, among four primaries pulled from 08:30:54Z to 08:33:30Z with no actor
  recorded: canopy to `63a2f3d7` (canopy#797 and canopy#802, 17 files, five of them under `src/`, all in `src/tests/`)
  and data to `4f04fc8d` (juniper-data#519 and #518, 16 files, nothing in `juniper_data/` outside its tests; round
  31's record; round 31, Lane 16P-R31A's MAJOR 2 and Lane 16P-R31B's MINOR 1); all three again on 2026-11-09, after
  round 32's freeze, with no actor recorded: canopy alone at 10:37:12Z to `b4b01904` (juniper-canopy#806), and cascor
  and data among three from 10:44:06Z to 10:44:11Z, recurrence's first, to `7640d420` (juniper-cascor#748) and
  `272ff615` (juniper-data#525), each its `CHANGELOG.md` and lock files only, the observability 0.4.2 and service-core
  0.7.2 pins (round 33, Lane 16P-R33A's MAJOR 1 and Lane 16P-R33B's MAJOR 1); any later pull of cascor's, data's,
  data-client's or recurrence's primary follows the owner's ruling of 2026-11-01 in the parent's O13, guarded session
  pulls, and who pulls the canopy primary stays O13's (rounds 13, 14, 16 and 17, Lanes 16P-R13B, 16P-R14A, 16P-R14B,
  16P-R16A, 16P-R16B, 16P-R17A and 16P-R17B; round 20, Lanes 16P-R20A and 16P-R20B; round 25, Lane 16P-R25B's MAJOR
  1). The two 2026-10-10 verify worktrees remain.

## Changed by this session

- **The ledger,** `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`:
  - Phase 16;
  - the headers of F-CANOPY-016 and F-CANOPY-019;
  - a dated paragraph in F-CANOPY-025;
  - Status 2026-10-23 bullets in F-CANOPY-055, -058 and -068;
  - F-CANOPY-067's cadence parenthesis;
  - a dated note under Phase 12's heading.
- **Handoffs in `prompts/thread-handoff_automated-prompts/`:**
  - this file (new), and the round handoffs `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`,
    `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`, `HANDOFF_2026-10-26_canopy-phase16-round8-next.md`,
    `HANDOFF_2026-10-26_canopy-phase16-round10-next.md`, `HANDOFF_2026-10-26_canopy-phase16-round12-next.md`,
    `HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md`,
    `HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md`,
    `HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md`,
    `HANDOFF_2026-10-28_canopy-phase16-round14-frozen-round15-next.md`,
    `HANDOFF_2026-10-28_canopy-phase16-round15-frozen-round16-next.md`,
    `HANDOFF_2026-10-29_canopy-phase16-round16-frozen-round17-next.md`,
    `HANDOFF_2026-10-29_canopy-phase16-round18-frozen-round19-next.md`,
    `HANDOFF_2026-10-29_canopy-phase16-round19-frozen-round20-next.md`,
    `HANDOFF_2026-10-30_canopy-phase16-round20-reports-in-pass-next.md`,
    `HANDOFF_2026-10-30_canopy-phase16-round21-reports-in-pass-next.md`,
    `HANDOFF_2026-11-01_canopy-phase16-round22-reports-in-pass-next.md`,
    `HANDOFF_2026-11-01_canopy-phase16-round23-reports-in-pass-next.md`,
    `HANDOFF_2026-11-03_canopy-phase16-round23-sources-written-build-next.md`,
    `HANDOFF_2026-11-03_canopy-phase16-round24-reports-in-pass-next.md`,
    `HANDOFF_2026-11-03_canopy-phase16-round24-frozen-round25-next.md`,
    `HANDOFF_2026-11-04_canopy-phase16-round25-reports-in-pass-next.md`,
    `HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md`,
    `HANDOFF_2026-11-04_canopy-phase16-round26-reports-in-pass-next.md`,
    `HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md`,
    `HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md`,
    `HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md`,
    `HANDOFF_2026-11-07_canopy-phase16-round29-frozen-round30-next.md`,
    `HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md`,
    `HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md`,
    `HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md`,
    `HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md`,
    `HANDOFF_2026-11-09_canopy-phase16-round32-reports-in-pass-next.md` and
    `HANDOFF_2026-11-09_canopy-phase16-round33-reports-in-pass-next.md` (new; each SUPERSEDED by this file);
  - PORTED banners on `HANDOFF_2026-10-10_canopy-phase12-round11-next.md` and
    `HANDOFF_2026-10-10_canopy-phase12-round8-next.md`, both landing with this PR;
  - the RENUMBERED note and item 9 on `HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`;
  - in `HANDOFF_2026-10-03_canopy-consolidated.md`: the Lane A pointer, P6, A4's Apply trigger and leg line, the Lane
    A traps' fixture line and `auto_merge` check, O18, O2, O13, C6's bracket, its Remaining and its later pulls, the
    owner batch's header, the goal statement's O1–O18 and Lane A queue, the Documents of record, A1's note on
    `util/ad-hoc/2026-09-23_a_n2_stack.bash`, A2's landing lines, A9's copy-first step, its canopy procedure's steps
    and its holds, C1's copy-first step, the verification block's triage comment, its trio comment and its C1 comment
    (round 13, Lane 16P-R13B; round 20), the f054 row of its Dispositioned / closed items table, and in § Context A6
    seven provenance rows, an amended one, a note of turing's holders, the `[VERIFIED]` tag after its table, and its
    `gc` note;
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
    `2026-10-24_archive_phase16_lane_probes.py`, `2026-10-24_phase16_probes_codeql_fixes.py`, Phase 16's round passes,
    its rounds' archived probes, each round's gate script from round 25 on, archived by hand as
    `…_rNN_o_rNN_rebuild_and_gate.bash` (round 33, Lane 16P-R33B's NIT 8), and the orchestrator's five gate helpers
    (`2026-10-26_phase16_orchestrator_*.py`; the fifth, `…_precommit_files.py`, from round 8).
- **Outside the repo,** in auto-memory: `project_canopy_e2e_validation_arc_2026-08-08.md` and its `MEMORY.md` line,
  updated after each round's freeze from round 2 on, and again at landing; and in
  `$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10/`, the demo legs' copies of their 2026-10-10 stdout
  logs, `canopy-8058.2026-10-10-stdout.log` and `canopy-8059.2026-10-10-stdout.log`, made on 2026-11-01 in round 21
  (item 29; round 23, Lane 16P-R23B's NIT 8).
