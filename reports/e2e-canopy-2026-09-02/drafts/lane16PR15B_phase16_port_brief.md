# Lane 16P-R15B — adversarial on round 14's changes: #2360's baseline last under its armed auto-merge, the drivers' defaults, the trio's log copy once every holder has exited, `/tmp`'s ageing, a restarted leg's log (Phase 16, round 15)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR15_common_brief.md`,
which is the only working-tree file you may read, apart from round 14's sources named in it and the handoff this
round runs from (`prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-28_canopy-phase16-round14-frozen-round15-next.md`).
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round15/lane16PR15B/`.

Your entry point is **round 14's findings against what was done with them, and what lands next**.

1. **Did round 14 get answered?** Read the round-14 report archive in full. For every MAJOR, MINOR and NIT in it, say
   whether round 14's pass (`util/ad-hoc/2026-10-28_phase16_ledger_round14_corrections.py`), or a change outside it in
   `git diff c5bb0300 216b4985`, took it, took it in part, or left it, and whether round 14's record (the last entry of
   Phase 16's Consensus record, its "Recorded, not changed" and "Not taken" included) says so truly. Judge each form
   taken differently from the one proposed, and name any finding taken wrongly and any new error a correction
   introduced.
2. **The G-TMP step's new order.** Follow h1025's G-TMP step and the handoff's step 5 as written, against `main` as it
   is at launch, `c5350c98`: the three GitHub-signed commits through a DIRTY #2360, ending with `AGENTS.md` at 228
   suites; then #2360's figures at their three sites (its convention doc's §4.6, `docs/REFERENCE.md:3905` and its
   CHANGELOG entry) and its `AGENTS.md` **Last Updated**; then the regenerated baseline, last.
   - Build each head's tree locally from git objects only (`git show`, `git merge-tree --write-tree`, files in your
     scratch directory; never a commit, a ref or a GitHub write), and say which required check each head fails, once
     this PR is on `main`, and so which head the armed auto-merge would land. Can any head before the baseline pass
     every required check, so that the auto-merge lands it early? Can the figures' commit, or the **Last Updated**
     one, fail a required check of its own?
   - Are the three sites the only places #2360 states the baseline's figures (its PR body and the stored squash body
     aside)? Which figures change once the baseline is regenerated with this PR's files on `main`, and can they be
     known before the regeneration runs, as the step's order requires?
   - Is the re-arm question asked at the right moment? Say what disarming and re-arming does to the stored squash
     body, whether a re-arm on a head whose checks already pass merges at once, and whether the step's wording leaves
     the owner a real choice.
   - What `AGENTS.md`'s **Last Updated** must read, and what checks it (a required context or not).
3. **The drivers' defaults.** Against #2360's convention doc §10 and its PR body at `96c54b9f`, and `util/ad-hoc/` at
   `c77b7be5` and at `c5350c98`: is "owed nowhere" right for each of the 34, and is each count true (34; 14 undated
   and 20 dated; 11 run-directory defaults and 23 results, log or screenshot directories; the one #2360 rewrites)?
   Count them yourself, and name any script the census missed or counted wrongly. Does "a driver run against [the
   relaunched trio] then takes `JUNIPER_E2E_CANOPY_LOG` and a results directory of its own, outside `/tmp`, on its
   command" hold for every driver a reader would run against it: does each driver read those variables or flags, and
   does any write elsewhere under `/tmp` regardless?
4. **The trio's logs, once every holder has exited.** Follow the trio's stop or restart as item 29, h1025, O13 and the
   PR body draft now have it. Read metadata only (`stat`, `ls -l`, `readlink` of `/proc/<pid>/fd/*`), never a log's
   contents, and copy nothing.
   - Name every process holding each trio log open now (the three services, cascor's two children, any other), by
     `readlink`. Is "every holder has exited" testable as the text states it, and is waiting on the old pids and
     cascor's two children enough?
   - Is the copy-then-`cmp -s` order sound once nothing writes, and what happens if a holder outlives `--down`'s
     `stop_port`, which signals without waiting (`:538` at `f694a450`)?
   - `/tmp`'s ageing: check `tmp.mount`'s options and `tmpfiles.d(5)` (read the manual; run no `systemd-tmpfiles`
     command). Which of a file's times does the clean age by for `q /tmp 1777 root root 10d`, does a directory's age
     protect its files, and does the copy's own read restart a file's age, as round 14's record says? Is the
     2026-11-06 date still right for the demo legs' 2026-10-10 logs, from their `stat` times now?
5. **The legs and the guard directories.** A restarted leg's own log, copied to a dated name of its own, or from
   `/proc/<pid>/fd/1` if its file is gone: is that copy complete while the leg runs, and is the `/proc` path stable
   after the leg exits? The guard-directory rule's two exceptions: do they leave a reader free to put a file there
   that the reaper or the guard script would misread? "The recurrence port aside": is it worded alike in item 29,
   h1025, O13 and the PR body draft, and true against the stack at `f694a450`? canopy#776 in item 37, O18, h1025's
   step 6 and the PR body draft: is each account the same and true against canopy `c7846b4e` and `86e831f8`?
6. **The handoff chain and the landing.** Check h1025's Supersedes line, recipe and Changed list, and the PR body
   draft's Files, against `git diff --name-only f694a450 216b4985` and the handoff this round runs from, which lands
   with round 15's freeze. Find what has landed on `main` since `f694a450` with `gh api` GETs only. Does any of it, or
   any open PR, touch a path this branch changes or make a statement in it false?
