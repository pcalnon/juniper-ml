# Orchestrator: the first live line edits ran, 5 of 7; O8 (local role agents) is next

Continue the local-LLM orchestrator work arc of
`notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` ("the orchestrator plan",
0.21.0, in juniper-ml), with phase O8. **Merge approval** for this work arc was granted by the Overtoad, and so was
approval to remove this arc's merged worktrees and branches. Cut no release unless the Overtoad asks.

**Written**: 2026-12-26 by Amp thread `T-01a2b40a-209e-74cb-b01a-19a0da811b96`
(<https://ampcode.com/threads/T-01a2b40a-209e-74cb-b01a-19a0da811b96>), on yamaguchi. It continued
`HANDOFF_2026-12-26_orchestrator-o7-moved-to-juniper-orchestrator-o8-next.md` ("the predecessor"), which says where the
code lives (juniper-orchestrator) and what stays in juniper-ml; read its "The code moved" and "Rules this arc follows"
sections, which still hold. Every `HANDOFF_*` file named here is in juniper-ml's
`prompts/thread-handoff_automated-prompts/`.

## Status

| Item | Where | State |
| --- | --- | --- |
| First live line edits: `le12` tasks 1, 2, 4, 5, 7, 8, 12 (attempts 241 to 247) | the orchestrator plan's §9.16 | 5 passed and landed, 2 failed and escalated to T2 |
| The five landed lines, the plan's §9.16, the evidence and three ad-hoc scripts | juniper-ml#3154 | this handoff's PR |
| Row 17's tasks 1 and 5, row 22's task 19 | the orchestrator's database | `done`, each verified by its own check |
| `le12` tasks 6, 10, 11 (held) and 9 (premise gone) | decisions 11 and 12 | wait for row 22's lead |
| Attempt 242's lost verdict ("database is locked") | the orchestrator plan's §9.16 | repaired in the database; **no fix in the code** |

Live state at writing: `app/current` → `app/88e3a469f892`, deployed from juniper-orchestrator; worker idle; queue 225
done and 1 failed (job 213, the lost verdict); certifications: dict-entry 3 of 3, **line-edit 5 of 7**. A third
line-edit failure in any of the next four live attempts de-certifies it. Open arcs: row10, row17, row11, row22, o5r2,
le12, all targeting juniper-ml.

## What the next session does

1. Verify the state (commands below).
2. **Ask the Overtoad whether the lost-verdict fix comes before O8.** It is not authorized. It is a change to
   juniper-orchestrator: a longer SQLite busy timeout in `util/orchestrator/db.py`'s `connect`, and a `finally` block in
   `util/orchestrator/local_attempt.py`'s `run` whose escalation and sandbox removal do not depend on the verdict write
   succeeding, with a test that fails without it. Until it lands, a failed verdict write leaves a live attempt
   `running`, its failure uncounted by the de-certification rule. The cause of the lock is not established (§9.16 of
   the orchestrator plan gives the timeline and the probe that did not reproduce it).
3. **Start O8, local role agents**, which the Overtoad ruled starts once the live line edits are complete
   (2026-12-26). The orchestrator plan's §9 table and §11.3 item 3 define it: the adversarial checker, content
   verifier, component builder, researcher and link checker each run on a local model in shadow beside a cloud agent
   on the same work, each with its own context pack and gates, and each is certified like a task category. Its
   done-when: each role runs on a local model in shadow, and its findings are compared with a cloud agent's. Nothing
   of O8 is designed yet. Start with a design the Overtoad can rule on: what each role takes in and returns, what
   "shadow beside a cloud agent" compares, and what a role's certification bar is.
4. Do **not** queue o5r2's tasks 1 to 3, `le12`'s tasks 6, 9, 10 and 11, or task 3 (hard exclusion, settled).

Two findings from the live round that bear on O8's design: a failed check gives the model only "exit 1", because the
checks are chains of `grep -q`, so neither failed attempt recovered in its second round; and both failures broke an
instruction to keep or add something, the same two tasks that failed in shadow.

## Verify the starting state

```bash
P=~/.local/share/juniper/orchestrator
C="env -u ANTHROPIC_API_KEY $P/runner/bin/python $P/app/current/util/orchestrator/cli.py"
readlink $P/app/current; cat $P/app/current/.deployed-from   # .../juniper-orchestrator
$C status | grep -E '^certified|^worker|^queue|^watchdog'    # line-edit: 5 of the last 7
$C status --arc le12 | grep -E '^  routes|^  #'              # 1, 4, 7, 8, 12 done; 2 and 5 escalated
O=/home/pcalnon/Development/python/Juniper/juniper-orchestrator
git -C $O fetch -q && git -C $O log -3 --oneline origin/main  # 88e3a46
M=/home/pcalnon/Development/python/Juniper/juniper-ml
git -C $M fetch -q origin main && git -C $M log -5 --oneline origin/main   # juniper-ml#3154 merged
gh pr view 3154 --repo pcalnon/juniper-ml --json state,mergeCommit --jq '.state, .mergeCommit.oid'
```

Git state at writing: juniper-orchestrator `main` at `88e3a46`, clean. juniper-ml's primary checkout is on `main` at
`fbb17c842`, behind `origin/main`, with an uncommitted `.amp/settings.json` change this arc did not make; leave both
alone (`queue add` takes that checkout's `HEAD` as its default base, so pass `--base origin/main` after a fetch when
the base matters). This arc's worktree,
`Juniper/worktrees/juniper-ml--docs--orch-live-line-edits--20261226-1744--48b2058e` (branch
`docs/orch-live-line-edits`), is sessions 7, 8 and 9's working directory in the database; remove it once
juniper-ml#3154 is merged, after checking its `tmp/` against the retention rule. Scratch files of this session are
in juniper-ml's `tmp/orch-live-le/` (a database copy, a status dump, the PR body) and may be deleted.

## Rules added to the predecessor's

- Do not run `git fetch`, `git worktree add` or other heavy writes on `/home` while a live attempt is finishing, until
  the lost-verdict fix lands: that coincided with the one lost verdict.
- After any `failed` queue job whose error is not the model's, check for an attempt left `running`
  (`SELECT id FROM attempts WHERE state = 'running'`) before reading the live record.
- A landed live task needs a landing check before its `report --state done`: its attempt check compares against
  `HEAD`. `util/ad-hoc/2026-12-26_orch_live_le_landing.py` is the pattern.
