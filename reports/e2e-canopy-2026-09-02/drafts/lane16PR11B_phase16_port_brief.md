# Lane 16P-R11B — adversarial on round 10's changes: the removals under the retention ruling, the TMPDIR bound, the leg restart's command, the reaper check, O13 and the G-TMP step (Phase 16, round 11)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR11_common_brief.md`,
which is the only working-tree file you may read. Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round11/lane16PR11B/`.

Your entry point is **round 10's findings against what was done with them, and what lands next**.

1. **Did round 10 get answered?**
   - Read the round-10 report archive in full.
   - For every MAJOR, MINOR and NIT in it, say whether round 10's pass, or a change outside it in
     `git diff 0f552d03 6a098df8`, took it, took it in part, or left it. Round 10's record names two things not taken.
   - Judge each form taken differently from the one proposed, and name any finding taken wrongly and any new error a
     correction introduced.
2. **The removals under the owner's retention ruling.** Read item 29 in the ledger, h1025's item 29 and h1021's item 9
   at `6a098df8`.
   - Can a reader carry out each condition as written, and is it complete: does any other step in the artifact (the
     parent's A9, a cleanup procedure it names, turing's trees in h1021's item 9) delete a work arc's files without it?
   - Do the canopy verify worktrees hold any other ignored file a work arc made, besides `logs/`?
3. **The `TMPDIR` bound.** Is "an existing directory it can write, outside `/tmp` and `/var/tmp`, of at most 75
   characters" right and complete for each server it now covers (the data service and its venv build, cascor and its
   forkserver, canopy, a leg)? Is it stated the same way everywhere a reader meets it (ledger item 29 and item 35 twice,
   h1025's Legs and item 35 twice, O13, A1, the PR body draft)?
4. **The leg restart's command.** Follow it through the launcher for each of the four legs. Does it reproduce each
   leg's 2026-10-10 settings as `reports/e2e-canopy-2026-09-02/pacer-merged-live/` records them (and as the two
   variables the common brief lets you read confirm)? Does it drop anything else the 2026-10-10 launches set? Is
   "stop it unless the drive needs it", for a demo leg's training, actionable as written?
5. **The reaper check and O13.** Is the check worded the same in item 29, h1025's rule, O13 and the PR body draft, and
   can a reader carry it out? Does the new exception, "the owner's own stop or restart of the trio under O13", open a
   kill path the guards do not stop for the legs? Are O13's choices, costs and sources now stated correctly?
6. **The G-TMP step.** With the owner's approval, Phase 16 lands before #2360 (the common brief's "Since the freeze").
   - Is the step right in that order and in the other? Would `--update-baseline`, run on #2360's tree after its
     `update-branch` brings this branch's files in, give a baseline that passes #2360's tests
     (`tests/test_tmp_path_literal_check.py`)?
   - What are the figures at `6a098df8`, where round 10's pass and probes add more?
7. **The handoff chain and the landing.** Read the ledger, the Lane A handoffs, the parent and the INDEX at
   `6a098df8`. Will a reader get one consistent answer, today and after turing's Phase 17 lands? Check h1025's
   Supersedes line, recipe and Changed list, and the PR body draft, against `git diff --name-only f694a450 6a098df8`.
   Find what has landed on `main` since `f694a450`, with `gh api` GETs only. Does any of it, or any open `/tmp` PR's
   new commit, touch a path this branch changes or make a statement in it false?
