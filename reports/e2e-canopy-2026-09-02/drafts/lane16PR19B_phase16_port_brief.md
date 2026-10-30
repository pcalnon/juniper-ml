# Lane 16P-R19B — adversarial on round 18's changes: the f039 relaunch's bar, the apply bar's reach, the canopy log's readers, f008 in a step list, the email-free reads of #2360's request, the menu, the G5 totals and the PR body draft's exception (Phase 16, round 19)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR19_common_brief.md`,
which is the only working-tree file you may read, apart from round 18's sources named in it and the handoff it
names.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round19/lane16PR19B/`.

Your entry point is **round 18's findings against what was done with them, and what lands next**.

1. **Did round 18 get answered?** Read the round-18 report archive in full. For every MAJOR, MINOR and NIT in it, say
   whether round 18's pass (`util/ad-hoc/2026-10-29_phase16_ledger_round18_corrections.py`), or a change outside it in
   `git diff 8471c092 7b300397`, took it, took it in part, or left it, and whether round 18's record (the last entry of
   Phase 16's Consensus record, its "Recorded, not changed" and "Not taken" included) says so truly. Judge each form
   taken differently from the one proposed, and name any finding taken wrongly and any new error a correction
   introduced.
2. **The f039 relaunch's bar.** Item 29's guard-directory rule, h1025's kill paragraph and its G-TMP step now say never
   to run `e2e_f039_relaunch_canopy.bash` unless `RUN_DIR` names a directory of its own, outside `/tmp` and both guard
   directories. Read the script at `c5350c98` (`main` has not touched it since): is each statement of the bar, and of
   what the script does under its default (`:37`, `:60-73`, `:93`, `:99`, `:102-116`), true and alike in the three
   places? Do the parent's O13 and the PR body draft, which list what not to run, need it too? Under the menu's
   options, would a run with `RUN_DIR` set as the bar asks still reach the trio or a leg?
3. **The `apply` bar's three instruments.** The bar now names `e2e_m16_glow_instrument.py`,
   `e2e_f039_rebuild_instrument.py` and `e2e_f039_topoprobe_instrument.py`. For each, at `c5350c98`: which checkout
   does `apply` rewrite by default and how is another named, what does each other mode do (does any other one write),
   and is the bar's wording, "on the canopy primary or a leg's worktree", the right reach for each?
4. **The canopy log's readers, and `TMPDIR`.** The G-TMP step now names the trio's canopy log for
   `e2e_w3_params_driver.py` and the drivers that read it through w3 (`e2e_p1wave_redrive.py`,
   `e2e_seg13_modals_driver.py`, `e2e_seg14_snapshots_driver.py`, `e2e_w6_dataset_driver.py`), and `TMPDIR` for the
   drivers' runs (`e2e_f037_render_census.py:229`). Read every undated `e2e_*` driver and instrument at `c5350c98`: is
   the list of readers complete, does any read the trio's log by another variable or default, and does any other one
   create a temporary file or directory that follows `TMPDIR` or defaults under `/tmp`?
5. **`f008` in a `--step` list.** Item 29's kill list in the ledger, h1025's G-TMP step and its kill paragraph, and the
   parent's O13 now bar `f008` alone or in a `--step` list. Are the four places alike, and true to
   `e2e_p1wave_redrive.py:1064` and `:643-647`? Does any other step of that driver, or of any other driver, run
   `e2e_canopy_leg_restart.bash` or another script that kills or restarts a canopy?
6. **The email address in #2360's stored request.** The re-arm now has no `commitHeadline` or `expectedHeadOid`, and
   the read-back and h1025's state read keep only the fields they need. Read every command in the artifact (the
   6 files the pass touches, the round handoffs in the freeze, and `util/ad-hoc/` files the artifact tells a reader
   to run) that reads #2360, its auto-merge request, or a PR's `auto_merge` (`gh pr view`, `gh api`, GraphQL): does any
   still print the stored request's email address? Check field names against `gh pr view --help` and one filtered
   GET of #2360 that prints only key names (`--jq '.autoMergeRequest | keys'`); never print a value that could hold
   the address. Is the re-arm as worded one `enablePullRequestAutoMerge` accepts?
7. **The menu's options 3 and 4.** As round 18 worded them in h1025's G-TMP step: is each one the code and the
   artifact's own rules allow, and does its wording match #2360's §10 and follow-up 2 at `96c54b9f`?
8. **The G5 totals.** Round 18 made them 86 probes, three of them by hand (70 of 2026-10-10, 13 of rounds 8 and 9, 2
   of round 11, 1 of round 17's lane `o`). Find every place in the freeze that states a G5 total or its parts, and
   check each against the files: count the rewrite tool's marker and the hand edits' marker lines in `util/ad-hoc/` at
   `7b300397`.
9. **The PR body draft's exception.** Its kill rule's exception now carries the two pid stops. Does it match item 29's
   and h1025's statements of the exception and its stops, and does any other line of the draft still state the kill
   rule without it?
10. **The records and the landing.** Check round 18's record and the archive record's Round 18 section against round
    18's sources. Check h1025's Supersedes line (eleven round handoffs), recipe and Changed list, and the PR body
    draft's Files, against `git diff --name-only f694a450 7b300397`, and say what round 19's pass must add for the
    handoff round 19 runs from (the common brief names it). Does any statement still give an older head as current
    (canopy `main` is `18a49c85`, juniper-ml `main` `56697c4d`)? Does anything on either `main`, or in an open PR or
    issue, touch a path this branch changes or make a statement in it false? For each such statement, say whether it
    is dated (true as of its date) or stated as current, and give the fix only for the latter.
