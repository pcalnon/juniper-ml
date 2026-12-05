# Lane 16P-R28A — replay and re-derivation of round 27's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane `o` (archived twice), its hand-archived gate script and banners (Phase 16, round 28)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR28_common_brief.md`,
which is the only working-tree file you may read, apart from round 27's sources named in it, rounds 19 to 26's
`tmp/phase16-round19/` to `tmp/phase16-round26/` (read-only), the trio's log copies' `MANIFEST.tsv` and `README.md` it
names, and the handoffs it names.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round28/lane16PR28A/`.

Your entry point is **round 27's pass, the spec builder, its test, the template assembly and generator that wrote
it, the rules that wrapped and grew its windows, the records the pass writes (round 27's record is the last entry of
Phase 16's Consensus record, and the archive record's Round 27 section), round 27's archived probes, orchestrator
scripts (archived twice) and hand-archived gate script, and the four banners round 27 wrote or changed**. Show that
each does what it says, and that every figure round 27 introduces is true.

1. **Replay the pass.** Materialise `bec1f529`'s copies of the 8 files it touches in a scratch tree, run
   `git show c5e1a1bb:util/ad-hoc/2026-11-06_phase16_ledger_round27_corrections.py` there from the tree's root, and
   compare each result byte for byte with `c5e1a1bb`'s copy. Run it a second time: does it refuse? Say whether its
   docstring and `--check` are accurate, whether its docstring names each change's source truly (Lane 16P-R27A's
   NIT 4), and whether its list of what lies outside the pass is complete against
   `git diff --name-only bec1f529 c5e1a1bb`.
2. **The spec builder, its test, the template and the generator.** In a scratch root that holds `bec1f529`'s 8 files
   at their paths, copies of `tmp/phase16-round27/orch/`'s inputs (`r27_src_{h1025,ledger,parent,rest}.txt`,
   `r27_{record,archive}_src.txt`, `template_{head,tail}.txt`, `template_doc_src.txt`, `template_mid_consts.txt`) at
   the same relative paths, round 19's `tmp/phase16-round19/o/r19_wrap_items.py` and `r19_wrap_spans.py`, and
   `c5e1a1bb`'s copies of the generator, of `…_r27_o_r27_spec_build.py` (as
   `tmp/phase16-round27/o/r27_spec_build.py`), of `…_r27_o_r27_wrap_q.py` (as `tmp/phase16-round27/o/r27_wrap_q.py`)
   and of `…_r27_o_r27_build_pass.py`, run the build with `1,466 1,748 29 0`. Does it reproduce `r27_spec.txt`,
   `pass_r27_template.py.txt`, `r27_{record,archive}_wrapped.txt`, `template_doc_wrapped.txt`, `r27_build_stdout.txt`
   and the frozen pass byte for byte?
   - **The builder and its test.** Round 27's builder is round 26's with its docstring's round words moved and the
     paragraph that accounts for the move rewritten (Lane 16P-R27A's NIT 8). Diff the two archived builders
     (`…_r26_o_r26_spec_build.py`, `…_r27_o_r27_spec_build.py`): did anything but the docstring change, and is the new
     paragraph true? Does `…_r27_o_r27_test_builder.py` test what its docstring says (T1 to T5)? Its T1 rebuilds round
     26's spec from `1956d8d9`'s files in `tmp/phase16-round27/orch/tree_1956/` and compares every window's stop with
     round 26's build output: do those files equal `1956d8d9`'s, and would T1 fail if a stop changed? Its T2 carries
     the `max end` check that its T1 carried in round 26's test: does it? Rerun the test from a scratch copy and
     compare its output with `tmp/phase16-round27/orch/r27_test_builder_stdout.txt`.
   - **The windows** (`r27_build_stdout.txt` lists them, at `bec1f529`): the long reflows (h1025 `:162-188`, the
     G-TMP step; h1025 `:494-506` and the ledger `:16469-16497`, item 29; the parent `:562-594`, O13), the others
     (h1025 `:82-92`, `:136` and `:514-516`; the ledger `:14240-14246`, `:16191-16194`, `:16207-16213`,
     `:16230-16243`, `:16247-16250` and `:16276-16286`; the parent `:512-518`; the archive record `:946-949` and
     `:978-984`) and the banners' (r25rp `:3-14`, r25f `:3-19`, r26rp `:3-13`). For each: is its old text verbatim
     from its file, did it grow as the builder's docstring says, and does its new text hold exactly the old words with
     only the block's phrase pairs changed (`…_r27_o_r27_block_words.py` prints each block's changed words; its output
     is `tmp/phase16-round27/orch/r27_block_words.txt`)? Did any rewrap change a line's indentation, merge a list
     item, touch a table row, a fence or a heading, or split a code span? Is any short line left at a window's start or
     end where the next text fits, and does any two windows touch? Print windows with
     `util/ad-hoc/2026-10-28_phase16_r15_o_show.py` (the Read tool hides indentation).
   - **The appends.** Round 27's record rides on an `EXACT` block in the ledger (`+ R27_RECORD`) and the Round 27
     archive section on an `EXACT` block over the archive record's last two lines (`+ R27_ARCHIVE`): is each placed,
     spaced and terminated as its neighbours are? Were the record's, the archive section's and the docstring's figures
     filled before wrapping?
   - **The in-place changes** (`SUBLINES`, no rewrap): h1025's Supersedes line (`:11-32`) and Changed list
     (`:794-795`), and the PR body draft's Files (`:43`) and G5 line (`:56`). Are only the named phrases changed, and
     does each `\n` inserted start a line indented as its neighbours?
3. **The banners.** The new SUPERSEDED banner, outside the pass, of r27rp (`tmp/phase16-round27/orch/banner_r27rp{,_q,_repl}.txt`;
   it was placed twice, the second time over the first's lines), and the three the pass changes (r25rp, r25f and
   r26rp): does each reproduce by the builder's rule at 117 with its `> ` prefix, one space after `>`, and does r27rp
   equal its writer's version (`r27rp_before_banner.md`) with only its banner and one blank line inserted? Is every
   statement in them true at its date: the sessions and their transcripts' times and prompts (the common brief allows
   names, sizes, times, record types, and each plain-string prompt's time, length, compaction flag and approval
   phrase), each handoff's own times (`stat`; r27rp was written about 2026-11-05 01:10Z and updated at 2026-11-06
   09:41:52Z), what was false when written, what was overtaken, and the merge approvals?
4. **Re-derive every figure, quote and source line the pass adds.** The pass's docstring lists its sources: round 25's
   pass's 23 `# ==== ` comments at `bec1f529`; `tmp/phase16-round26/orch/o_archive_first/` against the archived
   `…_r26_o_*.py` and `bec1f529`'s freeze message; the parent's C6 and O13 at `bec1f529`, the consolidated plan at
   `8d553b41` (`:613`, `:817`, `:1065`; `git show 8d553b41:notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md`),
   and the owner's answer (the common brief quotes it; you may not read that transcript); the Phase 16 handoffs'
   titles and every mention of juniper-ml#2415; the round-25 frozen and round-26 reports-in handoffs' banners and
   facts; `util/ad-hoc/2026-09-04_canopy_verify_instance.bash:104-118` and `:150-155`, `e2e_canopy_leg_restart.bash`
   and `e2e_p1wave_redrive.py:645-647`; this repository's `origin/main` reflog; `tmp/phase16-round24/blobs/` and
   `tmp/phase16-round25/blobs/`; round 26's lane `b` `p01_leg_starts` and `p01b_leg_env`; round 25's record's
   `:16083` at `1956d8d9`; round 25's and round 26's archived builders; the eleven primaries' HEAD and `origin/main`
   reflogs (read as files) from round 26's freeze to 2026-11-06; `main` at `8d553b41`, its 92 commits and 323 paths
   since `f694a450` and their overlap with the branch; `git merge-tree` of `0b256139` with it; the open PRs' paths and
   those they share with #2360; the sibling `main`s; and this round's session's transcript, as the common brief
   allows. Then the record's figures: the PR's 1,466 paths (`git diff --name-only f694a450 c5e1a1bb`), the link
   check's 1,748 files (`tmp/phase16-round27/orch/r27_linkcheck.txt`), G5's 3,360 files and the prescreen's 1,235
   `.py` paths, the 32 lane probes (17 and 15) and 29 + 0 lane-`o` files, the 270 excluded (266 recognised by content
   and 4 not; by blob none a copy, 2 byte copies and 2 controls), the one predicted CodeQL alert in the lane probes and
   the four in lane `o`, and their fixes, the two G5 rewrites (the lines as written, as archived and as rewritten), no
   G-TMP line, and how many archived probes there are at `c5e1a1bb` (1,113 `.py` files at `bec1f529`, 182 and 931,
   with two `.bash` besides: say what each part counts now).
