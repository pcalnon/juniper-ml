# Lane 16P-R10B — adversarial on round 9's changes: the leg restart, what ends the /tmp writes, the reaper check, the G-TMP landing step and O13 (Phase 16, round 10)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR10_common_brief.md`,
which is the only working-tree file you may read. Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round10/lane16PR10B/`.

Your entry point is **round 9's findings against what was done with them, and what lands next**.

1. **Did round 9 get answered?**
   - Read the round-9 report archive in full.
   - For every MAJOR, MINOR and NIT in it, say whether round 9's pass, or a change outside it in
     `git diff 76d5f2c7 0f552d03`, took it, took it in part, or left it. Round 9's record names one thing not taken.
   - Judge each form taken differently from the one proposed, and name any finding taken wrongly and any new error a
     correction introduced.
2. **The owed leg restart.** Read item 29 in the ledger and h1025's Legs bullet at `0f552d03`.
   - Follow the launcher (`util/ad-hoc/2026-09-04_canopy_verify_instance.bash`) through the `down` and then the `up` the
     text prescribes, in the guard directory: does `down` remove the guard pid file, does `up` then write a new one
     there, and is the restarted leg guarded? What does the text owe for the pid file between the two?
   - Does "the environment it was launched with" name everything a leg's launch read (compare the four legs' recorded
     launches in `reports/e2e-canopy-2026-09-02/pacer-merged-live/`)? Is it actionable?
3. **What ends the `/tmp` writes.** Is "a restart whose run directory is a fixed one under the experiment root and
   whose `TMPDIR` is outside `/tmp` and under 80 characters" complete for each server: the data service, cascor (its
   forkserver), canopy and a leg? Does anything else a server writes go under `/tmp` regardless of both?
4. **The reaper check.** Is the check as now worded the same everywhere a reader meets it (item 29, h1025's rule, O13,
   the PR body draft), and can a reader carry it out as written? Is the killer list now complete?
5. **The G-TMP landing step.** Read h1025's Remaining step 1 and juniper-ml#2360 (`gh pr view` and `gh api` GETs).
   - Is the step right in both merge orders? Does `--update-baseline` on this branch's final tree, or on #2360's after
     this lands, give a baseline that passes #2360's tests (`tests/test_tmp_path_literal_check.py`)?
   - Do the figures (222 lines in 84 files at `76d5f2c7`; 123 in the passes) still hold at `0f552d03`, where round 9's
     pass and probes add more?
6. **O13.** Is it now a question the owner can answer, with its choices, their costs and their sources stated
   correctly (the Lane A traps and P6 are marked unverified in the parent)?
7. **The handoff chain and the landing.** Read the ledger, the Lane A handoffs, the parent and the INDEX at
   `0f552d03`. Will a reader get one consistent answer, today and after turing's Phase 17 lands, to the questions round
   9 asked? Check h1025's Supersedes line, recipe and Changed list, and the PR body draft, against
   `git diff --name-only f694a450 0f552d03`; and find what has landed on `main` since `f694a450`, with `gh api` GETs
   only. Does any of it, or any open `/tmp` PR, touch a path this branch changes or make a statement in it false?
