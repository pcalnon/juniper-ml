# Lane 16P-R21B — adversarial on round 20's changes: the trio's stop as recorded, O13 and the owner's menu, the service legs without a backend and the drivers' canopy and log, the f039 bar, option 3, #2360 since juniper-ml#2391, the primaries' pulls, the records, the banners and the G5 account (Phase 16, round 21)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR21_common_brief.md`,
which is the only working-tree file you may read, apart from round 20's sources named in it, the trio's log copies'
`MANIFEST.tsv` and `README.md` it names, and the handoffs it names.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round21/lane16PR21B/`.

Your entry point is **round 20's findings against what was done with them, what round 20's own changes now state,
and what lands next**.

1. **Did round 20 get answered?** Read the round-20 report archive in full. For every MAJOR, MINOR and NIT in it, say
   whether round 20's pass (`util/ad-hoc/2026-10-30_phase16_ledger_round20_corrections.py`), or a change outside it in
   `git diff bc31fc3c 5c27a3a6`, took it, took it in part, or left it, and whether round 20's record (the last entry of
   Phase 16's Consensus record, its "Recorded, not changed" and "Not taken" included) says so truly. Judge each form
   taken differently from the one proposed, and name any finding taken wrongly and any new error a correction
   introduced. Round 20 also changed text no lane asked for (#2360's conflicts since juniper-ml#2391, the primaries'
   pulls of 2026-10-30, the parent's sections in the Changed lists): judge those as hard.
2. **The trio's stop as recorded.** Read every place round 20 put the stop: O13's "Answered in part" and the rest of
   O13, C6, P6 and A4 in the parent; item 29, item 35, its cascor bullet, item 37 and the phase's two `:8051` lines in
   the ledger; h1025's step 4, G-TMP step, item 29 bullets, kill paragraph, data-service bullet, step 3, verification
   comments and Git state; the PR body draft. Check each statement of the stop against the copies' `README.md` and
   `MANIFEST.tsv`, `ss -ltnpH`, the empty guard directory and `/tmp/juniper-e2e`'s files (by `stat`). Is anything said
   to be current that is not, or done that is not? Is the reply-and-stop order in round 20's record supported by what
   it cites? What does O13 now leave open, and does every other place agree with it? Is any owed action now
   impossible, or left with no one to do it?
3. **The service legs and the drivers.** Item 35 and h1025's steps 3 and 4 now say `:8052` and `:8053` serve with no
   cascor and no data, and the G-TMP step's outputs rule now has every driver run name the canopy it drives and that
   canopy's own log. Check against the legs (`ss`, the two variables of `/proc/<pid>/environ` the common brief allows,
   their `/tmp/juniper-e2e/canopy-<port>.log` by `stat` only), the launcher's `:77-78`, `util/isolated_stack.bash:378`
   and the drivers' defaults (`e2e_w3_params_driver.py:44-45` and the drivers that read it). Are items 25 and 28 now
   stated so a reader can run them? Is anything else in the artifact still written for a live trio?
4. **The f039 bar and the menu.** Read `e2e_f039_relaunch_canopy.bash` at `c5350c98` (`:30`, `:36-41`, `:60-73`,
   `:76`, `:85-89`, `:93`, `:99`, `:102-116`): are the four statements of the bar (item 29, h1025's G-TMP step and kill
   paragraph, O13) now alike and true, `CANOPY_SRC_DIR` included? The menu now says the owner can rule now: is that
   true to #2360's convention doc §10 and its PR body at `96c54b9f`, and does every option still read correctly with
   the trio stopped? Is option 3's reaper statement true to `util/reap_pytest_orphans.bash:88-89` and #2360's reaper's
   `:110-115` and `:180-186`, and is its restored pid alternative sound?
5. **#2360 since juniper-ml#2391.** The G-TMP step now says #2360 conflicts with `main` in two files and that
   `AGENTS.md`'s count is to be set to 229 even where it merges clean. Re-derive with
   `git merge-tree --write-tree --name-only 96c54b9f origin/main`, the counts at the merge base, both heads and the
   merged tree, and #2389's and #2391's histories (`gh` GETs). Does every step of the G-TMP step still hold in order
   (the three-commit path, the conflict editor, the regeneration's figures, the Last Updated, the baseline last, the
   re-arm question), and does any figure in it now read as current when it is not? Does #2391 change the
   regeneration's figures, and does the step's rule cover that?
6. **The records and the G5 account.** Check round 20's record and the archive record's Round 20 section against
   round 20's sources, and the corrections round 20 made to round 19's record against the round-20 reports and
   round 19's sources: is each now true, and does none rewrite what round 19 did? Count the G5 markers at `5c27a3a6`:
   does every statement give 88 (83 by the tool, 5 by hand), alike? Do the six banners round 20 wrote or changed say
   truly what each handoff still holds that a reader must not follow?
7. **The citations and the landing.** Grep `5c27a3a6`'s files for every line number the artifact cites into a file
   round 20 changed: does each still point at what it names, or is it dated? Check h1025's Supersedes line (fourteen
   round handoffs), recipe and Changed list, and the PR body draft's Files, against `git diff --name-only f694a450
   5c27a3a6`. Does any statement give an older head as current (juniper-ml `main` is `2e2a65cc`, canopy `main`
   `18a49c85`)? Does anything on either `main`, or in an open PR or issue (juniper-ml#2392 among them), touch a path
   this branch changes or make a statement in it false? For each such statement, say whether it is dated or stated as
   current, and give the fix only for the latter.
