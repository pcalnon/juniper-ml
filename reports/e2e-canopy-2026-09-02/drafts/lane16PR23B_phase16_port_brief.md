# Lane 16P-R23B — adversarial on round 22's changes: O13's pulls, the relaunch bar, the trio-stop copies' retention and who cites them, the legs' control stream, the outputs rule's new drivers, the banners, the demo copies, the G5 account, the records and the landing (Phase 16, round 23)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR23_common_brief.md`,
which is the only working-tree file you may read, apart from round 22's sources named in it, the trio's log copies'
`MANIFEST.tsv` and `README.md` it names, and the handoffs it names.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round23/lane16PR23B/`.

Your entry point is **round 22's findings against what was done with them, what round 22's own changes now state,
and what lands next**.

1. **Did round 22 get answered?** Read the round-22 report archive in full. For every MAJOR, MINOR and NIT in it, say
   whether round 22's pass (`util/ad-hoc/2026-11-01_phase16_ledger_round22_corrections.py`), or a change outside it in
   `git diff 1b79662c 7be65215`, took it, took it in part, or left it, and whether round 22's record (the last entry of
   Phase 16's Consensus record, its "Recorded, not changed" and "Not taken" included) says so truly. Judge each form
   taken differently from the one proposed: the two lanes' MAJOR 1 merged into one text; Lane 16P-R22B's MINOR 1 with
   "the arc that made them included" and "appropriate" added; its MINOR 2 with `JUNIPER_CANOPY_CASCOR_WS_ORIGIN` added;
   its NIT 3's keeping carried into item 29 and h1025; its NIT 6 in h1025's outputs rule only. Round 22 also changed
   text no lane asked for (its record's "orchestrator's own findings" and "Recorded, not changed", among them the
   round-15 and round-16 handoffs' owner question; the round-22 handoff's banner; the G5 account moved to 91 by its
   own lane `o`): judge those as hard. Name any finding taken wrongly and any new error a correction introduced.
2. **O13's pulls.** O13 now gives each date's pulls by the HEAD reflogs of the eleven repositories directly under
   `Juniper/`, "which record only a pull that moved a HEAD". Re-derive from each repository's `.git/logs/HEAD` (as the
   common brief allows): the counts, the times, the order and the second-level claims ("four within one second",
   "cascor's and data's a second before canopy's and deploy's"), and whether O13 or round 21's corrected record says
   more than the reflogs show.
3. **The trio-stop copies' retention.** O13 now names the records that cite the copies and gives the owner's four
   conditions; item 29 and h1025's kill paragraph point at O13. Check the list against `git grep -l
   '2026-10-30-trio-stop'` at `7be65215` and at `main`'s `50d2b229`, the conditions against §6 of #2360's convention
   doc at `96c54b9f`, "the arc that made them" against who made the copies, and "their own `README.md` … which the
   ruling's four conditions replace" against the `README.md`. Item 29 and h1025's Legs bullet now keep the demo legs'
   copies "as the trio-stop copies are kept": is that rule sound for files outside any repository's `tmp/`, and does
   any other copy the artifact keeps need it stated?
4. **The relaunch bar.** Round 22 bannered the round-16 handoff's step 5. Sweep every handoff in the freeze, the
   parent, h1025, the ledger and the PR body draft with each paragraph joined, not line by line: is any bar on the
   drivers' defaults, or any other owed action, still waiting on "the stack's next relaunch" unflagged?
5. **The legs' control stream.** Item 35, h1025's item 35 and A4 now say a leg's stack must be started with the leg's
   origin in `JUNIPER_E2E_CASCOR_WS_EXTRA_ORIGINS`. Check against `util/isolated_stack.bash` (`:60-66`, `:128` and how
   cascor reads the allowlist), the launcher `util/ad-hoc/2026-09-04_canopy_verify_instance.bash` (`:79-91`, its
   comment and its `JUNIPER_CANOPY_CASCOR_WS_ORIGIN` default) and F-E2E-008. Is the stated remedy runnable as written,
   for a stack started before the leg and for one started for it? Is the text about `JUNIPER_CANOPY_CASCOR_WS_ORIGIN`
   true, and does any listed drive in fact depend on the control stream?
6. **The outputs rule's new drivers.** h1025's G-TMP step now names `e2e_f039_await_cascade.bash`'s and
   `e2e_poll_status.py`'s targets and `e2e_seg16_dataset_driver.py`'s demo canopy. Check each against its source, and
   every undated `util/ad-hoc/e2e_*` driver's defaults against the rule: does any default still point at a live leg or
   at the stopped trio, unnamed?
7. **The banners and the copies.** Check the round-18 banner's O13 question, the six banners' "copy … made" sentence,
   the round-21 handoff's banner and the round-22 handoff's banner against their sources: the common brief's
   transcript times, the round-22 handoff's writer's copy (`stat`), the demo copies (`stat` and `sha256sum` of the
   copies, `stat` alone of their sources), `/usr/lib/tmpfiles.d/tmp.conf` and `man tmpfiles.d`. Does any banner claim
   more than its handoff held, or leave a statement in its handoff that a reader must not follow?
8. **The records, the citations and the landing.** Check round 22's record and the archive record's Round 22 section
   against round 22's sources, and round 22's corrections to round 21's and round 20's records against the round-22
   reports: is each now true, and does none rewrite what an earlier round did? Grep `7be65215`'s files for every line
   number the artifact cites into a file round 22 changed: does each still point at what it names, or is it dated?
   Check h1025's Supersedes line (sixteen round handoffs), recipe and Changed list, and the PR body draft's Files,
   against `git diff --name-only f694a450 7be65215`, and the G5 account (91) in all three of its statements. Does any
   statement give an older head as current (juniper-ml `main` is `50d2b229`)? Does anything on either `main`, or in an
   open PR or issue (juniper-ml#2396, #2360 and #2271), touch a path this branch changes or make a statement in it
   false? For each such statement, say whether it is dated or stated as current, and give the fix only for the latter.
