# Lane 16P-R13B — adversarial on round 12's changes: the trio's stop or restart with its own guard directory, C1 and A9's copy step, the G-TMP step now that #2360 is DIRTY, the leg restart's log copy (Phase 16, round 13)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR13_common_brief.md`,
which is the only working-tree file you may read, apart from the handoff this round runs from
(`prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md`). Your
scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round13/lane16PR13B/`.

Your entry point is **round 12's findings against what was done with them, and what lands next**.

1. **Did round 12 get answered?** Read the round-12 report archive in full. For every MAJOR, MINOR and NIT in it, say
   whether round 12's pass (`util/ad-hoc/2026-10-27_phase16_ledger_round12_corrections.py`), or a change outside it in
   `git diff 4dcd0cd7 cc2bd0ba`, took it, took it in part, or left it, and whether round 12's record (the last entry of
   Phase 16's Consensus record) says so truly. Judge each form taken differently from the one proposed, and name any
   finding taken wrongly and any new error a correction introduced.
2. **The trio's stop or restart.** Follow it as item 29, h1025's rule, O13, the PR body draft and h1025's verification
   line now have it: `util/isolated_stack.bash --down`, then `--up`, from the juniper-ml primary checkout, with
   `JUNIPER_E2E_RUN_DIR` the trio's own guard directory, `--up` only once 8051, 8202 and 8101 are free. Against the
   stack's text at `f694a450`: does `--down` retire the three guards and `--up` write new ones under the same names;
   what else does each create or delete in that directory (the data store, the data venv, logs), and does any of it
   break a rule the artifact states elsewhere (the reaper's protection keys, the retention ruling, the `/tmp`
   directive, a guard file's meaning); does `--up` from the primary checkout start each service from the tree the
   artifact says; is the procedure worded the same in every place?
3. **C1 and A9's copy step.** Is the copy-first step now in C1, the parent's § Verification, A9, h1021's item 9 and
   item 29's removals; can a reader carry it out as written (what to copy, where, how to check the copy, and when the
   removal may follow), and does each place agree with the others and with the owner's retention ruling?
4. **The G-TMP step, now that #2360 is DIRTY.** Round 12 wrote the step for a BEHIND #2360 with its auto-merge armed;
   at this round's launch it is DIRTY, conflicting with `main` in three files since juniper-ml#2381 merged (the common
   brief's "Since the freeze"; re-derive it, `git merge-tree --write-tree --name-only 96c54b9f c77b7be5` among other
   ways). Say what h1025's G-TMP step, item 29, the PR body draft and the handoff's steps 4 and 5 should now say:
   - whether Phase 16 can still land first, and what can or cannot move #2360 while it is DIRTY (its armed
     auto-merge, `update-branch`, the owner's PR sweeper);
   - how #2360 can be brought up to date as signed commits, given that `createCommitOnBranch` makes single-parent
     commits and that a local commit on this host is unsigned: GitHub's own conflict resolution, or another sequence
     of signed commits and `update-branch` that leaves no unsigned commit and loses no change of either side;
   - what must happen before #2360's checks pass (its conflicts, its `AGENTS.md` **Last Updated**, the baseline once
     `main` holds Phase 16's files, its §4.6 and CHANGELOG figures), and whether any statement there now reads wrongly.
5. **The leg restart's log copy.** Follow the restart as now written, for a service leg and a demo leg: the `down`, the
   copy of the 2026-10-10 stdout log after it, its size check, the `up` in the same run directory with its settings and
   `TMPDIR`, and the demo stop. Is the order right, can the copy be truncated or overwritten by any later step, is the
   size check a sufficient test of the copy, and does anything else now read wrongly?
6. **The handoff chain and the landing.** Check h1025's Supersedes line, recipe and Changed list, and the PR body
   draft's Files, against `git diff --name-only f694a450 cc2bd0ba` and the handoff this round runs from, which lands with
   round 13's freeze. Find what has landed on `main` since `f694a450` with `gh api` GETs only. Does any of it, or any
   open PR, touch a path this branch changes or make a statement in it false?
