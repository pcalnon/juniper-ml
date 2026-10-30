# Lane 16P-R17B — adversarial on round 16's changes: #2360's figures from the baseline it writes, the re-arm's commands, the f008 prohibition, the owner's menu with O13, the kill rule's pid stops, and the primaries pulled under the trio (Phase 16, round 17)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR17_common_brief.md`,
which is the only working-tree file you may read, apart from round 16's sources named in it and the handoff this
round runs from (`prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-29_canopy-phase16-round16-frozen-round17-next.md`).
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round17/lane16PR17B/`.

Your entry point is **round 16's findings against what was done with them, what has happened since the freeze, and
what lands next**.

1. **Did round 16 get answered?** Read the round-16 report archive in full. For every MAJOR, MINOR and NIT in it, say
   whether round 16's pass (`util/ad-hoc/2026-10-29_phase16_ledger_round16_corrections.py`), or a change outside it in
   `git diff cb1186d2 a2c5572e`, took it, took it in part, or left it, and whether round 16's record (the last entry of
   Phase 16's Consensus record, its "Recorded, not changed" and "Not taken" included) says so truly. Judge each form
   taken differently from the one proposed, and name any finding taken wrongly and any new error a correction
   introduced.
2. **The primaries pulled under the trio** (the common brief's "Since the freeze"). Read each primary's reflog and
   `git diff --stat` across its move, read-only as the common brief allows, and the process table as it allows (no
   command line).
   - Which statements in the artifact does the pull make false as current, and which are dated and stand? Among them:
     h1025's Git state (`:530-534`, "the canopy primary, the trio canopy's source, is still at `da08414f` (O13's to
     pull)"), the ledger's item-37 text (`:15581`, "Neither the canopy primary (`da08414f`) nor any leg serves it"),
     the parent's C6 and P6 entries and O13 ("who pulls primaries under the freeze"), and any other statement of what
     the trio runs, imports or would load.
   - Does it change an owed action? Among them: what a restart of the trio under O13 now loads (item 29 and O13 say a
     restart "loads the cascor, canopy and data checkouts as they are then"); whether item 37's and O18's "re-derive
     both arms on canopy `main`" can now be done from the canopy primary's files; whether a drive the artifact owes
     against the trio now measures a process whose code on disk is not the code it imported; and whether O13's
     question to the owner must now say that the primaries were pulled.
   - Do not judge who pulled. Say only what the reflogs, juniper-ml#2386's text on `main` and the process table show.
3. **#2360's figures, read from the baseline it writes.** h1025's G-TMP step now reads the files and lines from
   `--update-baseline`'s `baseline: wrote … (N files, M literal lines, …)` line, and the `util/ad-hoc/` and dated
   counts from the written `conf/tmp_path_literal_baseline.json`'s `files` map, never from the check's `summary:`
   line. Against #2360's checker at `96c54b9f` (`tmp/phase16-round12/orch/tmp_path_literal_check_96c54b9f.py`) and its
   convention doc's §4.6 ("314 files and 452 lines; 289 … 260 …"): is each of the four figures the count the text
   says it is (are 289 and 260 counts of files or of lines?), and does any text in the artifact still send a reader to
   `summary:` or to the checker's JSON for them? `main` is now `110d5e40`: does its move change the regeneration, the
   228 suites or the three conflicted files, and does the artifact say what to do when `main` moves (as it now has)
   before #2360's conflicts are resolved?
4. **The re-arm's commands.** h1025 now gives `gh pr merge 2360 --disable-auto`, then `gh pr merge 2360 --auto --squash
   --body-file <file>`, or GraphQL `enablePullRequestAutoMerge` with `mergeMethod: SQUASH` and `commitBody`, and asks
   the owner again if `main` moves after a re-arm. From `gh pr merge --help` and GitHub's published GraphQL
   documentation only (send no GraphQL request, not even an introspection query): does `--body-file` set the stored
   squash body of an auto-merge, does `--squash` with `--auto` store `mergeMethod` SQUASH, and is the GraphQL form's
   field list complete (what does `commitHeadline` default to, and would #2360's stored headline survive)? Is "ask
   again if `main` moves after a re-arm" placed where a reader meets it before acting?
5. **The `f008` prohibition.** h1025 and item 29 now forbid `e2e_p1wave_redrive.py --step f008` against the trio,
   because it restarts the trio's canopy through `e2e_canopy_leg_restart.bash`. Read every step of
   `e2e_p1wave_redrive.py` and the other drivers h1025's G-TMP step names, at `c5350c98` (`main` has not touched them
   since): is any other step, flag or default a stack tool in disguise, one that kills, restarts or signals a trio or
   leg process, or writes under a guard directory? Give each one's line.
6. **The owner's menu with O13, and the kill rule's pid stops.**
   - The four options for where the 14 undated drivers default after the trio's relaunch, and "recorded in #2360's
     follow-up 2 while it is open, and in a follow-up issue once it has merged": are the options stated alike
     wherever they appear (h1025, O13, item 29, the PR body draft), is each one the code allows, and is any missing?
   - The kill rule's exception now carries two pid stops (a listener `ss -ltnpH` still shows on a held port after
     `--down`, and a noted child of cascor still alive a minute after it). Find every place in the 6 files that states
     the kill rule, "never by pattern", or the exception: does each one carry both stops, or point at a text that
     does, and does any still read as forbidding them?
7. **The handoff chain, canopy and the landing.** Check h1025's Supersedes line, recipe and Changed list, and the PR
   body draft's Files, against `git diff --name-only f694a450 a2c5572e` and the handoff this round runs from, which
   lands with round 17's freeze. canopy `main` is `7fb3a159`: does any statement still give an older head as current?
   Does anything on juniper-ml `main` since `c5350c98`, on canopy `main`, or in an open PR or issue (canopy#778 and
   canopy#779 among them) touch a path this branch changes, or make a statement in it false? For each such
   statement, say whether it is dated (true as of its date) or stated as current, and give the fix only for the
   latter.
