# Lane 16P-R20B — adversarial on round 19's changes, and on what the trio's stop and `main`'s move make of the artifact: the f039 relaunch's bar, `revert` with `apply`, the census's screenshots and `TMPDIR`, the reads of #2360's request and the re-arm, option 3's precondition, the G5 account, the banners and the citations by section (Phase 16, round 20)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR20_common_brief.md`,
which is the only working-tree file you may read, apart from round 19's sources named in it, the trio's log copies'
`MANIFEST.tsv` and `README.md` it names, and the handoff it names.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round20/lane16PR20B/`.

Your entry point is **round 19's findings against what was done with them, what the trio's stop changes, and what
lands next**.

1. **Did round 19 get answered?** Read the round-19 report archive in full. For every MAJOR, MINOR and NIT in it, say
   whether round 19's pass (`util/ad-hoc/2026-10-29_phase16_ledger_round19_corrections.py`), or a change outside it in
   `git diff 7b300397 bc31fc3c`, took it, took it in part, or left it, and whether round 19's record (the last entry of
   Phase 16's Consensus record, its "Recorded, not changed" and "Not taken" included) says so truly. Judge each form
   taken differently from the one proposed, and name any finding taken wrongly and any new error a correction
   introduced.
2. **The trio's stop.** The common brief's "Since the freeze" gives it. Find every statement and owed action in the
   artifact (the 9 files the pass touches, Phase 16's other text, and the round handoffs in the freeze) that the stop
   makes false, done or moot. Among them: the trio's stop and relaunch from its guard directory (item 29, h1025's
   Remaining step 2, the kill rule's exception and its two pid stops); the trio's log copies and where they go; O13
   and the owner's menu; the f039 relaunch's bar "while the trio or a leg is up"; the count of guarded servers wherever
   the artifact gives one; the trio's canopy as a holder of the canopy primary's `logs/system.log`; and the legs
   `:8052` and `:8053`, now serving with no cascor and no data. For each, say whether it is dated (true as of its date)
   or stated as current or owed, and give the replacement only for the latter. Check the stop's facts yourself where
   you can (the guard directory, `ss -ltnpH`, the copies' sizes and hashes against `MANIFEST.tsv`), and say where the
   copies' location and names differ from what the artifact asks. Does the owner's choice answer any part of an owner
   question the artifact leaves open (O13 asks, among other things, whether the 2026-10-29 pulls of the primaries
   under the trio were intended)?
3. **The f039 relaunch's bar.** Item 29, h1025's G-TMP step and its kill paragraph, and O13 now say never to run
   `e2e_f039_relaunch_canopy.bash` while the trio or a leg is up, since whatever `RUN_DIR` names it starts a canopy
   from the trio canopy's own working directory on the trio's ports. Read the script at `c5350c98` (`main` has not
   touched it since): are the four statements alike, and true to `:36-41`, `:60-73`, `:76`, `:85-89`, `:93`, `:99` and
   `:102-116`? With the trio down and the legs up, what would a run do now, and is the bar's wording still right?
4. **`revert` with `apply`, the census's screenshots and `TMPDIR`.** For `e2e_m16_glow_instrument.py`,
   `e2e_f039_rebuild_instrument.py` and `e2e_f039_topoprobe_instrument.py` at `c5350c98`: does `revert` write where
   `apply` does, and does the bar name it everywhere it names `apply`? For `e2e_f037_render_census.py` (`:49-50`,
   `:58-64`) and seg17's `topodiag` (`e2e_seg17_topology_driver.py:119`, `:886`): is it true that
   `JUNIPER_E2E_SHOTS_DIR` places the census's screenshots, and is the drivers' `TMPDIR` stated alike in item 29 and
   the G-TMP step?
5. **The reads of #2360's request, and the re-arm.** Read every command in the artifact that reads #2360, its
   auto-merge request or a PR's `auto_merge` (the 9 files, the round handoffs in the freeze, and the `util/ad-hoc/`
   files the artifact tells a reader to run): does any still print `authorEmail` or `commitBody`? Is the state read's
   `--jq` exact, and does the read-back write `commitBody` to a file under `tmp/` and compare it with the body file
   without printing it? Is the re-arm, with `pullRequestId` named and `expectedHeadOid` as stated, one
   `enablePullRequestAutoMerge` accepts? Check its input fields by a GraphQL introspection query of
   `EnablePullRequestAutoMergeInput`, which reads only; run no mutation. With `main` at `d6b29bb5`, and #2389 open on
   the three files #2360 conflicts in, does the G-TMP step's order still hold (the regeneration's figures, the Last
   Updated and the baseline pushed last; the owner asked again if `main` moves after a re-arm), and what would a merge
   of #2389 first change in it?
6. **Option 3's precondition, the G5 account and the banners.** The menu's option 3 is #2360's own design, guarded for
   every reaper run only once #2360 has merged: is that true to #2360's convention doc §4.4 and §10 and its reaper's
   `:181` and `:186` at `96c54b9f`? Count the G5 markers at `bc31fc3c` (the rewrite tool's and the hand edits'): does
   every statement of the account give 86 (83 and 3), alike? Do the four banners round 19 wrote (the round-16
   handoff's, and the round-12-frozen, round-12 reports-in and round-13-frozen handoffs') say truly what each handoff
   still holds that a reader must not follow, and does each cite by section what a line number would move?
7. **The citations, the records and the landing.** Grep `bc31fc3c`'s files for every line number the artifact cites
   into a file round 19 changed: does each still point at what it names? Check round 19's record and the archive
   record's Round 19 section against round 19's sources. Check h1025's Supersedes line (twelve round handoffs), recipe
   and Changed list, and the PR body draft's Files, against `git diff --name-only f694a450 bc31fc3c`, and say what
   round 20's pass must add for the handoff round 20 runs from (the common brief names it). Does any statement give an
   older head as current (juniper-ml `main` is `d6b29bb5`, canopy `main` `18a49c85`)? Does anything on either `main`,
   or in an open PR or issue, touch a path this branch changes or make a statement in it false? For each such
   statement, say whether it is dated or stated as current, and give the fix only for the latter.
