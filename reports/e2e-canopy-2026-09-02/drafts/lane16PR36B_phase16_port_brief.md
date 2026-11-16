# Lane 16P-R36B — adversarial on round 36's pre-launch pass, which no lane has read, and on round 35's changes where they stand at `b35c3e5e`: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved; then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record (Phase 16, round 36)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR36_common_brief.md`,
which, with this brief and the round-36 handoff it names, are the only working-tree files you may read, apart from
round 35's sources and this round's files named in it, rounds 25 to 34's `tmp/phase16-round25/` to
`tmp/phase16-round34/` (read-only), the trio's log copies' `MANIFEST.tsv` and `README.md` it names, and the
handoffs it names. Your scratch directory, which you create, is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round36/lane16PR36B/`.

Your entry point is **what round 36's pre-launch pass and round 35's pass now state, what has moved since the freeze,
and what lands next**. Weight Part 1: no lane has read the pre-launch pass's text, no lane's finding is behind any of
it, and one fork drafted, built and gated it with no other fork checking it. Take it that it is wrong somewhere, and
find where. Round 35's pass changed 48 places in six files; one fork moved its tools, a second drafted its sources,
the orchestrator edited them afterwards, and a third checked those edits; no lane has reviewed it either. Its owed
actions are the ones a later session carries out to land Phase 16 (h1025's Remaining step 1) and to stop or restart
the trio (step 2), so read each as that session will, against `main` and the primaries as they stand when you read
them (the common brief's "Since the freeze"). Line numbers below are `b35c3e5e`'s unless dated. Several items put to
you a call an orchestrator or its fork made: judge each.

## Part 1 — round 36's pre-launch pass (`git diff f89a60a2 b35c3e5e`)

1. **The slip's paragraph, and what it rests on.** The probe-archive record's Round 35 section now accounts for the
   check fork's eleven probes (`reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`, `:2065-2074`), and
   round 35's record now says one of them was fixed for CodeQL (the ledger, `:18570-18576`). Attack both. Is each
   sentence true, word by word, against the files it names, in the order it gives (G5 and G-TMP before the fix, the
   prescreen and the compile after it)? Is "run over all 227 of round 35's archived Python files, the eleven among
   them" what the fixer did, and does any other count in that section, in round 35's record, in h1025 or in the PR
   body draft (archived files, CodeQL fixes, the files the fixer ran over, the G5 account) now need the eleven and not
   have them? The round-36 handoff said the pass's docstring points to that section for them; the pre-launch record
   calls that a slip of the handoff's: is it, and should the archived pass's docstring say more, or is an archived
   pass's text its replay's input and beyond a later pass's reach?
2. **The gates clause.** Round 35's gates paragraph now says the ledger's sizes moved "by eight bytes in its four-run
   form (`r35_gate_final_first.txt`) and by 165 more in this five-run form, predicted by wrapping the filled record"
   (the ledger, `:18595-18612`). Is it true against
   `tmp/phase16-round35/orch/pass_facts/r35_pack_sim_{final2,final_first,final}.txt` and
   `tmp/phase16-round35/orch/size_predict/`? Was the frozen clause false or only imprecise, and is a dated record's
   paragraph something a pre-launch pass should rewrite (round 35's pre-launch pass re-pointed a dated record's cite;
   the recipe gives the owner's "folds in what is already known")? Does the new clause say what moved the eight bytes
   and the 165, and does it leave the paragraph's other statements true (its run list, its "as measured on its own
   tree")? Give the replacement text you would freeze, or say that none is needed.
3. **"Nothing new" at `b35c3e5e`, and the slips the common brief names.** The session found nothing known since
   `f89a60a2` that made it false but the slip and the clause, and the pre-launch record says what was known up to its
   final read (2026-11-15 22:22:03Z; its sweeps at 22:23:31Z and 22:24:55Z). Attack that at `b35c3e5e`: is anything in
   it made false by the fetches of cascor's and juniper-deploy's `origin/main` (21:31:32Z, 21:56:41Z), by
   juniper-ml#2592 (opened at 22:14:39Z), by session `9a23c563`'s new answer and call, or by anything in the common
   brief's "Since the freeze"? Search each claim class, not one phrasing: the primaries' heads and who pulled them;
   the juniper-ml primary's place, branch and blobs; `main`'s head and paths; the suite count; `ci.yml`'s lines; the
   checker's and baseline's blobs; the scripts the landing and step 2 run; the open PRs; the trio, the legs and their
   guards; the merge approval; "no PR exists"; the landing's figures, which round 36's own files will move. For each
   slip the common brief names, confirm it, look for its like in the round-36 handoff and in the freeze, and give the
   replacement text (for the handoff its banner's, for the freeze a pass's).
4. **What the record recorded, and what the pass dropped.** Its "Recorded, not changed": the round-36 handoff's two
   slips (its "about 13:56Z" for a last write at 13:53:55Z; its account of the pass's docstring), left for its banner;
   the probe-archive record's line of 20 characters (`:1859`), left by round 35's two adjacent windows; and the G-TMP
   count on this pass's tree, left out of h1025's G-TMP step (`:196-216`) for round 36's pass because a window that
   took it would carry the drivers' default run directory's literal twice. For each: is it what the record says, and
   should the pass have changed it instead? Is leaving a measured count out of a list that gives the count on each
   freeze's tree, under its own "recount on the final tree", within the owner's "Every round" instruction, or the
   class of slip that instruction names? Could the count have gone in without that window (a `SUBLINES` block, or a
   window bounded by the builder's `maxend`)? Is anything else, in this record or an earlier one, left "for round 36's
   lanes" or "for round 36's pass" that neither lane brief puts to you?
5. **The landing's figures, their arithmetic and their bounds.** h1025's landing (`:381-493`), its REST budget and
   figures (`:407-430`): 5,923 REST calls "on the tree round 36's pre-launch pass froze", for 2,736 paths in 75
   groups, every group landing within the first 3,187 calls, and the ledger at 1,735,483 bytes (2,313,980 encoded),
   with `f89a60a2`'s 5,921, 2,735, 75 and 1,722,199 among the earlier freezes'. Check 5,923 = 1 + 6 × 75 + 2 × 2,736
   and 3,187 = 1 + 6 × 75 + 2,736 against `util/ad-hoc/2026-09-24_push_phase9_signed_groups.py`'s calls at the lines
   the landing cites, the grouping rule that gives 75, and the bounds the landing draws: the hourly limit of 5,000,
   "start just after a `reset`", and one `createCommitOnBranch` call carrying 2,313,980 bytes encoded. Which of these
   figures will round 36's own pass and archive move, and does the landing tell the next session how to get them on
   the tree it pushes?
6. **The record's account of itself, and the Git state.** "drafted, built and gated by the fork, which no other fork
   checked"; "4 of 4 identical"; its gates bullet's four runs and figures; "None of these makes the freeze false";
   "Not taken: nothing: no lane reported". Does it over-claim (a check not made, a scope wider than was searched) or
   under-claim (a change, a run or a read it leaves out)? Compare it with the freeze message
   (`git log -1 --format=%B b35c3e5e`, without the lines that hold `@`) and with the pass's docstring. h1025's Git
   state now names round 36's pre-launch pass among the local freeze commits (its juniper-ml bullet, from `:879`): is
   the bullet, rewrapped, still true in every other clause?
7. **What the pass's growth moved.** The pass grew the ledger by 1 line from `f89a60a2`'s `:18576` on and by 3 from
   its `:18610` on, with 127 lines appended after its `:18647`; h1025 by 2 from its `:431` on and by 3 from its `:895`
   on; and the probe-archive record by 7 at its end. Does any undated line cite in the artifact's living text (h1025
   citing itself, the ledger's living sections citing the ledger or h1025, the PR body draft, the parent, the
   probe-archive record) now point at the wrong line? A dated record or banner stands as written: say of each cite you
   find which kind it is, and give the replacement text for each living one.

## Part 2 — round 35's changes (`git diff 9645cbbc f89a60a2`), where they stand

Judge each change as round 35 made it, and say what stands of it at `b35c3e5e`. Where round 35's own text cites the
ledger after its `:18575` or h1025 after its `:430`, those are `f89a60a2`'s lines: add 1 (3 after the ledger's
`:18609`) or 2 (3 after h1025's `:894`) to read them at `b35c3e5e`.

8. **h1025's landing resume and its `--jq` (`:430-452`), as the next session will run it.** Round 35's pass rewrote
   the resume after Lane 16P-R35B's MAJOR 1: read the branch's head and message by
   `gh api repos/pcalnon/juniper-ml/branches/docs/canopy-e2e-phase16 --jq '.commit.sha, .commit.commit.message'`, take
   "signed upload k/N" from the subject as the last group landed, and push group k+1 and each later one by
   `util/push_signed_commit.py`, each with its own number i, as the kept dry run's `commit` lines give it. Read
   `util/ad-hoc/2026-09-24_push_phase9_signed_groups.py` and `util/push_signed_commit.py` at `f89a60a2` and at
   `origin/main`: does the `--jq` print what the step reads (the full sha, then the message, its first line the
   subject), does the subject the script writes (its `:114`; `util/push_signed_commit.py:278`) carry "signed upload
   k/N" as the step parses it, does the resume work after a stop at any group (the rate limit's `reset` among the
   causes) and after a second stop, and is every cited line what it is cited for (`:121`, `:108-110`, `:142-151`,
   `:64-78`, `util/push_signed_commit.py:269-271`)? Is "while the head is still `f694a450`, no group has landed and
   the script may be run again" true of the script's own refusal, and does the tree comparison after the last group
   say what it checks?
9. **The precedent and the budget.** The ledger's one `createCommitOnBranch` call, now 1,735,483 bytes (2,313,980
   encoded), rests on juniper-ml#2054's `cba09c0b`, one file of 1,872,592 bytes (2,496,792 encoded; "its route
   inferred"), its parent's 1,638,062 now less than the ledger (`:425-430`; round 35 kept the one commit, Lane
   16P-R35B's MINOR 8): does the precedent show what the text says it shows, and is the margin it leaves, which
   shrinks with each round's record, stated so that a later session can check it before the push? The REST budget
   (`:407-421`): one call to start, six for each group and two for each path, counted on the tree pushed; "every group
   then lands within the first 1 + 6 × groups + paths calls" (3,187 on this freeze's tree) and "start just after a
   `reset`" (Lane 16P-R35B's NIT 11): is that the right bound for the last group's landing, given the order of the
   script's calls, and is "the stop falls in the last step" true at 5,923?
10. **The recipe in the owner's words, with the model ruling (h1025 `:125-195`).** Round 35's pass gave the launch as
    the owner last ruled (2026-11-15 00:11:51Z, "Opus now, 2 at a time", each lane keeping at most two forks running
    at once, the Fable limit spent until 2026-11-19 03:00Z; Lane 16P-R35B's MINOR 13) and the pre-launch rule in the
    owner's words, with "record the check and the reads it rests on in the round's next record" when nothing is known
    (its MINOR 12). Print the call at session `0fe90bb3`'s line 1605 with its options
    (`tmp/phase16-round34/o/r34_ask_options.py`, the headers `Pre-launch` and the model's) and read the answers in the
    sweeps' kept outputs: is each quoted phrase the option's words, is each ruling carried as the owner chose it, and
    does the recipe say what to do once a ruling no longer fits (the Fable limit's date; "ask if it no longer fits")?
    This round's pre-launch pass is the third: does the recipe's account read true of it, and of a round whose briefs
    a fork builds after the pre-launch freeze?
11. **The G5 account at 143 and how the markers read.** In h1025's G5 paragraph (`:100-119`), the ledger's Instruments
    (from `:14152`) and the PR body draft (`:70-72`): search the claim class, not one phrasing. Does any living
    statement still give 137 or another figure, does any dated record call an older figure current, and do the names
    the account gives for round 35 (four by the tool and two by hand, lane `a`'s `forkF1_ctl_refusals` and
    `forkF1_t6_mutation`) match the probes that carry the G5 markers at `f89a60a2`
    (`git grep -l 'gate G5' -- util/ad-hoc`)? Round 34's two hand edits give their value's line as it stood before the
    marker's own insertion (`:29` and `:73`), round 35's two give both, before and after (Lane 16P-R35B's MINOR 15,
    the two round-34 probes left byte for byte, the owner told): does every living text say how each marker reads, and
    is leaving round 34's two as archived the right call?
12. **C6 and O13, the probe record, and step 2's pin.** The parent's C6 (`:509-538`) and O13 (`:551-747`): round 35's
    pass made the trio's restart wait for the 2026-11-13 ruling's probe record too (Lane 16P-R35B's MINOR 10), carried
    "Probe per environment" in its option's words and data-client's pull in C6 (its NIT 14), A4 for A5 (its MINOR 7),
    and O13's commands run once step 2's pin holds (its MINOR 11). Check each against its source (the ruling's call at
    session `218ff61e`'s line 1765, by `tmp/phase16-round34/o/r34_ask_options.py`; the pull by the primaries' reflogs,
    read as files; h1025's step 2 and its pin, from `:494`): is the restart's gate now one a session can check (what
    is "the probe record", where would it be kept, and who makes it), does O13's order of commands match step 2's, and
    does anything in C6, O13, h1025's pull history or the ledger's item 37 read false at `b35c3e5e` (the common
    brief's "Since the freeze")?
13. **What lands next, and the landing's order.** h1025's Remaining step 1 (`:125-493`): the round recipe, the G-TMP
    step, "If no PR exists" with its actions, the checks, the owner, the merge and turing. List what round 36 will add
    to the PR (its lanes' probes, its tools, the pre-launch pass's tools, its report archive and briefs, the round-36
    handoff with its banner, a pass if any), and say whether h1025's landing, its figures and its Changed list account
    for a round's files landing after the figures were measured. Does the step's "check that `main`'s commits since
    `f694a450` touch none of this branch's paths" still work with the compare API's 300-file limit, `main` now 1,040
    paths past the base (the common brief)? Is anything in the order still the order of an earlier state?
14. **Did round 35 get answered?** Read the round-35 report archive in full
    (`reports/e2e-canopy-2026-09-02/consensus/2026-11-15_validator_reports_phase16_port_round35.md`). For every MAJOR,
    MINOR and NIT in it, say whether round 35's pass (`util/ad-hoc/2026-11-15_phase16_ledger_round35_corrections.py`),
    or a change outside it in `git diff 9645cbbc f89a60a2`, took it, took it in part, or left it, and whether round
    35's record (the ledger, `:18361-18650`, its "Recorded, not changed" and "Not taken: none" included) says so
    truly. Judge each form taken differently from the one proposed. Round 35 also wrote text no lane asked for (its
    record's reads and its account of its three forks; the two new banners; the probe-archive record's Round 35
    section; h1025's Supersedes line, recipe list and Changed list; the PR body draft's Files): judge those as hard.
    Name any finding taken wrongly and any new error a correction introduced.
15. **The record's account of itself.** Round 35's record says each fork's work was checked or recorded, and "no fork
    checked what the session wrote after it returned": which of the freeze's changes did no fork check
    (`tmp/phase16-round35/orch/r35_inline_cmds_74ae.md`'s "The edits after it returned" and what follows it), and does
    the record name them all? Read the check fork's return (the common brief allows it) and say, finding by finding,
    where each is taken or recorded. Its "Round 35 changed numbers, owed actions and records … so §4 of the consensus
    procedure requires round 36": does the record say truly what this round reviews, and does it list every class of
    change the pass made?
16. **What the passes did not touch.** Round 35's pass changed six files in 48 places and round 36's pre-launch pass
    four in eight; everything else stands as round 34 and round 35's pre-launch pass left it. Search the rest of the
    artifact's living text for what round 35's findings, the owner's rulings, the pulls or `main`'s moves have made
    false and the passes left: the ledger's Phase 16 outside them (its Summary, "Who, and from what", its Instruments,
    items 25 to 37, "Matrix effect and counts"), h1025 outside them (the goal statement, the Completed list,
    Remaining's steps 2 to 8, Key context, the Verification commands, "Changed by this session"), the parent, the PR
    body draft, the probe-archive record, the INDEX, and the PORTED and RENUMBERED notes. Search each claim class: the
    model the lanes run on and how many agents at a time; whether a pre-launch pass is optional; the G5 figure; who
    pulls which primary; how many repositories and round handoffs; the merge approval; "this round's session". No
    dated record or banner is to be rewritten, but does any living sentence lean on one for a state that no longer
    holds?
