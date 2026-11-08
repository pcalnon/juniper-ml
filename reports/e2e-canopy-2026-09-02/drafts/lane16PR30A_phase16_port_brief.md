# Lane 16P-R30A — replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane `o`, its hand-archived gate script and one-off, and banners (Phase 16, round 30)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR30_common_brief.md`,
which, with this brief and r29f, are the only working-tree files you may read, apart from round 29's sources named
in it, rounds 19 to 28's `tmp/phase16-round19/` to `tmp/phase16-round28/` (read-only), the trio's log copies'
`MANIFEST.tsv` and `README.md` it names, and the handoffs it names. Beyond the common brief's transcript allowance,
you may read, by a script of your own, the `type` and `timestamp` keys and the line numbers of the records (nothing
else) of two more transcripts, to check the lines rounds 28 and 29's records cite in them:
`~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/ff40b833-34bb-46d5-8cb1-54cb2783c64d.jsonl`
and
`~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-moonlit-noodling-papert/61859b4a-13c4-4a05-a074-9e8f8e659d96.jsonl`.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round30/lane16PR30A/`.

Your entry point is **round 29's pass, the spec builder, its test, the fill, the template assembly and generator that
wrote it, the rules that wrapped and grew its windows, the records the pass writes (round 29's record is the last
entry of Phase 16's Consensus record, and the archive record's Round 29 section, with round 28's one-off's entry at
the end of its Round 28 section), round 29's archived probes, orchestrator scripts, hand-archived gate script and
one-off, and the four banners round 29 wrote or changed**. Show that each does what it says, and that every figure
round 29 introduces is true. Several of the items below put to you a call the orchestrator of round 29 made: judge
each.

1. **Replay the pass.** Materialise `2c433c1b`'s copies of the 8 files it touches in a scratch tree, run
   `git show 63129d40:util/ad-hoc/2026-11-07_phase16_ledger_round29_corrections.py` there from the tree's root, and
   compare each result byte for byte with `63129d40`'s copy. Run it a second time: does it refuse? Say whether its
   docstring and `--check` are accurate, whether its docstring names each change's source truly, and whether its list
   of what lies outside the pass is complete against `git diff --name-only 2c433c1b 63129d40`.
2. **The spec builder, its test, the fill, the template and the generator.** In a scratch root that holds
   `2c433c1b`'s 8 files at their paths, copies of `tmp/phase16-round29/orch/`'s inputs
   (`r29_src_{h1025,ledger,parent,rest}.txt`, `r29_{record,archive}_src.txt`, `template_{head,tail}.txt`,
   `template_doc_src.txt`, `template_mid_consts.txt`) at the same relative paths, round 19's
   `tmp/phase16-round19/o/r19_wrap_items.py` and `r19_wrap_spans.py`, and `63129d40`'s copies of the generator, of
   `…_r29_o_r29_spec_build.py` (as `tmp/phase16-round29/o/r29_spec_build.py`), of `…_r29_o_r29_wrap_q.py` (as
   `tmp/phase16-round29/o/r29_wrap_q.py`) and of `…_r29_o_r29_build_pass.py`, run the build with `1,633 1,758 42 0`.
   Does it reproduce `r29_spec.txt`, `pass_r29_template.py.txt`, `r29_{record,archive}_wrapped.txt`,
   `template_doc_wrapped.txt`, `r29_build_stdout.txt` and the frozen pass byte for byte? The orchestrator's call:
   after `…_r29_o_r29_move_tools.py` moved the copied pass tools one round on (32 replacements,
   `orch/r29_move_tools_stdout.txt`), it cut the build tool's file set by hand to the eight files the spec uses, so
   that the pass declares no unused constant. Does the archived build tool declare those eight and no other, does the
   pass declare and use each of them, and does the archive record say truly what was done by hand?
   - **The fill.** The record's and the archive section's sources are filled from templates
     (`r29_{record,archive}_src_tmpl.txt`) by the archived `…_r29_o_r29_fill_facts.py`. Take the values from the
     filled sources and the templates: does the tool, given them, reproduce both filled sources byte for byte, and
     does each value match what round 29's sources show (the final re-read's `pass_facts/r29_facts_final.txt`, the
     final sweep's `pass_facts/r29_ask_sweep_final.txt`, lane `o`'s label in `orch/r29_o_label.txt`, its archive's
     outputs in `o/` and its fixes in `orch/r29_o_codeql_fix.txt`)?
   - **The builder and its test.** Round 29's builder is round 28's with its docstring's round words moved and its
     paragraph on that move rewritten. Diff the two archived builders (`…_r28_o_r28_spec_build.py`,
     `…_r29_o_r29_spec_build.py`): did anything but the docstring change, and is the new paragraph true? Does
     `…_r29_o_r29_test_builder.py` test what its docstring says (T1, T2, T2b, T3 to T5)? Its T1 rebuilds round 28's
     spec from `c5e1a1bb`'s files in `tmp/phase16-round29/orch/tree_c5e1/`: do those equal `c5e1a1bb`'s, and would T1
     fail if a stop changed? Rerun the test from a scratch copy only (run in the worktree, it rewrites round 29's kept
     specs), and compare its output with `tmp/phase16-round29/orch/r29_test_builder_stdout.txt`; was that output kept
     before the first build (its file time against `r29_build_trial0.txt`'s)?
   - **The windows** (`r29_build_stdout.txt` lists them, at `2c433c1b`): the long reflows (h1025 `:501-514`, its Legs
     bullet, and `:702-710`, its Remaining step 7; the ledger `:16484-16504`, round 28's record's "Since the freeze",
     `:16575-16585`, its "Recorded, not changed", and `:16771-16798`, item 29; the parent `:564-605`, O13), the others
     (h1025 `:140-141` and `:776-783`; the ledger `:16325-16328`, `:16366-16374`, `:16391-16394`, `:16480-16483`,
     `:16518-16522`, `:16523-16534`, `:16567-16570`, `:16571-16574` and `:17022-17025`) and the banners' (r25f `:22`,
     r27rp `:3-17`, r28rp `:3-17`). For each: is its old text verbatim from its file, did it grow as the builder's
     docstring says, and does its new text hold exactly the old words with only the block's phrase pairs changed
     (`…_r29_o_r29_block_words.py` prints each block's changed words; round 29 kept no output of it, so run a scratch
     copy on `r29_spec.txt`)? Did any rewrap change a line's indentation, merge a list item, touch a table row, a
     fence or a heading, or split a code span? Is any short line left at a window's start or end where the next text
     fits, and do any two windows touch? Print windows with `util/ad-hoc/2026-10-28_phase16_r15_o_show.py` (the Read
     tool hides indentation).
   - **The appends.** Round 29's record rides on an `EXACT` block in the ledger (`+ R29_RECORD`), and round 28's
     one-off's entry and the Round 29 archive section on an `EXACT` block over the archive record's last two lines
     (`+ R29_ARCHIVE`): is each placed, spaced and terminated as its neighbours are, and is the one-off's entry in the
     section it belongs to? Were the record's, the archive section's and the docstring's figures filled before
     wrapping?
   - **The in-place changes** (`SUBLINES`, no rewrap; lines at `2c433c1b`): h1025's Supersedes line (`:11-34`) and its
     Changed list (`:816-817`), and the PR body draft's Files (`:44-45`). Are only the named phrases changed, and does
     each `\n` inserted start a line indented as its neighbours?
3. **The banners.** The new SUPERSEDED banner, outside the pass, of the round-29 reports-in handoff (r29rp;
   `tmp/phase16-round29/orch/banner_r29rp{,_q,_repl}.txt`), and the three the pass changes (r25f, r27rp and r28rp):
   does each reproduce by the builder's rule at 117 with its `> ` prefix, one space after `>`, and does r29rp equal
   its writer's version (`r29rp_before_banner.md`) with only its banner and one blank line inserted? The
   orchestrator's call: `o/r29_replace_lines.py` dropped the replacement's trailing blank line, a second replacement
   of line 14 (`orch/banner_r29rp_fix14.txt`) restored it, after an attempt on line 15 (`banner_r29rp_fix15.txt`) was
   refused by the tool's prefix check, writing nothing; the record says only that the handoff was bannered. Is the
   tool's defect real, did the repair leave exactly the writer's text plus the banner and one blank line, and should
   the record say more? Is every statement in the banners true at its date: the sessions and their transcripts' times
   and prompts (the common brief allows names, sizes, times, record types, and each plain-string prompt's time,
   length, compaction flag and approval phrase), each handoff's own times (`stat`), what was false when written, what
   was overtaken, and the merge approvals?
4. **Re-derive every figure, quote and source line the pass adds.** The pass's docstring lists its sources: the
   round-29 lanes' findings at `2c433c1b`; canopy#778 and canopy#788 (`gh api`) and what the canopy, cascor and data
   pulls of 2026-11-06 changed; `dashboard_manager.py`'s one hunk from `3f0fb949` to `af650373`; every primary's HEAD
   and `origin/main` reflog, read as files, for 2026-11-06 and 2026-11-07; the consolidated plan at `8d553b41`,
   `2fa15d25` and `303ccc0b` (`git show`); the transcripts' lines it cites (by records' types and times only); the
   file times it gives; the round-27 reports-in handoff at `c5e1a1bb`; the launcher's `:109`; the four legs' listeners
   and guards, and the trio's ports and guard directory; `main` at `303ccc0b`, its 100 commits and 337 paths since
   `f694a450` and their overlap with the branch; `git merge-tree` of `0b256139` with it; the open PRs' paths and those
   they share with #2360; the sibling `main`s; every session's AskUserQuestion answers (the common brief reports the
   sweep); and round 29's archive outputs, CodeQL fixes, G5 edit and scans, and the twelve excluded files no listing
   recognises. Then the record's figures: the PR's 1,633 paths (`git diff --name-only f694a450 63129d40`), the link
   check's 1,758 files (`tmp/phase16-round29/orch/r29_linkcheck.txt`), the 49 lane probes (29 and 20) and 42 + 0
   lane-`o` files, the 6,209 excluded (6,197 recognised by content and 12 not; by blob none a copy; ten byte copies of
   scratch files and two variants of the lane's own), the 5 predicted CodeQL alerts in 5 lane probes, the hand edit
   and the 5 fixes, the 5 in lane `o` and their fixes, the one G5 rewrite, no G-TMP line, the open PRs at the final
   re-read (89; 374 paths counted by PR, 108 distinct; 64 sharing eight of #2360's paths), and how many archived
   probes there are at `63129d40` (1,235 `.py` files at `2c433c1b`, 182 and 1,053, with four `.bash` besides: say what
   each part counts now). The orchestrator's call: pre-commit over all 1,633 PR paths ran with
   `--from-ref f694a450 --to-ref 318e5277`, a dangling `commit-tree` of the index (tree `ac815b6d`, the freeze's
   tree), since the shell guard refuses `xargs`; nothing references it. Does `318e5277` exist with that tree
   (`git cat-file`), does the run's output (`tmp/phase16-round29/orch/r29_precommit.txt`) cover the PR's paths, and
   does the record's account of the run say enough of how it was made?
5. **The G5 account.** Round 29 made one G5 rewrite. Count the G5 markers at `63129d40`: does every statement of the
   account give 98 (91 by the tool and 7 by hand), alike, and does any statement of it, or of the probes it counts,
   say otherwise?
6. **Round 29's probes, lane `o`, the gate script and the one-off.** Each of the 92 new archived `.py` files
   (`…_r29_{a,b}_*.py`, `…_r29_o_*.py` and `…_r28_o_r28_main_3_edits.py`) compiles, and the prescreen
   (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on them. Each lane probe rebuilds from its source
   (`tmp/phase16-round29/lane16PR29A/`, `…/lane16PR29B/`) under the archiver's header with only its recorded edits
   (the hand edit at `win_check` and the CodeQL fixer's in five files, their pre-fix copies in
   `tmp/phase16-round29/orch/pre_codeql/`; G5's in `reflogs`), and each lane-`o` file from `tmp/phase16-round29/o/`
   with only the fixer's edits in `agent_launches`, `ask_options`, `ctx`, `session_activity` and `session_cmds` (their
   pre-fix copies in `tmp/phase16-round29/orch/pre_codeql_o/`). The orchestrator's call: two lines of
   `r29_move_tools.py`, 740 and 718 characters, were split by an explicit `+` after lane `o`'s archive, in the source
   and the archived copy alike, the first form kept in `pre_codeql_o/`: does the archived body still equal the source,
   and do the split lines build the same strings? Is any script the orchestrator ran for round 29 missing from lane
   `o`, or any archived one not run? The gate script
   (`util/ad-hoc/2026-11-07_phase16_r29_o_r29_rebuild_and_gate.bash`): is it its source
   (`tmp/phase16-round29/o/r29_rebuild_and_gate.bash`) below its header, byte for byte, does its third header line
   name round 29, and does the pinned shellcheck pass it as archived (run it on a copy in your scratch)? The one-off
   (`util/ad-hoc/2026-11-07_phase16_r28_o_r28_main_3_edits.py`): is it `tmp/phase16-round28/orch/r28_main_3_edits.py`
   below its header, byte for byte, and are its header's round, lane and label true? Check `probe_archive_runs.md`'s
   Round 28 entry for the one-off, its Round 29 section and round 29's record against the run outputs. Read the ten
   markers of pre-commit's `detect-private-key` (pre-commit-hooks `v6.0.0`) from pre-commit's cached copy, read-only:
   does any file round 29 added hold one whole?
7. **Shape.** Count the cells of every table row in the 8 files and the new handoff against each table's header.
   Report every line round 29 added that is over 512 characters, over 118 in the ledger, h1025 or the archive record,
   or over 140 in the parent, and any added Markdown line, fences aside, with an odd count of backticks. Report any
   line round 29 added that breaks a sentence over a line shorter than its paragraph's wrap without cause. The
   orchestrator's call: the record's "Recorded, not changed" lists r29rp's title (`:1`, 530 characters), its short
   line `:71` and the code span split across `:40-41`, found by the new `…_r29_o_r29_short_lines.py`, which was
   validated against round 28's recorded r28rp lines (`pass_facts/r29_r29rp_shortlines.txt`): does the tool find every
   such line, and is the list complete? Then grep `63129d40`'s files for every line number round 29's pass and record
   cite: does each still point at what it names, or is it dated?
8. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <63129d40's ledger copied to scratch>`. Expect 86 /
   64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
