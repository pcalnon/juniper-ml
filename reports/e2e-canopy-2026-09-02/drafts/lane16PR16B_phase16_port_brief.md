# Lane 16P-R16B — adversarial on round 15's changes: the drivers' defaults at the next relaunch, #2360's re-arm with an explicit body, the figures from the regeneration, the trio's log copy with the pids noted first, a restarted leg's copy (Phase 16, round 16)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR16_common_brief.md`,
which is the only working-tree file you may read, apart from round 15's sources named in it and the handoff this
round runs from (`prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-28_canopy-phase16-round15-frozen-round16-next.md`).
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round16/lane16PR16B/`.

Your entry point is **round 15's findings against what was done with them, and what lands next**.

1. **Did round 15 get answered?** Read the round-15 report archive in full. For every MAJOR, MINOR and NIT in it, say
   whether round 15's pass (`util/ad-hoc/2026-10-28_phase16_ledger_round15_corrections.py`), or a change outside it in
   `git diff 216b4985 cb1186d2`, took it, took it in part, or left it, and whether round 15's record (the last entry of
   Phase 16's Consensus record, its "Recorded, not changed" and "Not taken" included) says so truly. Judge each form
   taken differently from the one proposed, and name any finding taken wrongly and any new error a correction
   introduced.
2. **The drivers' defaults at the stack's next relaunch.** h1025's G-TMP step, O13 and round 15's record now say
   #2360's move of the 14 undated `e2e_*` drivers' defaults is owed at the stack's next relaunch, to the fixed run dir
   (`util/isolated_stack.bash:122-126` at `96c54b9f`), which O13's relaunch does not use, so the owner rules with O13
   where they default after it.
   - Against #2360's convention doc §10 (`:321`, "Move them with the next relaunch of the stack") and its PR body's
     follow-up 2 (`:74`) at `96c54b9f`: is that what #2360 owes, and is the owner's menu with O13 real (is every option
     on it one the code allows, and is any missing)? Does any text still say "owed nowhere" or contradict the new
     wording?
   - "Add no driver default before the stack's next relaunch": is it stated alike wherever it appears, and does it
     conflict with #2360 landing, whose baseline lists the drivers' current defaults?
   - The drivers' interface list (each driver's canopy log and outputs named on its command): for every one of the 34
     at `c5350c98`, does it read the variable or flag the text names, and does any still write under `/tmp`
     regardless? The seven whose default follows `TMPDIR`: count them yourself.
3. **#2360's re-arm with an explicit body.** h1025's G-TMP step now asks the owner, once the regeneration gives the
   figures and before they, the **Last Updated** and the baseline are pushed, whether to re-arm with the new body
   given explicitly (`gh pr merge --auto --squash --body`, or GraphQL `enablePullRequestAutoMerge` with `commitBody`;
   disarm, then re-arm).
   - Read `gh pr merge --help` and the GraphQL schema's documentation for `enablePullRequestAutoMerge` from
     `gh`'s own help or GitHub's published docs only; send no GraphQL request, not even an introspection query (round
     15's Lane B sent one, which `gh` sends as a POST). Does each form set the stored squash body, and does
     `--body` apply to an auto-merge? Under `squash_merge_commit_message` `COMMIT_MESSAGES`, what body does a squash
     with no stored body get, and would the old one's "G-TMP whole scope PASS (2656 files, 452 lines)" survive in it?
   - Is the moment right: can a re-arm on a head whose required checks already pass merge at once, before the figures
     are pushed? Does disarming first leave a window in which anything merges #2360?
   - "Its summary line gives the files and lines; the `util/ad-hoc/` and dated counts come from its JSON": check it
     against #2360's checker at `96c54b9f` (`tmp/phase16-round12/orch/tmp_path_literal_check_96c54b9f.py`): what does
     its summary line print, and which JSON keys give the other counts?
   - The CHANGELOG's 228: count the suites `ci.yml`'s regression step runs at #2360's head merged with `c5350c98`
     (built locally with `git merge-tree --write-tree`, no ref), and say whether 228 is what the entry must read once
     the three GitHub-signed commits are on it. Are the figures' three sites and the CHANGELOG the only places they
     are stated, and does "the regeneration run again if `main` moves first" say what to do if `main` moves between
     the figures and the baseline?
4. **The trio's log copy, with the pids noted first.** Follow the trio's stop or restart as item 29, h1025 and O13
   now have it: cascor's children's pids noted before the `--down`, one still alive a minute after it stopped by its
   pid, and only the `/proc/*/fd` links this user can read.
   - Read metadata only (`stat`, `ls -l`, `readlink` of `/proc/<pid>/fd/*`), never a log's contents, and copy nothing.
     Are the pids the text names still the holders now? Is "a minute" justified by anything in the stack's `--down`
     (`stop_port`, `:538` at `f694a450`), and is stopping a child "by its pid" consistent with the kill rule
     elsewhere in the artifact? If a holder the user cannot read the links of exists, does the text's test still
     prove the logs closed?
5. **A restarted leg's copy.** A restarted leg's own log, copied beside the 2026-10-10 one and checked with `cmp -s`,
   from the guard directory it logs in; the `/proc/<pid>/fd/1` copy for a 2026-10-10 leg only, checked before its
   `down` and without its shutdown output. Against the guard-directory rule's two exceptions: does a copy or a `cmp`
   the text tells a reader to make in a guard directory leave a file there that the reaper (it reads only `*.pid`,
   its `:103` at `f694a450`) or the guard script would misread? Is `cmp -s` of a file a running leg still writes a
   meaningful check? Is the 2026-11-06 date still right for the demo legs' 2026-10-10 logs, from their `stat` times
   now (stat only)?
6. **The handoff chain and the landing.** Check h1025's Supersedes line, recipe and Changed list, and the PR body
   draft's Files, against `git diff --name-only f694a450 cb1186d2` and the handoff this round runs from, which lands
   with round 16's freeze. Find what has landed on `main` and canopy `main` since `f694a450` and `86e831f8` with
   `gh api` GETs only. Does any of it (canopy#766 among it), or any open PR, touch a path this branch changes or make
   a statement in it false, such as a statement that canopy `main` is `86e831f8`? For each such statement, say
   whether it is dated (true as of its date) or stated as current, and give the fix only for the latter.
