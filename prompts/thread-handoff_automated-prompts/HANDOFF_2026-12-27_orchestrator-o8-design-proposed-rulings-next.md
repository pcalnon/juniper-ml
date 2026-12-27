# Orchestrator: O8's design is proposed; the Overtoad's rulings come next

Continue the local-LLM orchestrator work arc of
`notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` ("the orchestrator plan",
0.22.0, in juniper-ml), with phase O8. **Merge approval** for this work arc was granted by the Overtoad, and so was
approval to remove this arc's merged worktrees and branches. Cut no release unless the Overtoad asks.

**Written**: 2026-12-27 by Amp thread `T-01a2b4d6-d848-76c2-a8ff-226d3eff068b`
(<https://ampcode.com/threads/T-01a2b4d6-d848-76c2-a8ff-226d3eff068b>), on yamaguchi. It continued
`HANDOFF_2026-12-26_orchestrator-first-live-line-edits-5-of-7-o8-next.md` ("the predecessor"), whose "Rules added to
the predecessor's" still hold, as do the "The code moved" and "Rules this arc follows" sections of
`HANDOFF_2026-12-26_orchestrator-o7-moved-to-juniper-orchestrator-o8-next.md`. Every `HANDOFF_*` file named here is in
juniper-ml's `prompts/thread-handoff_automated-prompts/`.

## Status

| Item | Where | State |
| --- | --- | --- |
| The first live line edits (§9.16 of the orchestrator plan) | juniper-ml#3154 | squash auto-merge enabled |
| O8's design, proposed, six questions (§9.17 of the orchestrator plan), and this handoff | juniper-ml#3154 | added to the same PR on 2026-12-27; nothing of O8 is built |
| The lost-verdict fix in juniper-orchestrator (§9.16) | none | **not authorized**; asked of the Overtoad |

Live state at writing: `app/current` → `app/88e3a469f892`, deployed from juniper-orchestrator; worker idle; queue 225
done and 1 failed (job 213, the repaired lost verdict); no attempt `running`; certifications: dict-entry 3 of 3,
line-edit 5 of 7. Nothing was queued this session.

## What the next session does

1. Verify the state (commands below). If juniper-ml#3154 is still open, run
   `gh api -X PUT repos/pcalnon/juniper-ml/pulls/3154/update-branch` and let auto-merge land it. The ruleset is
   strict, so each move of `main` needs a fresh 20-minute run; on 2026-12-27 `main` moved before the end of three runs
   in a row, which is why the O8 design joined this PR instead of opening its own.
2. Get the Overtoad's rulings, if this thread does not already record them:
   - §9.17's six questions: bundles with no tool loop; the component builder as task categories; the link checker as
     the content verifier's second bundle; the certification bar; replaying the recorded lead verdicts as the
     adversarial checker's first cloud side; and the order (checker, content verifier, researcher).
   - Whether the lost-verdict fix (a longer busy timeout in `util/orchestrator/db.py`'s `connect`, and a `finally` in
     `util/orchestrator/local_attempt.py`'s `run` whose escalation and cleanup do not depend on the verdict write)
     comes before O8's build.
3. Record the rulings in §9.17, then build what they authorize in juniper-orchestrator (its `AGENTS.md` first): the
   design's first step is a `role` attempt kind and `conf/orchestrator/roles.yaml` for the adversarial checker, then a
   replay round over the reviewed attempts in `reports/orchestrator-*/lead-verdicts.tsv` (107 approve, 10 rework), every
   rework included.
4. Do **not** queue o5r2's tasks 1 to 3, `le12`'s tasks 6, 9, 10 and 11, or task 3 (hard exclusion, settled).

## Verify the starting state

```bash
P=~/.local/share/juniper/orchestrator
C="env -u ANTHROPIC_API_KEY $P/runner/bin/python $P/app/current/util/orchestrator/cli.py"
readlink $P/app/current; cat $P/app/current/.deployed-from   # .../juniper-orchestrator
$C status | grep -E '^certified|^worker|^queue|^watchdog'    # line-edit: 5 of the last 7
sqlite3 ~/.local/state/juniper/orchestrator/state.db "SELECT id FROM attempts WHERE state='running'"   # none
M=/home/pcalnon/Development/python/Juniper/juniper-ml
git -C $M fetch -q origin main && git -C $M log -5 --oneline origin/main
gh pr view 3154 --repo pcalnon/juniper-ml --json state,mergeCommit --jq '.state, .mergeCommit.oid'
```

The database is `~/.local/state/juniper/orchestrator/state.db`, not under `~/.local/share/`.

Git state at writing: juniper-orchestrator `main` at `88e3a46`, untouched. juniper-ml's primary checkout is on `main`
behind `origin/main`, with an uncommitted `.amp/settings.json` change no arc session made; leave both alone. Two
worktrees hold juniper-ml#3154's branch: the predecessor's,
`Juniper/worktrees/juniper-ml--docs--orch-live-line-edits--20261226-1744--48b2058e` (branch
`docs/orch-live-line-edits`), and this session's,
`Juniper/worktrees/juniper-ml--docs--orch-o8-design--20261226-1847--2d3e313c` (branch `docs/orch-o8-design`, whose
commits were pushed to `docs/orch-live-line-edits`). Remove both once juniper-ml#3154 merges, after checking their
`tmp/` against the retention rule. Scratch files of this session are in juniper-ml's
`tmp/orch-o8/` and may be deleted.
