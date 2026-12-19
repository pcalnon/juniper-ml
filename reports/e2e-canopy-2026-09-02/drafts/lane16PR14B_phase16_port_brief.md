# Lane 16P-R14B — adversarial on round 13's changes: the G-TMP step's signed path through a DIRTY #2360, the log copies, the trio's run directory per command and 8211, canopy#776 (Phase 16, round 14)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR14_common_brief.md`,
which is the only working-tree file you may read, apart from round 13's sources named in it and the handoff this
round runs from (`prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md`).
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round14/lane16PR14B/`.

Your entry point is **round 13's findings against what was done with them, and what lands next**.

1. **Did round 13 get answered?** Read the round-13 report archive in full. For every MAJOR, MINOR and NIT in it, say
   whether round 13's pass (`util/ad-hoc/2026-10-28_phase16_ledger_round13_corrections.py`), or a change outside it in
   `git diff cc2bd0ba c5bb0300`, took it, took it in part, or left it, and whether round 13's record (the last entry of
   Phase 16's Consensus record, its "Recorded, not changed" and "Not taken" included) says so truly. Judge each form
   taken differently from the one proposed, and name any finding taken wrongly and any new error a correction
   introduced.
2. **The G-TMP step's signed path through a DIRTY #2360.** Follow h1025's G-TMP step and the handoff's step 5 as
   written, both ways: the owner's resolution in GitHub's conflict editor, and the three GitHub-signed commits (a
   `createCommitOnBranch` putting the merge base `ff6cc37d`'s text back in the conflicted hunks of `ci.yml`, `AGENTS.md`
   and `docs/REFERENCE.md`; `update-branch`; a `createCommitOnBranch` restoring #2360's lines beside `main`'s). Do it
   against `main` as it is at launch, `9b1f4db7`, whose Dependabot commits changed `ci.yml` after round 13 worked the
   path out:
   - build each intermediate tree locally from git objects only (`git show`, `git merge-tree --write-tree`, files in
     your scratch directory; never a commit, a ref or a GitHub write), and say whether the first commit's tree merges
     cleanly with `main`, and whether the final tree keeps every change of both sides (both sides' suites in `ci.yml`
     and `docs/REFERENCE.md`, `main`'s Dependabot bumps, and `AGENTS.md`'s suite count, 228 or what `main` now makes it);
   - whether any head between the commits fails a required check other than `tests/test_ci_test_wiring_drift.py`
     that the step does not name, so that the armed auto-merge could or could not land it;
   - whether `createCommitOnBranch` can express each commit (`expectedHeadOid`, file additions and deletions only),
     and whether "The three-commit path needs no owner action" is true;
   - then what must still happen before #2360's checks pass (its `AGENTS.md` **Last Updated**, the baseline regenerated
     on a fresh checkout of its new head once `main` holds Phase 16's files, its §4.6 and CHANGELOG figures, the two
     named stale defaults), and whether each is stated rightly where the artifact states it.
3. **The log copies.** Follow each as written: the demo legs' 2026-10-10 logs now (source, destination, `cmp -s`, the
   2026-11-06 date); a service leg's log at its stop; the trio's own logs after its `--down`; and the data service's
   deleted log before it, from its `/proc/<pid>/fd` link. Read metadata only (`stat`, `ls -l`, `readlink` of
   `/proc/<pid>/fd/*`), never a log's contents, and copy nothing.
   - Is each order right? Can a later step truncate, overwrite or leave incomplete a copy?
   - Is `cmp -s` a sufficient test where the source is still being written, or is a deleted file still held open?
   - Is the 2026-11-06 date right from `tmp.conf`'s rule and the files' times? Which of a file's times does
     `systemd-tmpfiles` age by, and does reading a file to copy it reset that time (read the manual pages, run nothing)?
   - Does any destination break the retention ruling or a guard directory's meaning (a non-`.pid` file there, and how
     the reaper reads that directory)?
4. **The trio's run directory per command, 8211 and `JUNIPER_E2E_RECURRENCE_PORT`.** Follow the trio's stop or restart
   as item 29, h1025, O13 and the PR body draft now have it, against the stack's text at `f694a450`:
   `JUNIPER_E2E_RUN_DIR` set on each command and never exported; `:8211` checked first, and
   `JUNIPER_E2E_RECURRENCE_PORT` set on both commands if `ss` shows a pid there. Does `--down` with a non-default
   `JUNIPER_E2E_RECURRENCE_PORT` still stop everything the trio runs, and does `--up` with it start anything on that
   port? Does the guard-directory rule's one exception leave a reader free to point another tool there? Is the
   procedure worded the same in every place?
5. **canopy#776 in item 37, O18 and step 6.** Against canopy `c7846b4e` and `3f0fb949` (read with `git -C … show`), and
   `987ce3c1` with `gh api` GETs: what does canopy#776 change in F-CANOPY-019's swap case, and is each account of it
   (the ledger's F-CANOPY-019 status and item 37, h1025's step 6, the parent's O18, the PR body draft) true and the same
   as the others? Does any of them now say something F-CANOPY-019's own text contradicts?
6. **The handoff chain and the landing.** Check h1025's Supersedes line, recipe and Changed list, and the PR body
   draft's Files, against `git diff --name-only f694a450 c5bb0300` and the handoff this round runs from, which lands with
   round 14's freeze. Find what has landed on `main` since `f694a450` with `gh api` GETs only. Does any of it, or any
   open PR, touch a path this branch changes or make a statement in it false?