5. **The G5 account.** Round 27 made two G5 rewrites by the tool. Count the G5 markers at `c5e1a1bb`: does every
   statement of the account give 97 (90 by the tool and 7 by hand), alike, and does any statement of it, or of the
   probes it counts, say otherwise?
6. **Round 27's probes, lane `o` and the gate script.** Each of the 61 new archived `.py` files
   (`…_r27_{a,b}_*.py` and `…_r27_o_*.py`) compiles, and the prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`)
   is silent on them. Each lane probe rebuilds from its source (`tmp/phase16-round27/lane16PR27A/`, `…/lane16PR27B/`)
   under the archiver's header with only its recorded edits (the CodeQL fixer's in lane `a`'s `cites`; the G5 tool's
   in lane `a`'s `reflogs` and lane `b`'s `q01_reflogs`), and each lane-`o` file from `tmp/phase16-round27/o/` with
   only the fixer's edits in `agent_launches`, `ask_options`, `session_activity` and `session_cmds` (their pre-fix
   copies in `tmp/phase16-round27/orch/pre_codeql_o/`). Lane `o` was archived twice: do the second run's files equal
   the first run's (`tmp/phase16-round27/orch/o_archive_first/pre_codeql_o/` and `…/archived/`) but for
   `r27_archive_bash.py`, and is the reason the record gives for the second run true of round 26's
   `…_r26_o_r26_archive_bash.py`? Is any script the orchestrator ran for round 27 missing from lane `o`, or any
   archived one not run? The gate script (`util/ad-hoc/2026-11-06_phase16_r27_o_r27_rebuild_and_gate.bash`): is it its
   source (`tmp/phase16-round27/o/r27_rebuild_and_gate.bash`) below its header, byte for byte, does its third header
   line name round 27, and does the pinned shellcheck pass it as archived (run it on a copy in your scratch)? Check
   `probe_archive_runs.md`'s Round 27 section and round 27's record against the run outputs. Read the ten markers of
   pre-commit's `detect-private-key` (pre-commit-hooks `v6.0.0`) from pre-commit's cached copy, read-only: does any
   file round 27 added hold one whole?
7. **Shape.** Count the cells of every table row in the 8 files and the new handoff against each table's header.
   Report every line round 27 added that is over 512 characters, over 118 in the ledger, h1025 or the archive record,
   or over 140 in the parent, and any added Markdown line, fences aside, with an odd count of backticks (round 27's
   record names two split code spans as written: are there others?). Report any line round 27 added that breaks a
   sentence over a line shorter than its paragraph's wrap without cause. Then grep `c5e1a1bb`'s files for every line
   number round 27's pass and record cite: does each still point at what it names, or is it dated?
8. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <c5e1a1bb's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
