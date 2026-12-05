# Lane 16P-R19A — replay and re-derivation of round 18's generated pass, its template's assembly, records, probes and its two hand edits (Phase 16, round 19)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR19_common_brief.md`,
which is the only working-tree file you may read, apart from round 18's sources named in it, round 17's
`tmp/phase16-round17/` (read-only) and the handoff it names.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round19/lane16PR19A/`.

Your entry point is **round 18's pass, the template assembly and generator that wrote it, the records the pass writes
(round 18's record is the last entry of Phase 16's Consensus record), round 18's archived probes and orchestrator
scripts, and the two hand edits the freeze carries**. Show that each does what it says, and that every figure round
18 introduces is true.

1. **Replay the pass.** Materialise `8471c092`'s copies of the 6 files it touches in a scratch tree, run
   `git show 7b300397:util/ad-hoc/2026-10-29_phase16_ledger_round18_corrections.py` there from the tree's root, and
   compare each result byte for byte with `7b300397`'s copy. Say whether its docstring and `--check` are accurate, and
   whether its list of what lies outside the pass is complete against `git diff --name-only 8471c092 7b300397`.
2. **The template and the generator.** Run `git show 7b300397:util/ad-hoc/2026-10-29_phase16_r18_o_r18_build_template.py`
   in a scratch copy on copies of `tmp/phase16-round18/orch/template_{head,mid,tail}.txt`, with `982 1,699 0`: does it
   reproduce `tmp/phase16-round18/orch/pass_r18_template.py.txt` byte for byte? Then run
   `git show 7b300397:util/ad-hoc/2026-10-28_phase16_r15_o_gen_pass_r15.py` in a scratch copy on copies of
   `r18_spec.txt` and that template against your `8471c092` tree. Does it reproduce the frozen pass byte for byte, and
   does it copy each old text from its file byte for byte? Run `…_r15_o_word_diff.py` on each changed file: did any
   rewrap change a word other than those the spec's phrases change (a dropped, doubled or reordered word, a changed
   backtick or punctuation)? The generator prints each window's range as it grew (in `8471c092`'s line numbers); the
   hunks of `git diff -U0 8471c092 7b300397` show where they landed. Did any rewrap change a line's indentation, or
   break a list item, a table row or a code span? The spec's `EXACT` blocks are wrapped by hand, and the generator
   checks no width in them: judge each one's wrap yourself. Print windows with
   `util/ad-hoc/2026-10-28_phase16_r15_o_show.py` (the Read tool hides indentation).
3. **Re-derive every figure, quote and source line the pass adds.** The pass's docstring lists its sources:
   - at `c5350c98`: `e2e_f039_relaunch_canopy.bash:37`, `:45`, `:60-73`, `:93`, `:99`, `:102-116`;
     `e2e_f039_rebuild_instrument.py:58`, `:99`, `:118-122`, `:204-206`; `e2e_f039_topoprobe_instrument.py:71`, `:78`,
     `:147`, `:196-202`, `:305-307`; `e2e_seg13_modals_driver.py:50-51`, `e2e_seg14_snapshots_driver.py:61-62`,
     `e2e_w6_dataset_driver.py:45-46`; `e2e_f037_render_census.py:229`; `e2e_p1wave_redrive.py:1064`;
   - the trio's canopy: what its fds 1 and 2 name (`readlink`), the `flags:` line of its `/proc/<pid>/fdinfo/1` and
     `/2` (you may read those two lines for that one pid; print only the flags), and whether
     `/tmp/juniper-e2e/juniper-canopy.pid` exists (`test -e` only);
   - that #2360's stored auto-merge request holds an `authorEmail`: print only a boolean
     (`gh pr view 2360 --repo pcalnon/juniper-ml --json autoMergeRequest --jq '.autoMergeRequest | has("authorEmail")'`);
   - gate G5's 83 files with the rewrite tool's marker and three with a hand edit's, and the totals the pass gives
     (86 probes: 70, 13, 2 and 1);
   - the round-16 handoff's `:114` and `:149`, and `tmp/phase16-round12/orch/`.

   Then the record's figures: the PR's 982 paths (`git diff --name-only f694a450 7b300397`), the link check's 1,699
   files (`tmp/phase16-round18/r18_linkcheck.txt`), the 23 + 1 + 3 archived files, the 5,235 excluded, 5,213 recognised
   by content and 22 not, and their split by blob id, 20 / 1 / 1 (`r18_unrecognised_by_blob.txt`); the 1 alert in 1
   file; the 6 G-TMP lines in 3 files; the 724 archived probes the record gives at `8471c092` (182 and 542), and
   how many there are at `7b300397` (751, 182 and 569, by the orchestrator's count).
4. **The two hand edits.**
   - `util/ad-hoc/2026-10-29_phase16_r18_a_p18_markers_emails.py`: rebuild it from its source
     `tmp/phase16-round18/lane16PR18A/p18_markers_emails.py` under the archiver's header. Is the PuTTY marker's split
     by `+` the only other difference, is the string's value unchanged (evaluate both), and is the header line that
     says so true? Read the ten markers of pre-commit's `detect-private-key` (pre-commit-hooks `v6.0.0`, the
     revision `.pre-commit-config.yaml` pins) from pre-commit's cached copy under `~/.cache/pre-commit/`, read-only
     (several revisions are cached; its `db.db` maps each `repo*` directory to its repository and revision): does any
     of the 27 new archived files, or any file round 18 added, hold one whole?
   - `util/ad-hoc/2026-10-29_phase16_r17_o_r17_build_common_brief.py`, whose edit script is now archived as
     `…_r17_o_g5_hand_edit_brief_builder.py`: is that archive its source
     `tmp/phase16-round17/orch/g5_hand_edit_brief_builder.py` under the archiver's header and nothing else? Run the
     archived script on a scratch copy of the builder's pre-edit text (rebuilt from
     `tmp/phase16-round17/o/r17_build_common_brief.py` under the archiver's header), never on a file in the
     repository: does it produce the archived builder byte for byte, and does the archive record's Round 17 and Round
     18 sections describe it truly?
5. **Two hand-wrapped texts.**
   - h1025's #2360 state read, an `EXACT` block wrapped by hand (`:118-125` at `7b300397`): does its paragraph keep
     its indentation and width, does any code span break across a line, and would a reader following it produce a
     command whose output holds no email address? Say exactly which `--jq` its words give.
   - The PR body draft's two lines split in round 18 (`:22-23` and `:51-52` at `7b300397`): does each continuation
     render inside its list item, does a code span break across the split, and is the joined text word for word the
     text the pass's spec gives?
6. **Round 18's probes and archive.** Each of the 27 new archived files (`…_r18_{a,b,o}_*.py` and
   `…_r17_o_g5_hand_edit_brief_builder.py`) compiles; the prescreen
   (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on them. Each lane probe rebuilds from its source
   (`tmp/phase16-round18/lane16PR18A/`, `…/lane16PR18B/`) under the archiver's header, with no other edit than the
   CodeQL fixer's (lane `a`'s `p04`) and the hand edit (lane `a`'s `p18`), and each lane-`o` file from
   `tmp/phase16-round18/o/`. Check `probe_archive_runs.md`'s Round 18 section against the run outputs: 23 / 0 / 5,235 /
   0, 5,213 by content and 22 not, the 22's split, the fixer's 1 alert, the 6 G-TMP lines at the lines it names (with
   #2360's checker at `96c54b9f` run with `--root` and that head's baseline), 1 / 0 / 5 / 0 for round 17's hand-edit
   script (`tmp/phase16-round18/o17/`) and 3 / 0 / 0 / 0 for lane `o`. Does any archived header in `7b300397` name a
   `/tmp` path the record does not account for?
7. **Shape.** Count the cells of every table row in the 6 files against each table's header. Report every line round
   18 added that is over 512 characters, over 118 in the ledger, h1025 or the archive record, or over 140 in the
   parent; for each, say whether it came from a generated window or an `EXACT` block, and whether round 18's width
   gate (`tmp/phase16-round18/r18_added_lines.txt`, `r18_added_lines_parent.txt`) saw it as it was frozen. Report any
   added line with an odd count of backticks, and any line round 18 added that breaks a sentence over a line shorter
   than its paragraph's wrap without cause.
8. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <7b300397's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
