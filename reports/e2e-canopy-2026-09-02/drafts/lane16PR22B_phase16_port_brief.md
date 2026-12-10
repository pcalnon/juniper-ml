# Lane 16P-R22B — adversarial on round 21's changes: the trio-stop copies' retention, the bar on the drivers' defaults and the menu, the reply and the stop, `diff -q -Z`, items 25 and 28 and the legs' backends, the texts once written for a live trio, O13 and its pulls' sweeps, the demo legs' copy, the records, the banners and the landing (Phase 16, round 22)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR22_common_brief.md`,
which is the only working-tree file you may read, apart from round 21's sources named in it, the trio's log copies'
`MANIFEST.tsv` and `README.md` it names, and the handoffs it names.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round22/lane16PR22B/`.

Your entry point is **round 21's findings against what was done with them, what round 21's own changes now state,
and what lands next**.

1. **Did round 21 get answered?** Read the round-21 report archive in full. For every MAJOR, MINOR and NIT in it, say
   whether round 21's pass (`util/ad-hoc/2026-11-01_phase16_ledger_round21_corrections.py`), or a change outside it in
   `git diff 5c27a3a6 1b79662c`, took it, took it in part, or left it, and whether round 21's record (the last entry of
   Phase 16's Consensus record, its "Recorded, not changed" and "Not taken" included) says so truly. Judge each form
   taken differently from the one proposed (Lane 16P-R21B's MINOR 2, narrowed; its MAJOR 2, carried also into the
   round-14 and round-15 banners), and name any finding taken wrongly and any new error a correction introduced.
   Round 21 also changed text no lane asked for (O13's sentence on the pulls' sweeps, the demo legs' copy and its
   texts, the round-18 banner's `CANOPY_SRC_DIR` clause, its record's "orchestrator's own findings"): judge those as
   hard.
2. **The trio-stop copies' retention.** O13, item 29 and h1025's kill paragraph now give the owner's ruling of
   2026-10-26 in four conditions. Check each against §6 of #2360's convention doc at `96c54b9f` and against the
   copies' own `README.md`. Do the three places agree, and does each name truly who cites the copies? Does any other
   copy the artifact keeps (the demo legs' copies among them) need the same rule stated?
3. **The bar on the drivers' defaults and the menu.** h1025's G-TMP step now bars adding the defaults to #2360
   "before the owner has ruled where they point"; six round banners and the round-21 handoff's step 4 say the same in
   their own words. Check them against each other, against O13's "rule where they point, now or with a restart", and
   against #2360's convention doc §10 and PR body (its follow-up 2) at `96c54b9f`. Does every menu option still read
   correctly with no relaunch (option 1's new condition among them)? Is anything in the artifact still waiting on a
   relaunch that need not, or does any banner now claim more than its handoff held?
4. **The legs, the drivers and items 25 and 28.** h1025's step 4, its item 35 text, item 35 and A4 now name each
   leg's backend URLs, and the G-TMP step's outputs rule names p1wave's cascor; h1025 and O13 now qualify "no stack
   runs where these defaults point" with the legs and the premerge leg. Check them against the launcher's `:77-78`,
   `e2e_p1wave_redrive.py:84` and `:742`, `e2e_f037_ab_premerge_leg.bash:27`, `:29-30` and `:32`, the four legs (`ss`,
   the two variables of `/proc/<pid>/environ` the common brief allows, their logs by `stat` only), and every
   undated `util/ad-hoc/e2e_*` driver's defaults. Are items 25 and 28 now runnable as stated? Does any driver default
   still point at a live leg unnamed?
5. **The reply, the stop and the notice.** Check round 20's record's new account of the reply and the stop, O13's
   "the stopping session will not `--up` it (its notice of 08:22:46Z)" and the round-20 handoff's banner against the
   stopping session's handoff on `main` (`:31`, `:35`), its notice (the transcript record the common brief allows) and
   the copies' `README.md`. Does each say no more than its source?
6. **The pulls' sweeps.** O13 now says each date's pulls of 2026-10-26, -29 and -30 came in one sweep of this host's
   primaries within two minutes, juniper-ml's first, nine, eight and five repositories, with times. Re-derive from each
   repository's `.git/logs/HEAD` (as the common brief allows): the counts, the times, the order, and whether "one
   sweep" and "this host's primaries" say more than the reflogs show.
7. **The demo legs' copy.** Item 29 and h1025's Legs bullet now say the copy was made on 2026-11-01 at 18:10:24Z,
   checked with `cmp -s` (and by sha256, in the ledger), and that neither source goes before 2026-11-11. Check by
   `stat` and `sha256sum` of the copies and `stat` alone of the sources (never read them), and by
   `/usr/lib/tmpfiles.d/tmp.conf` and `man tmpfiles.d`. What is still owed at each leg's last stop, and does any other
   place (the PR body draft, O13, the round handoffs' "Owed by 2026-11-06" lines) now state something false?
8. **The records, the citations and the landing.** Check round 21's record and the archive record's Round 21 section
   against round 21's sources, and round 21's corrections to round 20's and round 19's records against the round-21
   reports: is each now true, and does none rewrite what an earlier round did? Grep `1b79662c`'s files for every line
   number the artifact cites into a file round 21 changed: does each still point at what it names, or is it dated?
   Check h1025's Supersedes line (fifteen round handoffs), recipe and Changed list, and the PR body draft's Files,
   against `git diff --name-only f694a450 1b79662c`, and the parent's sections round 21 changed against both lists.
   Does any statement give an older head as current (juniper-ml `main` is `117d20d5`, canopy `main` `63fe4b6d`)? Does
   anything on either `main`, or in an open PR or issue (juniper-ml#2396 and #2397 among them), touch a path this branch
   changes or make a statement in it false? For each such statement, say whether it is dated or stated as current,
   and give the fix only for the latter.
