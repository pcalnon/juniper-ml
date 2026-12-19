# Lane 16P-R18B — adversarial on round 17's changes: the f008 and apply bars, the drivers' screenshots, the owner's five-option menu, the re-arm's read-back, the primaries pulled under the trio, and the kill rule's stops (Phase 16, round 18)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR18_common_brief.md`,
which is the only working-tree file you may read, apart from round 17's sources named in it.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round18/lane16PR18B/`.

Your entry point is **round 17's findings against what was done with them, and what lands next**.

1. **Did round 17 get answered?** Read the round-17 report archive in full. For every MAJOR, MINOR and NIT in it, say
   whether round 17's pass (`util/ad-hoc/2026-10-29_phase16_ledger_round17_corrections.py`), or a change outside it in
   `git diff a2c5572e 8471c092`, took it, took it in part, or left it, and whether round 17's record (the last entry of
   Phase 16's Consensus record, its "Recorded, not changed" and "Not taken" included) says so truly. Judge each form
   taken differently from the one proposed, and name any finding taken wrongly and any new error a correction
   introduced.
2. **The `f008` and `apply` bars, and the screenshots.** h1025's G-TMP step now bars `e2e_p1wave_redrive.py --step f008`
   while the trio or a leg is up, whichever canopy it drives, and `e2e_m16_glow_instrument.py apply` on the canopy
   primary or a leg's worktree; the kill lists of item 29, h1025 and O13 now name the `f008` step.
   - Is each bar stated alike wherever the artifact tells a reader what not to run, and does any text still read
     "against the trio" alone?
   - Read every undated `e2e_*` driver and instrument at `c5350c98` (`main` has not touched them since): does any other
     step, mode or default kill, restart or signal a trio or leg process, edit a served checkout, or write under `/tmp`
     although its run names the variables the step lists? Give each one's line, and say whether a run against the
     trio after O13's relaunch would reach it.
   - The screenshots: does every driver that saves one through `e2e_f027_redrive.py`'s `shot` now have its directory
     named, and does any save one another way?
3. **The owner's menu, now five options.** In h1025's G-TMP step: is each option one the code and the artifact's own
   rules allow as worded (the first now bound to item 29's guard-directory rule and the step's outputs rule), is
   "the fixed run dir, as #2360's follow-up 2 says, with the trio relaunched in `e2e-trio-2026-09-22` as O13 says"
   what #2360's §10 and follow-up 2 at `96c54b9f` say, and is any option still missing? O13 now points at that step
   by its file name: is that pointer, and the recording rule (#2360's follow-up 2 while it is open, a follow-up issue
   once it has merged), stated alike in O13, h1025, item 29 and the PR body draft, or absent where a reader needs it?
4. **The re-arm's read-back.** h1025 now reads the request back with `gh pr view 2360 --json autoMergeRequest` and the
   same `--repo`, expecting `mergeMethod` `SQUASH`, a `commitHeadline` that is still the PR's title with `(#2360)`, and
   the file's text as `commitBody`. From `gh pr view --help` (its JSON fields) and a read of #2360's stored request
   now (a GET; change nothing): does that read give those three fields, and is each expectation right? Is the step's
   order (disarm, re-arm, read back, then push the figures, the **Last Updated** and the baseline) one a reader can
   follow without a merge slipping in between?
5. **The primaries pulled under the trio.** h1025's Git state, the ledger's item 37, O13 and C6 now say the three
   primaries were pulled while the trio ran, before round 16's freeze, with no actor recorded. Re-derive each figure
   (the times, the shas, 26 / 16 / 14 and 13 / 6 / 6, `9bffaba1` and `05c13d5`) from the reflogs and the ledger, and
   judge each claim: "a restart under O13 would load the pulled code" (for the data service too, whose working
   directory is `/tmp/juniper-e2e`), "before round 16's freeze", and "the trio's canopy and cascor still serve the
   modules they imported on 2026-09-22". Are the four places consistent with each other and with the ledger's Phases 7
   and 8? Does any other statement of what the trio runs or loads still read as before?
6. **The kill rule's stops.** The exception now carries two pid stops in item 29, h1025 and O13: a listener
   `ss -ltnpH` still shows on a held port after `--down`, and one of the three old pids or cascor's two noted children
   still alive a minute after it. Are the three statements consistent with each other and with the stop steps they
   summarise, and does any place that states the kill rule still forbid a stop the exception allows?
7. **The handoff chain, the records and the landing.** Check h1025's Supersedes line (eleven round handoffs), recipe
   and Changed list, and the PR body draft's Files, against `git diff --name-only f694a450 8471c092`; round 18 runs from
   the same handoff as round 17, so say what the recipe and round 18's record must say of it. Check round 17's record
   and the archive record's Round 17 section against round 17's sources. canopy `main` is `18a49c85` and juniper-ml
   `main` `56697c4d`: does any statement still give an older head as current? Does anything on either `main`, or in
   an open PR or issue, touch a path this branch changes or make a statement in it false? For each such statement,
   say whether it is dated (true as of its date) or stated as current, and give the fix only for the latter.
