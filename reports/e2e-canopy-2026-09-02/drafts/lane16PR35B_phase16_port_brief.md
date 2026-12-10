# Lane 16P-R35B — adversarial on round 35's pre-launch pass, which no lane has read, and on round 34's changes where they stand at `9645cbbc`: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved; then h1025's landing, the G-TMP step, step 2's pin, O13, C6 and item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next (Phase 16, round 35)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR35_common_brief.md`,
which, with this brief and the round-35 handoff it names, are the only working-tree files you may read, apart from
round 34's sources and this round's files named in it, rounds 25 to 33's `tmp/phase16-round25/` to
`tmp/phase16-round33/` (read-only), the trio's log copies' `MANIFEST.tsv` and `README.md` it names, and the
handoffs it names. Your scratch directory, which you create, is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round35/lane16PR35B/`.

Your entry point is **what round 35's pre-launch pass and round 34's pass now state, what has moved since the freeze,
and what lands next**. Weight Part 1: no lane has read the pre-launch pass's text, no lane's finding is behind any of
it, and one fork drafted, built and gated it with no other fork checking it. Take it that it is wrong somewhere, and
find where. Round 34's pass changed 56 places in eight files; one fork drafted and checked its sources, the
orchestrator edited them afterwards, and a second fork checked those edits; no lane has reviewed it either. Its owed
actions are the ones a later session carries out to land Phase 16 (h1025's Remaining step 1) and to stop or restart
the trio (step 2), so read each as that session will, against `main` and the primaries as they stand when you read
them (the common brief's "Since the freeze"). Line numbers below are `9645cbbc`'s unless dated. Several items put to
you a call an orchestrator or its fork made: judge each.

## Part 1 — round 35's pre-launch pass (`git diff 57ab577a 9645cbbc`)

1. **The re-pointed cite, and what it rests on.** The record of round 34's pre-launch pass now says (`:17757-17769`)
   that its sweeps' own outputs were overwritten on 2026-11-15 and that their content is kept in the relaunch runs,
   "each byte-identical to its `_relaunch0.txt`" and, "by the comparison round 34's relaunch brief records while those
   outputs stood", to what the 00:11:35Z runs printed. Attack it. Is the new sentence true, word by word, against the
   files it names? Is a brief's statement of what its builder compared evidence of the runs' content, or only of what
   a session said: what was compared, by which tool, and is any of its output kept (round 34's `orch/` and
   `fork_relaunch/`)? Could anything else check it now: the record's own list of the calls those runs printed, the
   `pre2` runs, the transcripts' AskUserQuestion records the sweep reads? Should the cite rather say that those runs'
   outputs are lost, and name only what the record itself states of them? Give the replacement text you would freeze.
2. **Any other cite of an overwritten output.** The pass records a lesson: each read of a round takes a suffix no
   earlier read of the round used. Look for its like. In the tracked text at `9645cbbc` (every record, handoff, brief
   and the PR body draft) and in the scratch records those cite (rounds 25 to 34's `tmp/phase16-round*/orch/`, their
   `pass_facts/` included), find every cite of a read's or a gate's output whose file a later read or run of the same
   round rewrote: by its suffix, and by comparing the file's time, size and content with the time and figures the cite
   gives. `tmp/phase16-round35/orch/pass_facts/r35_pre_grep_final_files.txt` searched for `_final` names only. For
   each you find: is the cite now false, and what replacement text makes it true?
3. **"Nothing false" at `9645cbbc`, and the slips the common brief names.** The session found nothing known that made
   `57ab577a` false but the slip, and the pass's record says what was known up to its final read (2026-11-15
   04:31:29Z; its sweeps at 04:37:36Z and 04:38:36Z). Attack that at `9645cbbc`: is anything in it made false by
   `main`'s moves to `11cac1af` and later, by the ten pulls of 02:04:55Z to 02:05:57Z and whoever made them, by the
   siblings' `main`s (canopy's `bab3ec8d`, cascor's `28975264`, cascor-client's `1ad7f5c8`, data's `de9ff9d6`, and any
   later), by the ask sweeps' new calls, or by anything in the common brief's "Since the freeze"? Search each claim
   class, not one phrasing: the primaries' heads and who pulled them; the juniper-ml primary's place, branch and
   blobs; `main`'s head and paths; the suite count; `ci.yml`'s lines; the checker's and baseline's blobs; the scripts
   the landing and step 2 run; the open PRs; the trio, the legs and their guards; the merge approval; "no PR exists";
   the landing's figures, which round 35's own files will move. For each slip the common brief names, confirm it, look
   for its like in h1115f and in the freeze, and give the replacement text (for h1115f its banner's, for the freeze a
   pass's).
4. **What the record recorded and did not change.** Its "Recorded, not changed": h1115f's four slips, left for the
   SUPERSEDED banner it takes at round 35's freeze; round 34's pre-launch pass's inline-commands list
   (`tmp/phase16-round34/orch/r34_pre_inline_cmds_07e7.md`, `:68-71`, a scratch file) naming outputs that round 34's
   pass then overwrote; and round 34's pass's docstring line of 121 characters (its `:11`), "left for round 35's
   lanes". For each: is it what the record says it is, and should the pass have changed it instead? A slip in a
   tracked file is the class the owner's "Every round" instruction names; an archived pass's text is its own replay's
   input, and a later pass that edits it changes what that replay reproduces. Is anything else, in this record or an
   earlier one, left "for round 35's lanes" that neither lane brief puts to you?
5. **The landing's figures, their arithmetic and their bounds.** h1025's landing (`:358-454`), its figures at
   `:386-402`: 5,419 REST calls "on the tree round 35's pre-launch pass froze", for 2,499 paths in 70 groups, and the
   ledger at 1,685,504 bytes (2,247,340 encoded), with `57ab577a`'s 5,417, 2,498, 70 and 1,671,862 among the earlier
   freezes'. Check 5,419 = 1 + 2,499 + 6 × 70 + 2,499 against `util/ad-hoc/2026-09-24_push_phase9_signed_groups.py`'s
   calls at the lines the landing cites, the grouping rule that gives 70, and the bounds the landing draws: the hourly
   limit of 5,000 and "expect it to stop at the limit and resume it", and one `createCommitOnBranch` call carrying
   2,247,340 bytes encoded. Which of these figures will round 35's own pass and archive move, and does the landing
   tell the next session how to get them on the tree it pushes?
6. **The record's account of itself.** "drafted, built and gated by the fork, which no other fork checked"; "3 of 3
   identical"; "In the tracked tree only that record's cite names the overwritten outputs as the pre-launch pass's";
   "no PR or remote branch exists for Phase 16"; its gates bullet's four runs and figures; "Not taken: nothing: no
   lane reported". Does it over-claim (a check not made, a scope wider than was searched) or under-claim (a change, a
   run or a read it leaves out)? Compare it with the freeze message (`git log -1 --format=%B 9645cbbc`, without the
   lines that hold `@`) and with the pass's docstring.
7. **What the pass's growth moved.** The pass grew the ledger by 6 lines from `57ab577a`'s `:17764` on and by 128 from
   its `:18182` on, and h1025 by 1 from its `:402` on. Does any undated line cite in the artifact's living text (h1025
   citing itself, the ledger's living sections citing the ledger or h1025, the PR body draft, the parent) now point at
   the wrong line? A dated record or banner stands as written: say of each cite you find which kind it is, and give
   the replacement text for each living one.

## Part 2 — round 34's changes (`git diff 1e5ac104 57ab577a`), where they stand

Judge each change as round 34 made it, and say what stands of it at `9645cbbc`. Where round 34's own text cites the
ledger after its `:17763` or h1025 after its `:401`, those are `57ab577a`'s lines: add 6 (128 after the ledger's
`:18181`) or 1 to read them at `9645cbbc`. This brief's first build had an item on the pre-launch conclusion at
`57ab577a`; it is Part 1's item 3 now.

8. **h1025's landing (`:358-454`), as the next session will run it.** Read the whole of Remaining step 1 in its order:
   the round recipe's end, the G-TMP step (item 9), "If no PR exists" with its actions (create the remote branch at
   `f694a450`, `:373-374`; push the signed commits, `:375-417`; open the PR, `:418-422`; message turing, `:423-438`;
   `update-branch`, `:439-440`; the baseline's own signed commit, `:441-443`), then the checks (`:444-453`), the
   owner, the merge (`:454`) and turing again (`:455-458`). Round 34's pass rewrote the push after Lane 16P-R34A's
   MAJOR 1 and Lane 16P-R34B's MAJOR 2: the dry run first, its output kept, and the resume pointing at it. Read
   `util/ad-hoc/2026-09-24_push_phase9_signed_groups.py` and `util/push_signed_commit.py` at `57ab577a` and at
   `origin/main` (the same blobs, the common brief says): is each action runnable as written, in its order, on which
   checkout, with which `TMPDIR`; does the kept dry run list each group's paths as the resume needs, and does the
   resume work once the script has stopped at any group, the rate limit's `reset` among the causes; is every cited
   line (`:107`, `:113`, `:269-278`, `:258`, `:262`, `:142-151`, `:53`, `:121`, `:108-110`, `:64-78`,
   `util/open_signed_pr.py:151-153`) what it is cited for? The figures: 5,417 REST calls for 2,498 paths in 70 groups
   (one to start, six for each group and two for each path), the ledger at 1,671,862 bytes and 2,229,152 encoded in
   one `createCommitOnBranch` call, more than any ledger on `main` (Phase 15's 1,126,985), with juniper-ml#2054's two
   larger single-file commits (1,638,062 and 1,872,592 bytes, "their route inferred") as the precedent: re-derive the
   count from `git diff --name-only f694a450 57ab577a` and the script's grouping, and say whether "once it needs more
   than 5,000 … expect it to stop at the limit" is the right owed action at 5,417, and whether the precedent shows
   what the text says it shows. Does the step's "check that `main`'s commits since `f694a450` touch none of this
   branch's paths" still work with the compare API's 300-file limit, `main` now 882 paths past the base? Does the
   ordered list end in a head whose checks the next session waits for (`util/wait_for_checks.py --pr N` after the
   baseline's commit), and does anything in it still assume the order of a merge #2360 had (the class of round 34's
   findings)?
9. **h1025's G-TMP step (`:181-357`): its order, its regeneration route and its reaper clause.** Since #2360 merged,
   this PR's checks fail gate G-TMP "from the first run" (`:313-316`, `ci.yml:183` at `a949d504`) until its head
   carries `main`'s baseline with this branch's files listed. The route (`:320-337`): push and `update-branch` without
   the baseline, then on a checkout of the PR's head run `python3 util/tmp_path_literal_check.py --update-baseline`,
   check that its diff only adds this branch's files, push that one file as a further signed commit, and fill
   `_BASELINE_` in the PR body. Round 34's pass, after Lane 16P-R34B's MAJOR 3, now says: if `main` moves before this
   PR merges, the PR is brought up to date again, "by hand or by `util/safe_merge.py`, which does it itself up to
   three times and then refuses" (its `:423`, `:963`, `:1145-1147`), then run `--update-baseline --dry-run` on a
   checkout of the new head and push the baseline again only if it would write one, and if `main`'s baseline has
   changed so that the two cannot merge (DIRTY, its `:945-946`), first put `main`'s copy on the branch as a signed
   commit, then update, regenerate and push ("tried with `git merge-file` and, on real trees, `git merge-tree`, git
   2.53.0 …; not tried on GitHub"). Attack each step: is it runnable, on which checkout (never this worktree,
   `:351-357`), with which command; do the checker's `:201` (`baseline: … is current`) and `wrote` lines say what the
   step reads from them; does the loop end; and is the sentence that `main`'s moves of 2026-11-13 from 00:34Z to
   01:43Z each left the baseline current true of the trees it names? The reaper clause of the drivers' menu
   (`:297-307`), "as this worktree is and stays (the PR is brought up to date server-side, and this branch is never
   rebased or reset …)", after Lane 16P-R34A's MAJOR 2 and Lane 16P-R34B's MINOR 17: is "is and stays" an obligation
   the artifact can keep, does anything in the landing contradict it, and does the clause still say which reaper
   protects what (`:110-115`, `:180-186` of the reaper at `187e3258`; `f694a450`'s `:88-89`)? The menu's owed issue
   (`:309-312`): "The session that takes the owner's ruling opens a juniper-ml issue": is it an owed action given to
   someone, and is anything else in the step owed to no one? And the counts the step gives (1,317 lines in 179 files
   on round 34's tree, 1,091 in 34 passes; "recount on the final tree"): what are they at `57ab577a`, and what will
   round 35's own files add?
10. **Step 2's pin (`:657-667`) and what the juniper-ml primary now holds.** Round 34's pass, after Lane 16P-R34B's
    MAJOR 1, pins the stack script that step 2's `--down` and `--up` run to `187e3258`'s blob `9bfb8996`, and its
    sourced `util/juniper_repo_tmp.bash` (its `:87`) to `281df263`, with the check (`git diff --quiet 187e3258 -- …`
    in that checkout; from a worktree-isolated session, `git show` of each into its own `tmp/` and `cmp -s` with the
    checkout's file), and `util/recurrence_env_preflight.bash` (`c8ca12dd`) for a `--with-recurrence` run. Is the
    check runnable as written from the session the step names, does it compare the working file the run will use (not
    its HEAD's blob), and does it cover every file the run sources or executes (read `util/isolated_stack.bash` at
    `187e3258`)? "This step cites `f694a450`'s lines, which the ledger's Phase 16 maps to that blob's" ("Who, and from
    what", the ledger's `:13498-13509`, its three arrows added by round 34's pass after Lane 16P-R34B's MINOR 16):
    does the map cover every line step 2, item 29 (the ledger's `:18392-18602`) and O13 cite, arrow by arrow, and does
    each mapped line do at `187e3258` what the text relies on (what `--down` kills and deletes, what `--up` writes and
    waits for, what the reaper protects)? The primary was pulled to `eeb5c694` at 2026-11-15 02:04:55Z, after the
    artifact's final read (the common brief): does "which that checkout has held at every commit since 2026-11-12
    08:06:11Z (Git state) and `main` still holds" still hold, and does h1025's Git state (`:843-883`) say where that
    checkout stood truly at its bound? Do h1025's Key context lines (`:800-826`) tell a session about to run step 2
    enough?
11. **O13 (the parent, `:547-738`), C6 (`:509-534`), h1025's pull history (`:888-938`) and item 37 (the ledger,
    `:18721-18762`).** O13's list closed at round 34's pre-launch read (2026-11-12 23:11:06Z, `:649`), by the owner's
    "Extend, then close". Round 34's pass added to O13 juniper-harcot's three fast-forward merges of 2026-11-12
    (`:634-638`, after Lane 16P-R34B's MINOR 7) and the owner's two rulings of 2026-11-13 in session `218ff61e`
    (`:653-662`: the restart's test gate, "Probe per environment", and who may move the juniper-ml primary, "Guarded
    session pulls (Recommended)"), and bound C6, the pull history and item 37 by that close, with the trio primaries'
    pulls of 2026-11-13 09:49:59Z to 09:50:09Z after it "as read at round 34's pass's read of 2026-11-15 01:54:04Z".
    Check each ruling's words against its option's text (the calls at session `218ff61e`'s lines 1765 and 1790, by
    `tmp/phase16-round34/o/r34_ask_options.py`), and say whether O13 carries each as the owner chose it, the second's
    extension to juniper-ml included ("a session fast-forwarding it to `origin/main` only when it is on `main` and
    clean, after checking …, and recording the pull, its time and its from and to commits; sessions never switch its
    branch, and the owner's own moves stay free"), and whether h1025's Git state (`:932-936`) says the same. Read
    every primary's HEAD and `origin/main` reflog as a file from 2026-11-12 on: do the four texts agree with each
    other and with the reflogs, pull by pull, each with the right repository, time and shas, and does each say where
    O13's list closes? The 2026-11-13 batch's modules (canopy#816 and #817's `src/main.py` and `src/security.py`;
    juniper-cascor#755 to #757's three modules; juniper-data#537's `juniper_data/api/security.py`): check each by
    GitHub's compare. Then the ten pulls of 2026-11-15 02:04:55Z to 02:05:57Z (the common brief): after the close,
    before the freeze, by no recorded actor, and the canopy primary's among them, whose puller O13 still leaves open:
    does any of the four texts read false because of them, or only bounded, and does "a restart under O13 would load
    them, with whatever a later pull has brought by then" cover the canopy primary's new `src/__init__.py` and
    `src/canopy_constants.py` (juniper-canopy#818)? Does item 37's "re-derive both arms on canopy `main` before O18
    goes to the owner" still name the right `main`?
12. **The recipe's standing pre-launch pass (h1025 `:117-128`).** Round 34's pass wrote the owner's ruling of
    2026-11-15 (00:11:51Z, "Every round") into the recipe, after Lane 16P-R34B's MINOR 10. Print the call at session
    `0fe90bb3`'s line 1605 with its options (`tmp/phase16-round34/o/r34_ask_options.py`, header `Pre-launch`) and read
    the answer in the sweeps' kept outputs: is the quoted instruction the option's words, is the ruling carried as the
    owner chose it, and does the recipe say what the orchestrator does when nothing known makes the freeze false (this
    round: no pre-launch pass, a record of the check instead)? Is a known slip that the orchestrator records in the
    brief rather than folding in (the common brief's slip (e)) within the instruction? Does round 34's record give the
    owner's three answers of that call (the model and the agents, the pre-launch pass, the banner on `main`) with
    their options' words, and does any living text still say "a pass may precede a round's launch" as if optional?
13. **The G5 account at 137.** In h1025's G5 paragraph (`:97-111`), the ledger's Instruments (`:14216-14264`) and the
    PR body draft (`:68-70`): search the claim class, not one phrasing. Does any living statement still give 136, 123
    or another figure, does any dated record call an older figure current, and do the names the account gives for
    round 34 (eleven by the tool, lane `a`'s `a_forkD1_replay_move` and `a_forkD1_setup_testroot` and lane `o`'s
    `o_r34_build_common_brief` by hand) match the probes that carry the G5 markers at `57ab577a`
    (`git grep -l 'gate G5' -- util/ad-hoc`)? Lane `o`'s hand edit, first made with the checker's allow marker and
    then redone to derive its values from `Path.home()` so that "rewritten to `Path.home()`" holds (the probe-archive
    record's Round 34 section): is the account's wording true of every hand edit it counts, the earlier rounds' too?
14. **Did round 34 get answered?** Read the round-34 report archive in full
    (`reports/e2e-canopy-2026-09-02/consensus/2026-11-14_validator_reports_phase16_port_round34.md`). For every MAJOR,
    MINOR and NIT in it, say whether round 34's pass (`util/ad-hoc/2026-11-15_phase16_ledger_round34_corrections.py`),
    or a change outside it in `git diff 1e5ac104 57ab577a`, took it, took it in part, or left it, and whether round
    34's record (the last entry of Phase 16's Consensus record, its "Recorded, not changed" and "Not taken: none"
    included) says so truly. Judge each form taken differently from the one proposed. Round 34 also wrote text no lane
    asked for (its record's "Since the freeze" and "The orchestrator's own findings"; the two new banners; the archive
    record's Round 34 section; h1025's Supersedes line, now naming thirty-five round handoffs, its recipe's handoff
    list and its Changed list; the PR body draft's Files and `util/ad-hoc/` entry; the trio primaries' pulls of
    2026-11-13 in C6, the pull history and item 37): judge those as hard. Name any finding taken wrongly and any new
    error a correction introduced.
15. **The record's account of itself (the ledger, `:17897-18187`).** "each change drafted and checked at source by the
    fork, but for the orchestrator's later edits, each the diff of a final source with the fork's draft as kept, and
    for the values filled at the build, which a second fork of the session checked at source before the freeze …,
    finding one MAJOR, the ledger's two sizes, then trial 2's, which the last measure replaced, seven MINORs and six
    NITs, each taken or recorded in this record, this clause alone left unchecked": which of the freeze's changes did
    no fork check (the orchestrator's edits after the second fork's return,
    `tmp/phase16-round34/orch/r34_inline_cmds_65ea.md`'s last list), and does the record name them all? Read the
    second fork's return (the common brief allows it) and say, finding by finding, where each is taken or recorded.
    "Since the freeze, as the pass found it", bounded by the reads of 00:46:44Z and 01:54:04Z: the ten pulls of
    02:04:55Z to 02:05:57Z and `main`'s three moves before the freeze fall after that bound and before the freeze;
    does any statement the record or the pass wrote read as current at the freeze where it held only at the read (the
    juniper-ml primary's place, `main`'s head, the sibling `main`s, the open PRs, "the trio's ports and guard
    directory stay empty", "no PR or remote branch exists")? Its "Round 34 changed numbers, owed actions and records …
    so §4 of the consensus procedure requires round 35": does a round whose pass changed owed actions stand within §4
    and §5 of the procedure, and does the record say truly what this round reviews?
16. **What the pass did not touch, and what lands next.** It changed eight files in 56 places; everything else stands
    as round 33 and round 34's pre-launch pass left it, but for the five places in three of those files that round
    35's pre-launch pass changed (Part 1). Search the rest of the artifact's living text for what round 34's findings,
    the owner's rulings of 2026-11-13 and 2026-11-15, the pulls or `main`'s moves have made false and the pass left:
    the ledger's Phase 16 outside its 23 places (its Summary, "Who, and from what", its Instruments, items 25 to 37,
    "Matrix effect and counts"), h1025 outside its 21 (the goal statement, the Completed list, Remaining's steps 2 to
    8, Key context, the Verification commands, "Changed by this session"), the parent outside its three (the owner
    batch, the goal statement, the Lane A queue, A1 to A9), the PR body draft outside its two, the probe-archive
    record, the INDEX, and the PORTED and RENUMBERED notes. Search each claim class: the model the lanes run on and
    how many agents at a time; whether a pre-launch pass is optional; the G5 figure; #2360 owed nothing; who pulls
    which primary; how many repositories and round handoffs; the merge approval; "this round's session". No dated
    record or banner is to be rewritten, but does any living sentence lean on one for a state that no longer holds?
    Then what lands next: list what round 35 will add to the PR (its lanes' probes, its tools, the pre-launch pass's
    tools, its report archive and briefs, h1115f with its banner, a pass if any), and say whether h1025's landing, its
    figures and its Changed list account for a round's files landing after the figures were measured.
