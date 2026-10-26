# Lane 16P-R9B — adversarial on round 8's changes: the guard check, O13 and the /tmp writes, item 35's guards, A9 and the landing (Phase 16, round 9)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR9_common_brief.md`,
which is the only working-tree file you may read. Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round9/lane16PR9B/`.

Your entry point is **round 8's findings against what was done with them, and what lands next**.

1. **Did round 8 get answered?**
   - Read the round-8 report archive in full.
   - For every MAJOR, MINOR and NIT in it, say whether round 8's pass, or a change outside it in
     `git diff 33d3605e 76d5f2c7`, took it, took it in part, or left it. Round 8's record says nothing was left.
   - Judge each form taken differently from the one proposed. Examples:
     - the two lanes' overlapping fixes for item 29, h1025's rule, O13 and the PR body draft were merged into one text;
     - Lane 16P-R8A's MINOR 1 was taken by keeping rounds 1 to 7's archiver header and changing round 8's;
     - Lane 16P-R8B's MINOR 1 was applied to the live statements, and round 7's record kept its phrase.
   - Name any finding taken wrongly, and any new error a correction introduced.
2. **The rule's end.** Read item 29 in the ledger, h1025's Legs, trio and reaper bullets, the parent's O13 and the PR
   body draft at `76d5f2c7`.
   - Is the check that now ends the rule (each guard's first line against `ss -ltnpH`, and the reaper's `--dry-run`
     printing PROTECT for the cascor and each leg) stated the same way everywhere a reader meets it? Is it sufficient?
     Consider a reaper run with `JUNIPER_EXP_RUN_ROOT` set elsewhere, a listener's pid reused after it exits, and a
     process whose pid no guard names.
   - Is the list of what kills by pattern or by port, which no guard stops, complete? Search the tree for other
     killers (`fuser -k`, `kill $(ss …)`, `pkill`, `killall`, a port-based `stop`), and for callers of each.
3. **O13 and the `/tmp` writes.**
   - Are O13's remaining options correct and complete now that the `/tmp` options are gone, and is it a question the
     owner can answer?
   - Is "only a stop, or a restart with its run directory outside `/tmp`, ends those writes" true? Consider what holds
     each log open, and whether truncating or rotating a log would end a write.
   - Item 29 owes a leg's restart outside `/tmp` before item 35 uses it, or its stop. Is that coherent with item 35's
     comparison of the merge and its parent on the four 2026-10-10 legs: does a restarted leg serve the same tree,
     environment and data URL, and does item 35 say what a restart changes?
4. **Item 35's guards.** Is "guard every process item 35 starts the same way" actionable for each process it names:
   its own cascor (through which wrapper, and where does the stack write its pid files), a leg started against
   another data service, and a leg on dash 4.4.1 or the 0.9.0 wheel?
5. **A9 and the canopy removal.** Are A9 and item 29 consistent, and does any cleanup instruction in the chain still
   route through a procedure that fetches or pulls in canopy, or pulls a primary the trio runs from?
6. **The handoff chain and the landing.** Read the ledger, the Lane A handoffs, the parent and the INDEX at `76d5f2c7`.
   - Will a reader of each, today and after turing's Phase 17 lands, get one consistent answer to the questions round 8
     asked: the phases' landing order, the next item number and finding id, the triage line, O2, O13 and O18, which
     handoff is current on which host and how a further round is run, and what the cleanup removes, how, from where,
     by whom and what it keeps?
   - Check h1025's Supersedes line, recipe and Changed list, and the PR body draft, against
     `git diff --name-only f694a450 76d5f2c7`.
   - Find what has landed on `main` since `f694a450`, with `gh api` GETs only, and read the open `/tmp` PRs the common
     brief lists. Does any of them touch a path this branch changes, or make a statement in this branch false once it
     merges?
