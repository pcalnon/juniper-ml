# Lane 16P-R12B — adversarial on round 11's changes: the kill rule's narrowed exception, copy-first removals, the G-TMP step under a DIRTY #2360, the leg restart (Phase 16, round 12)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR12_common_brief.md`,
which is the only working-tree file you may read. Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round12/lane16PR12B/`.

Your entry point is **round 11's findings against what was done with them, and what lands next**.

1. **Did round 11 get answered?** Read the round-11 report archive in full. For every MAJOR, MINOR and NIT in it, say
   whether round 11's pass, or a change outside it in `git diff 6a098df8 4dcd0cd7`, took it, took it in part, or left
   it. Judge each form taken differently from the one proposed, and name any finding taken wrongly and any new error a
   correction introduced.
2. **The kill rule's exception.** Read it in item 29, h1025's rule, O13 and the PR body draft. Can the owner stop or
   restart the trio by the stack's own `--down` and `--up` on its default ports, with a run directory of its own,
   without touching a leg or a guard file, given that the trio's own pid files are gone? Is it worded the same in all
   four places?
3. **Copy-first removals.** Is the condition now in every step of the artifact that removes a worktree or a tree, and
   can a reader carry it out as written (what to copy, where, and how to know it is done)?
4. **The G-TMP step, now that #2360 is no longer DIRTY.** h1025 offers `update-branch`, or "a signed merge of `main`
   that resolves its conflict". `util/push_signed_commit.py` and GraphQL `createCommitOnBranch` make single-parent
   commits, but `96c54b9f` is a two-parent merge that GitHub committed and signed (the common brief's "Since the
   freeze"). Check its `CHANGELOG.md` against `edb1d0fe`'s and `ff6cc37d`'s (`gh api` GETs, compared in scratch with
   Python or `git merge-file`) for a lost or duplicated entry. Then say what h1025's G-TMP step, item 29 and the PR
   body draft should now say, given #2360's armed auto-merge, its five failing checks and `main`'s red duplicati
   tests: whether Phase 16 can still land first, what must happen before #2360's checks pass (its `AGENTS.md` date,
   the duplicati fix, and the baseline once `main` holds Phase 16's files), and whether anything there now reads
   wrongly.
5. **The leg restart.** Follow the restart as now written, for a service leg and a demo leg: the commands' working
   directory, the stdout log copy, the `down`, the `up` with its settings and `TMPDIR`, and the demo stop. Does
   anything else now read wrongly?
6. **The handoff chain and the landing.** Check h1025's Supersedes line, recipe and Changed list, and the PR body
   draft, against `git diff --name-only f694a450 4dcd0cd7`. Find what has landed on `main` since `f694a450` with
   `gh api` GETs only. Does any of it, or any open `/tmp` PR's new commit, touch a path this branch changes or make a
   statement in it false?
