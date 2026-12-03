# Handoff: LMU skill-study reevaluation -- design landed (v0.4, three review rounds); Phase 1 next, pre-registration first

**Written**: 2026-12-03 (UTC) by session `2423cb40` ("LMU Recurrence Model Equities Skill Study Reevaluation"),
worktree `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor`.
**Landed by**: juniper-ml#2758 (this handoff is in it).
**Merge approval**: granted by the Overtoad for this arc (prompt of 2026-12-03, verbatim in the plan's Appendix A).
**Plan of record**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` (v0.4).
**Evidence and review records**: `reports/2026-12-03_lmu-skill-reevaluation/` (its `README.md` indexes them).

## Goal

The Overtoad asked why the LMU equities skill study (`notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`)
found no skill, through six lines of inquiry. Each line is designed in the plan, then executed, reviewed by independent
adversarial agents at the plan's stated rigor, landed and merged:

- L0, an implementation audit against Voelker, Kajić and Eliasmith (2019);
- L1, a literature review;
- L2, best practices and gap analysis;
- L3, topology visualisation;
- L4, known-good implementations;
- L5, known-outcome benchmarks.

The design review added LD, a dataset audit. The synthesis S gives each explanation E0 to E7 a verdict on presence and
on explanatory share (plan Part 1.2).

## Completed (Phase 0)

- **The plan**: v0.1 to v0.4 over three design-review rounds (plan Part 14), with no BLOCKER in the last.
  - Rounds: 4 lanes, then 3, then 2; 183 findings in all (87, 60, 36).
  - Every finding was accepted. The records are `reports/2026-12-03_lmu-skill-reevaluation/validation/design_round{1,2,3}_record.md`.
- **Discoveries**, each re-derived by the orchestrator (plan Part 3.3). The owning line re-derives each again.
  - juniper-recurrence#248 (filed, with a comment): the eigendecomposition-route ZOH loses accuracy as d grows.
    - The normwise memory error is 4e-9 at d 16, 3e-8 at d 17, 1e-6 at d 20, about 1e-4 at d 24 and 4-5% at d 32.
    - The study ran d up to 32.
    - Script: `util/ad-hoc/2026-12-03_lmu_reeval_crossing_d_check.py`.
  - juniper-data#562 (filed): `total_shares` is not split-adjusted while `close` is, so `market_cap` is understated by
    the split factor until the first post-split filing.
    - Affected: AAPL, NEE, NVDA (twice), AMZN and GOOGL. GOOGL's shares are also zero-filled.
    - The minting wheel (0.17.1) also zero-fills absent dividend and split columns without a record.
  - The 2019 paper's Mackey-Glass numbers come from a 15-step recall in its own code.
    - The authors fixed it on 2020-01-10 (`abr/keras-lmu` branch `fix-mackey-glass`).
    - The forward numbers are the 2021 parallel-LMU paper's Table 3: `reports/.../evidence/mackey_glass_notebooks.txt`.
- **Owner rulings**: Q1 to Q3 approved ("defaults approved, continue"). Q4 and Q5 run on their defaults. Q6 and Q7
  are open, with defaults (below).
- **Adjacent R1 to R5 arc** (peer `lmu-followups-r1-r5-r5-port-race-root-cause-uutils-mkdir-fix-next`).
  - Told about #248 (R1's threshold fails from d 17; R1 is to re-derive the crossing before choosing a threshold) and
    about #562 (R4 is to cite it and does not change those columns).
  - R5 (juniper-ml#2752) was NOT merged at handoff. That arc will message when it merges. Until then: **no experiment
    stacks or suites here**.
  - R1 to R4 move to a fresh session via
    `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-03_lmu-followups-r5-round2-land-fix-present-uutils-report-then-r2-r1-r3-r4.md`
    (in that arc's worktree `enchanted-jingling-mccarthy`). Find its current name with ListAgents before messaging.

## Remaining, in order (plan Part 4.2)

1. **Ask the Overtoad Q6 and Q7 early** (plan Part 13).
   - Q6: what skill is "required". The SESOI's economic fallback needs an amount before L5's pre-registration freezes.
   - Q7: isolated virtual environments for L5's baselines and T1.4's old juniper-data. Needed before Phase 2.
   - Release waiting peers before asking: an owner dialog blocks the session.
2. **The Phase-1 pre-registration** (plan Part 10).
   - It fixes the rules that LD's, L0's (incl. N8) and L1's evidence will be read by: the SESOI derivation rule, the
     share-verdict rules and the N3/N4 gates.
   - It also ratifies the statistical decision rules of Parts 1.2, 10 and 11, which bind only once ratified.
   - Its own review round, then push it and record its sha256 BEFORE any LD, L0 or L1 result is read.
3. **Phase 1, in parallel**: LD (dataset audit; owns #562), L0 (audit; extends #248), L1 (literature; raw-capture claim
   discipline), L3 (visualisation), and L4's environment build (Q1).
   - Each line gets its own result review (HIGH = 3 lanes; L1 2; L3 1), its own PR, and a merge.
4. **Phases 2 to 4** per the plan.

## Key context

- **Interpreter**: `/opt/miniforge3/envs/JuniperCascor1/bin/python`, always with `-B` and `PYTHONDONTWRITEBYTECODE=1`
  (`-I` ignores that variable).
  - The model imports from the PRIMARY juniper-recurrence checkout (an editable install), which R1 to R3 will change.
  - Every run needs the plan's pin check (Part 4.3): a pinned 0.6.0 copy first on `sys.path`, and sha256 checks of the
    model, the app (0.8.1 wheel) and the harness.
- **Study archive**: `Juniper/backups/2026-12-01_lmu-equities-skill-study/lmu-equities-skill-study-binaries.tar.gz`
  (sha256 prefix `6448748aa37d525a`). Read it in memory, or extract it under `tmp/` and rehome the registries with the
  study's `..._rehome.py`. Never commit price data.
- **Landing**:
  - Never `git commit`. `util/open_signed_pr.py`, then `util/push_signed_commit.py --expected-head <sha>` in batches of
    up to about 300 KB.
  - Merge with `python3 -u util/safe_merge.py --pr N --repo juniper-ml --merge-method squash --execute` (a bare repo
    name), and read its `MERGED` line.
  - Gates: CodeQL prescreen on every `.py` (including under `reports/`), G-TMP, G-PATH, pre-commit, gitleaks
    (pre-commit's cached binary, `dir` mode), the doc-link check with `--exclude tmp`, and a token/email grep.
- **Worktree guard**: it refuses heredocs and commands naming git in complex forms (even the word "GitHub" inside a
  printf). Write scripts with the Write tool and run them on their own.
- **Agent briefs**:
  - Tell lanes to refute, not confirm, and to re-derive from the source.
  - Output goes to `findings.txt` and `fixes.json` (never `.md`).
  - Forbid printing the environment and sending the owner's email anywhere; forbid `/tmp`, stacks, the reaper and
    `KILL_WORKERS`.
  - Apply fixes with `util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py`. Its NOT-FOUND entries are collisions to merge
    by hand.
- **Scratch** (keep under the retention rule until the arc no longer needs it): `tmp/reeval/` (`RUNNING_LOG.md`, the
  papers' text, the fixed Mackey-Glass notebook, checks) and `tmp/reeval-design-r{1,2,3}/` (lane scratch and probes).
  It lives in this worktree. Check it before any `git worktree remove`.

## Verify the starting state

```bash
cd <a fresh juniper-ml worktree from origin/main>
git log -1 --oneline origin/main            # at or after juniper-ml#2758
sha256sum notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md
grep -n '^\*\*Status\*\*' notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md   # v0.4
gh issue view 2752 --repo pcalnon/juniper-ml --json state --jq .state            # OPEN = the no-stacks hold stands
gh issue view 248 --repo pcalnon/juniper-recurrence --json state --jq .state
gh issue view 562 --repo pcalnon/juniper-data --json state --jq .state
PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -I -B util/ad-hoc/2026-12-03_lmu_reeval_crossing_d_check.py
```

The last command prints d16 4e-09 and d17 3e-08 at both theta, unless the model's ZOH has been fixed.
