# Handoff: LMU skill-study reevaluation -- Phase 1 landed (pre-registration v1.0; LD, L0, L1 part 1, L3); next: the Overtoad's questions, L3's V4, L1 part 2, then Phase 2

**Written**: 2026-12-03 (UTC) by session `411260` ("snug-conjuring-meteor-ef"), worktree
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor`.
**Merge approval**: granted by the Overtoad for this arc (the plan's Appendix A; restated in this session's prompt).
**Plan of record**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` (v0.6).
**Pre-registration of record**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.0, sha256
`8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`, with its log `preregistration_phase1_log.md`.
**Running log (read first)**: `tmp/reeval/RUNNING_LOG.md` in this worktree (every step and agent result, in UTC).

## Goal

Continue the reevaluation of why the LMU equities skill study found no skill. The arc's lines are LD, L0 to L5 and the
synthesis S, testing explanations E0 to E7. Each line is designed, run, reviewed by independent adversarial lanes,
landed and merged.

## Completed in this session (all merged)

| PR | What | Merged (UTC) |
| --- | --- | --- |
| juniper-ml#2761 | plan v0.5: the Q6 and Q7 rulings recorded | 12:59 |
| juniper-ml#2771 | Phase-1 pre-registration v1.0 (rounds PS/PF/PT and S2/F2: 118 findings, 9 BLOCKER, all applied), the pinned environment (`util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py`, `reports/.../infra/`), plan v0.6 | 18:48 |
| juniper-ml#2774 | L3 topology visualization (V1, V2, V3, V5, V6; V4 and V7 pending), one-lane review | 20:11 |
| juniper-ml#2775 | LD dataset audit, three-lane review | 19:42 |
| juniper-ml#2776 | L1 literature review, part 1, two-lane review | 20:32 |
| juniper-ml#2778 | L0 implementation audit vs Voelker et al. 2019, three-lane review | 21:33 |

Line by line:

- **LD**:
  - Only #562's two defects: split-unadjusted `total_shares` and `market_cap`, and GOOGL's zero fill. Everything else
    is bit-exact.
  - Explains the study's C.3 mechanism 3. The carried rows gain no skill.
  - E0's presence is SUPPORTED.
- **L0**:
  - The eigen-route ZOH is DEFECT from d 19 or 20. 137 of the study's 1,004 cells are DEFECT.
  - N8 changes two comparisons and 13 means, but no A.6 outcome and no sign.
  - E1's presence is SUPPORTED.
- **L1 part 1**:
  - The claim discipline was verified: 216 checks, 0 failures.
  - PES and E5 are NOT computed. That is a coverage gap, and part 2 must close it.
- **Issues** (the adjacent R1 to R4 session was told before each was posted):
  - juniper-data: #562 (comment) and #563 (new: the level basis).
  - juniper-recurrence: comments on #248, #245, #246 and #247; new #249 and #250.
  - juniper-ml: new #2780.

## Remaining, in order

1. **Questions for the Overtoad.** Ask in one message, and do not block running work on them.
   - Ratify or change the Q6 table, PR-1.3 of `preregistration_phase1.md`:
     - c = 10 bp per round trip;
     - U2's Sharpe ratio rising from 0.50 to 0.60;
     - delta_3 = 0.02;
     - the horizon grid of 1 to 63 sessions.
   - L1's amendment candidates. They are post hoc, so they are decided in a logged amendment before Phase 2 computes PES
     or E5:
     - L1F-10(c): whether an information ratio enters PR-2.3's Sharpe branch;
     - L1F-9: the ratio margin;
     - L1C-14: a sign convention for the squared mappings, and whether PR-5.4's bounds are one- or two-sided.
   - L0's open points, for S and L5's pre-registration:
     - E1's share has no factor to measure J6, a readout defect;
     - P4's counter-reading would credit ALIGNMENT to E1.
   - The phrase "but rewrite it as described." reached the L3 agent at 14:20:56Z as a user message attached to a tool
     result, with no orchestrator message behind it. Was it the Overtoad's? (L3's review, L3R-4.)
