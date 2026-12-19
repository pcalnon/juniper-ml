# Lane 16P-R8B — adversarial on round 7's changes: the guard rule, O13, the canopy removal and the landing (Phase 16, round 8)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR8_common_brief.md`,
which is the only working-tree file you may read. Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round8/lane16PR8B/`.

Your entry point is **round 7's findings against what was done with them, and what lands next**.

1. **Did round 7 get answered?**
   - Read the round-7 report archive in full.
   - For every MAJOR, MINOR and NIT in it, say whether round 7's pass, or a change outside it in
     `git diff 9c285e55 33d3605e`, took it, took it in part, or left it.
   - Judge each form taken differently, and each "Not taken" reason in round 7's record. Examples:
     - Lane 16P-R7A's MINOR 3 and Lane 16P-R7B's NIT 3 were declined on the file's bytes;
     - Lane 16P-R7B's NIT 4 was taken by renaming the tag's scope rather than moving the paragraph;
     - Lane 16P-R7B's MINOR 5 was taken by archiving four helpers, two of them rewritten to take their paths as
       arguments.
   - Name any finding taken wrongly, and any new error a correction introduced.
2. **The guard rule.** Read h1025's item 29, the ledger's item 29 and the parent's O13 at `33d3605e`.
   - Does the rule now end on protection, the same way in every place a reader meets it? Is it complete: what is
     reapable, what a guard is and what it protects against, what no guard stops, and when the rule ends?
   - Can anything clean or move a guard file under the experiment root, or ignore it (an override of
     `JUNIPER_EXP_RUN_ROOT`, a prune tool such as `util/experiments/list_runs.py`, a unit or a skill)?
   - Is O13 a question the owner can answer, and are its options and their limits correct?
   - Is the data-venv claim right about what can and cannot load, and is item 35's check before a drive sufficient?
3. **The canopy removal.** Item 29 now removes the canopy verify worktrees with `git worktree remove` alone.
   - Is that safe: does it fetch, pull, prune or start a `gc`? Does either worktree's HEAD reflog hold a commit the
     ledger cites that nothing else holds?
   - Is any other cleanup instruction in the chain still routed through a procedure that fetches or pulls in canopy,
     or pulls a primary the trio runs from (canopy, cascor, or juniper-data, whose editable install serves the trio's
     data service)?
4. **The handoff chain and the landing.** After this lands, `main` holds the ledger, the Lane A handoffs, the parent
   handoff and the INDEX. Read all of them at `33d3605e`, the round handoffs among them.
   - Will a reader of each, today and after turing's Phase 17 lands, get one consistent answer to these: which phase
     records items 34 and 20, and in what order the two PRs land; which item number and finding id come next; what
     the triage prints; what O2, O13 and O18 ask; which handoff is current on which host, and how a further round is
     run; what the cleanup removes, how, from where, by whom, and what it keeps?
   - Check each command in h1025's landing recipe against the tools and the GitHub API, among them the messages to
     turing and their recipient.
   - Check h1025's "Changed by this session" against `git diff --name-only f694a450 33d3605e`, and Phase 16's PR body
     draft's Files list and counts against the diff and the ledger.
   - Find what has landed on `main` since `f694a450`, with `gh api` GETs only. Does any of it touch a path this branch
     changes, or a number this branch states?
