# Lane 16P-R28B — adversarial on round 27's changes: O13 and C6 with the owner's answer of 2026-11-06, round 26's record and the archive record's Round 26 section as corrected, item 29's `.sha` time, h1025's `origin/main` and its bar's cite, the G5 account at 97, the four banners, the records, the pre-freeze HEAD move and the landing (Phase 16, round 28)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR28_common_brief.md`,
which is the only working-tree file you may read, apart from round 27's sources named in it, the trio's log copies'
`MANIFEST.tsv` and `README.md` it names, and the handoffs it names.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round28/lane16PR28B/`.

Your entry point is **round 27's findings against what was done with them, what round 27's own changes now state,
and what lands next**. Line numbers below are `c5e1a1bb`'s.

1. **Did round 27 get answered?** Read the round-27 report archive in full. For every MAJOR, MINOR and NIT in it, say
   whether round 27's pass (`util/ad-hoc/2026-11-06_phase16_ledger_round27_corrections.py`), or a change outside it in
   `git diff bec1f529 c5e1a1bb`, took it, took it in part, or left it, and whether round 27's record (the last entry
   of Phase 16's Consensus record, its "Recorded, not changed" and "Not taken" included) says so truly. Judge each
   form taken differently from the one proposed: Lane 16P-R27A's MINOR 1, taken in round 26's record as "but for two
   figures, the second found in round 27"; Lane 16P-R27B's MINOR 1, whose owner question was asked and answered
   before the pass, taken with that answer; its NIT 2, taken without naming an actor for the pulls; its NIT 6, the
   P3-05 clause cited to "the owner's answer of 2026-11-01; round 25"; its NIT 7, whose "111–116" the record gives as
   106 to 118 and 111; and Lane 16P-R27A's NIT 2, fixed at h1025's bar while the item's other `(:647)`, in the
   sentence "it runs `e2e_canopy_leg_restart.bash` (`:647`)", was left as it reads. Round 27 also wrote text no lane
   asked for (its record's "Since the freeze", "The owner's answer of 2026-11-06" and "The orchestrator's own
   findings"; r25rp's banner's "#2415, the last recording O13's ruling", qualified; the r27rp banner; the archive
   record's Round 27 section; its "Recorded, not changed" items on round 25's record's two statements in the plan's
   wording, the report archive's two over-width lines and two split code spans; h1025's Supersedes line, now naming
   twenty-four handoffs, its recipe and its Changed list; the PR body draft's Files): judge those as hard. Name any
   finding taken wrongly and any new error a correction introduced.
2. **O13 and C6.** The common brief's "Since the freeze" quotes the owner's question of 2026-11-05 and the chosen
   option verbatim, with the options not chosen. Check the parent's C6 (`HANDOFF_2026-10-03_canopy-consolidated.md`,
   `:509-518`) and O13 (its "Answered in part again on 2026-11-01" sentence and its "Still open" list, `:556-570`)
   against that text and the consolidated plan at `8d553b41` (`:613`, `:817`, `:1065`, read by `git show`): do they
   give the four primaries as ruled, the canopy primary as open by the owner's answer, and the plan's narrowing as
   owed to the plan's arc, and no more? Is "in wider words than the question's" a fair account of the plan's three
   places? Search the claim, not one phrasing: does any living statement in the freeze still say the plan records the
   ruling unqualified, call the canopy primary's pull ruled, or leave the 2026-11-06 answer out where it bears?
3. **Round 26's record and the archive record's Round 26 section, as corrected.** Round 27 changed round 26's record
   in place: its re-derivation now "but for two figures, the second found in round 27"; "nine comments" now eight;
   C6's "whether to restart the trio"; "round 24's ten" blob listings; lane `o`'s first archive; the G-TMP lines'
   `:63`; and round 25's record's `:16083` recorded as history. And the archive record's Round 26 section: lane `o`
   archived twice, with the first label's 469 characters, the first header line at 531, the other header lines at 106
   to 118 and 111, and the freeze message's "every header line at 531". Check each against round 26's sources
   (`tmp/phase16-round26/orch/o_archive_first/`, `tmp/phase16-round26/o/`, round 25's pass at `bec1f529`, round 26's
   lane `b` probes): is each now true, and does any correction rewrite what round 26 did rather than record it?
4. **Item 29, the G-TMP step and the bar.** Item 29 (the ledger and h1025's Legs bullet) now gives the `.sha` file as
   written "just after the launch (`:115`), as a rule within a second after `build_date`, though the launcher bounds
   neither that gap nor `build_date` itself, which `:109` keeps from an inherited `JUNIPER_CANOPY_BUILD_DATE`": check
   it against `util/ad-hoc/2026-09-04_canopy_verify_instance.bash` (`:104-118`, `:150-155`), and the two files' texts
   against each other, word for word where they should agree. h1025's G-TMP step now says `origin/main` "moves only
   when something here fetches or pulls (as the pulls of 2026-11-04 at 01:21:42Z and 09:16:01Z did)": check it
   against this repository's `origin/main` reflog (read as a file). h1025's bar now places `(:647)` after
   `e2e_p1wave_redrive.py`'s `f008` step: check p1wave (`:638-650`), and say whether the item's other `(:647)` reads
   as p1wave's line or the restart script's.
5. **The G5 account at 97.** h1025's G5 paragraph, the ledger's Instruments, the PR body draft, round 27's record and
   the archive record's Round 27 section: do they agree with each other and with the markers at `c5e1a1bb` (90 by the
   tool, 7 by hand), and do the lines they give for round 27's two rewrites (as written, as archived, as rewritten)
   hold?
6. **The pre-freeze HEAD move.** The common brief reports three entries in the juniper-ml primary's HEAD reflog on
   2026-11-06 between 09:54:15Z and 09:55:01Z, before the freeze, which round 27's record does not give. Re-derive
   them (read the reflog as a file; read the commit with `git log -1 --format='%h %G? %cI %s' 3c6158a3` in this
   worktree, which shares the repository's objects). Which statements in the freeze do they make false (round 27's
   record's "no primary's HEAD moved after round 26's record's 22:55:02Z checkout", its "again at 10:10Z", r27rp's
   banner's "its other facts since the freeze still held then", and any other), and what exact replacement text
   would make each true?
7. **The banners.** The four banners round 27 wrote or changed (r25rp's, r25f's and r26rp's in the pass; r27rp's
   outside it): is each true at its date, is anything overtaken left in the present tense, and do their statements
   on O13, the comment count, the open PRs and the primaries agree with O13, C6 and round 27's record?
8. **The records, the citations and the landing.** Check round 27's record and the archive record's Round 27 section
   against round 27's sources: is each now true, and does none rewrite what an earlier round did? Grep `c5e1a1bb`'s
   files for every line number the artifact cites into a file round 27 changed: does each still point at what it
   names, or is it dated? Check h1025's Supersedes line (twenty-four round handoffs), recipe and Changed list, and
   the PR body draft's Files, against `git diff --name-only f694a450 c5e1a1bb`. Then read h1025's Remaining step 1
   (the landing) as the next session will run it on `main` (`8d553b41` at the launch): is every step runnable in its
   order, does any step depend on a fact that has moved since the freeze, and does it land the branch's unsigned
   local commits, 1,466 paths with the ledger alone and last, in a form that `required_signatures` admits?
