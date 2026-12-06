# Lane 16P-R26B — adversarial on round 25's changes: O13's ruling as the parent, h1025 and the banners now give it, a restarted leg's start and copy name, the restart recipe's conditional copy and the `/proc/<pid>/fd/1` copy's place, the keep and citer classes and their greps, the bar's class and grep, #2360's head-agnostic step and its merge-tree re-run, item 35's block and remedy, the G5 account at 95, the records and the landing (Phase 16, round 26)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR26_common_brief.md`,
which is the only working-tree file you may read, apart from round 25's sources named in it,
`tmp/phase16-round26/orch/r25f_before_banner.md`, the trio's log copies' `MANIFEST.tsv` and `README.md` it names,
and the handoffs it names.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round26/lane16PR26B/`.

Your entry point is **round 25's findings against what was done with them, what round 25's own changes now state,
and what lands next**.

1. **Did round 25 get answered?** Read the round-25 report archive in full. For every MAJOR, MINOR and NIT in it, say
   whether round 25's pass (`util/ad-hoc/2026-11-04_phase16_ledger_round25_corrections.py`), or a change outside it in
   `git diff c356c26c 1956d8d9`, took it, took it in part, or left it, and whether round 25's record (the last entry
   of Phase 16's Consensus record, its "Recorded, not changed" and "Not taken" included) says so truly. Judge each
   form taken differently from the one proposed: Lane 16P-R25B's MAJOR 1 re-dated to the owner's answer of 2026-11-01,
   with who pulls the canopy primary left open; Lane 16P-R25A's NIT 2 taken in round 25's builder test and recorded,
   not changed, in round 24's archived one; its NITs 3 and 5 recorded, not changed; and the older round handoffs'
   Owner questions kept as history, but for the two whose banners now say O13's "who pulls" was ruled. Round 25 also
   wrote text no lane asked for (its record's "Since the freeze" and "The orchestrator's own findings"; h1025's
   Supersedes line, now naming twenty-one handoffs, its recipe and its Changed list; the PR body draft's Files; the
   two new handoffs' banners): judge those as hard. Name any finding taken wrongly and any new error a correction
   introduced.
2. **O13's ruling.** The common brief's "Since the freeze" quotes the owner's question and chosen option verbatim.
   Check O13 in the parent (`HANDOFF_2026-10-03_canopy-consolidated.md`, `:553-561` and its other O13 lines), in h1025
   (its O13 lines, `:750` among them), in the ledger (round 25's record, and its other O13 mentions) and in the
   banners that now say "who pulls" was ruled, against that text: does each give the ruling's conditions (what must
   show that no live stack imports a primary, what the pulling session must record), its scope (the four primaries
   `JuniperCascor1`'s editable installs point at), the two unattributed pulls and P3-05 as the owner chose them, and
   no more? Is "who pulls the canopy primary" rightly left open, given what the question named? Does any statement
   still call the ruled part open, or call an open part (the trio's restart, the legs' leave, the menu) ruled? Does
   the canopy primary's fetch since the freeze (the common brief) bear on any of it?
3. **A restarted leg's start, its copy and the restart recipe.** Item 29 (the ledger) and h1025's Legs bullet now read
   a restarted leg's start before its `down`, from `/v1/health`'s `build_date` or its `.sha` file's mtime, name its
   copy by seconds, make the `/proc/<pid>/fd/1` copy once the guard's pid is the one `ss -ltnpH` shows, and make the
   later copy only if the `test -e` passed. Check each against the launcher
   (`util/ad-hoc/2026-09-04_canopy_verify_instance.bash`, `:53-70`, `:104-118` and `:136-155`) and the legs as they
   are: where each `.sha` file is written for a leg started under each run directory, whether it survives the `down`,
   whether `build_date` and `TZ=UTC ps -o lstart=` agree to the second, and whether the recipe can be run as written,
   in its order, for `:8058` and `:8059` and for the service legs `:8052` and `:8053`. Can two copies collide? Does
   any step, or any other place in the freeze, write over a kept file, or read a `/tmp` log in a way that restarts its
   age? Do the ledger's and h1025's texts agree?
4. **The classes and their greps.** Three lists are now written as classes with a grep: the demo copies' records
   (`git grep -l -e 2026-10-10-stdout -e 2026-10-10-to-`), the trio-stop copies' citers (`git grep -l` of
   `2026-10-30-trio-stop`) and h1025's bar on the trio's ports (`git grep -n -w -E '8051|8101|8202' -- util/`, h1025
   `:499-506`). Run each at `1956d8d9` (and the citers' on `main`): does each find exactly the class its text means,
   no more and no fewer, and does the text's count or named members agree with what it finds? For the bar: does every
   script in `1956d8d9`'s tree that defaults a server to `:8051`, `:8101` or `:8202`, or starts one there without a
   port argument, appear in the grep's output, and is any it finds not such a script? Grep the defaults; do not run
   them.
5. **#2360's step.** h1025's G-TMP step now reads #2360's head from `gh` and runs `git merge-tree` again right before
   any resolution, resolving every file it then names. Re-derive with `git merge-tree --write-tree` of #2360's head
   (read it with `gh pr view 2360 --repo pcalnon/juniper-ml --json headRefOid`) with `main` now: which files conflict,
   whether the resolution the step states (in GitHub's conflict editor, or by the GitHub-signed commits around an
   `update-branch`) still works as written, whether the `AGENTS.md` count statement is still true, and whether any
   statement still names a head as current. With 23 open PRs sharing six paths with #2360 (the common brief), does the
   step's order hold if one of them merges first? Does anything on either `main`, or in an open PR or issue, touch a
   path this branch changes or make a statement in it false?
6. **Item 35's block and remedy.** Item 35 (the ledger) and h1025 now say cascor's block refuses a stream that
   connects or reconnects while it lasts, a leg's or the stack's own canopy's, in a cooldown each process holds, and
   give the `JUNIPER_CANOPY_CASCOR_WS_ORIGIN` remedy for a leg started against a stack of its own. Check them against
   cascor `d042de23`'s `src/api/websocket/control_stream.py` (`:106-165`, `:368-377`), `control_security.py:84-143`
   and `src/api/settings.py:641-643`, canopy `25c5c887`'s `src/backend/cascor_service_adapter.py`, the launcher and
   `util/isolated_stack.bash`. Is the cooldown per process and per address as stated, checked where stated, and of
   the length and threshold stated? Is the remedy runnable as written, and rightly bounded?
7. **The G5 account at 95.** Check every statement of the account (h1025's G5 paragraph, `:80`; the ledger's
   Instruments; the PR body draft; round 25's record; the archive record's Round 25 section) against the G5 markers at
   `1956d8d9`: 95, 88 by the tool and 7 by hand. Does any other statement in the freeze count the G5 rewrites or the
   archived probes differently (for example in h1025's Changed list), and is it dated or stated as current?
8. **The records, the citations and the landing.** Check round 25's record and the archive record's Round 25 section
   against round 25's sources, and round 25's corrections to round 24's record against the round-25 reports: is each
   now true, and does none rewrite what an earlier round did? Grep `1956d8d9`'s files for every line number the
   artifact cites into a file round 25 changed: does each still point at what it names, or is it dated? Check h1025's
   Supersedes line (twenty-one round handoffs), recipe and Changed list, and the PR body draft's Files, against
   `git diff --name-only f694a450 1956d8d9`. Then read h1025's Remaining step 1 (the landing) as the next session
   will run it on `main` `0368c3a2`: is every step runnable in its order, does any step depend on a fact that has
   moved since the freeze, and does it land the branch's unsigned local commits in a form that `required_signatures`
   admits?