2. **L3's V4.** A small follow-up PR that draws the dead-mode map from `reports/.../l0/n7_operating_points.json`. Its
   shape is in `checks_summary.md`. Commit the PNG as an LFS pointer.
3. **L1 part 2**, before any PES or E5 (the note's Part 9):
   - the missed sources: Becker and Leschinski; Dehkordi et al.; Neely, Rapach, Tu and Zhou; Ferreira and Santa-Clara;
     Welch and Goyal's effects; Goyal, Welch and Zafirov;
   - the 16 full texts never sought, and the Jegadeesh and Lehmann roots;
   - snowballing round 2 and priority 2 (RQ1, RQ2, RQ7, RQ3, RQ8);
   - the stopping rule;
   - its own two-lane review.
4. **Phase 2** (plan Part 4.2):
   - L4's environments (Q1);
   - Q7 Phase B: a juniper-recurrence conda-env spec PR; tell the adjacent arc first;
   - L2, whose D4 rulings come first;
   - LD's PR-4.6 re-selection (a logged deferral), before E0's share;
   - L5's pre-registration, which computes the SESOI and PES values and must close L0's and L1's open points.

## Key context and traps (each cost time today)

- **Interpreter.** `/opt/miniforge3/envs/JuniperCascor1/bin/python -B` with `PYTHONDONTWRITEBYTECODE=1`. Study cells
  reproduce bit-exactly only at ONE BLAS thread. Call `activate()` first; workers re-activate.
- **PNG and JPG files in a signed-API PR must be Git LFS pointers.** `.gitattributes`; #2774's CI pre-commit crashed on
  raw ones. Use `util/ad-hoc/2026-09-23_lfs_pointers_for_api_commit.py`, then `git lfs push --object-id origin
  <literal oids>`, then upload the pointers.
- **The CodeQL prescreen misses two queries that blocked merges**: `py/unused-global-variable` (a module-level loop
  variable never read; #2771) and `py/unnecessary-lambda` (#2776). Run `tmp/reeval/checks/unused_module_loopvars.py`
  and grep for `lambda x: f(x)`.
- **Merging.** `safe_merge.py` gives up after three BEHIND cycles when main is busy (#2778). Re-run it; the auto-merge net
  is armed and is gated on green checks.
- **The privacy guard** refuses any command naming the 0.17.1 generator copy under `tmp/reeval/ld/`, which holds a
  contact address. Read the installed wheel, filtering lines with "@".
- **The worktree guard** refuses a command naming git in a complex form: an API path with `/git/`, a commit message
  naming a git command, or `$(...)` inside a git command. Split the command, use `--commit-body-file`, and pass literal
  arguments.
- **User-Agent.** My L1 brief suggested a User-Agent naming the project, and it went out with L1's requests (disclosed in
  L1's note). Use a generic one, `lit-review/1.0`.
- **Spelling.** `main` spells American, after another session's sweep. This arc's documents are British; leave them to
  that sweep.
- **Scratch to keep** under the retention rule:
  - `tmp/reeval/`: the running log, briefs, pins, archive, `lfs_pointers`, the `ff_backup*` copies, checks and post
    texts;
  - `tmp/reeval-*`: every lane's scratch.

  Check them before any `git worktree remove`.

## Verify the starting state

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor
git fetch origin main && git log -1 --oneline origin/main       # at or after the PR that lands this handoff
sha256sum reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md   # 8f161232...
for n in 2771 2774 2775 2776 2778; do gh pr view $n --repo pcalnon/juniper-ml --json state --jq .state; done   # MERGED x5
PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py check >/dev/null && echo pins-ok
tail -15 tmp/reeval/RUNNING_LOG.md
```

## Git status at handoff

- Branch `worktree-snug-conjuring-meteor`, fast-forwarded to `main` after each landing.
- Uncommitted: this handoff and the README's `ld/`, `l1/` and `l0/` sections, landed together by the PR that carries
  this file.
- L0's files exist locally as untracked copies identical to main. Its 37 annotation PNGs are local raw images whose
  pointers are on main; move them aside before the next fast-forward.
- Nothing is committed locally: every landing goes through `util/open_signed_pr.py` and `util/push_signed_commit.py`.
