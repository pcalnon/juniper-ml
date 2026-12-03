# Handoff: LMU skill-study reevaluation -- design landed (v0.4, three review rounds); Phase 1 next, pre-registration first

**Written**: 2026-12-03 (UTC) by session `2423cb40` ("LMU Recurrence Model Equities Skill Study Reevaluation"),
worktree `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor`.
**Landed by**: juniper-ml#2758 (this handoff is in it).
**Updated**: 2026-12-03 (UTC) by the same session. The Overtoad's rulings on Q6 and Q7 are integrated ("Owner rulings
on Q6 and Q7", below). The plan's Part 13 does not record them yet: that is the first remaining step.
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
  were RULED on 2026-12-03, after the plan landed: verbatim and consequences in the next section.
- **Adjacent R1 to R5 arc** (peer `lmu-followups-r1-r5-r5-port-race-root-cause-uutils-mkdir-fix-next`).
  - Told about #248 (R1's threshold fails from d 17; R1 is to re-derive the crossing before choosing a threshold) and
    about #562 (R4 is to cite it and does not change those columns).
  - R5 (juniper-ml#2752) was NOT merged at handoff. That arc will message when it merges. Until then: **no experiment
    stacks or suites here**.
  - R1 to R4 move to a fresh session via
    `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-03_lmu-followups-r5-round2-land-fix-present-uutils-report-then-r2-r1-r3-r4.md`
    (in that arc's worktree `enchanted-jingling-mccarthy`). Find its current name with ListAgents before messaging.

## Owner rulings on Q6 and Q7 (2026-12-03)

### Verbatim

```text
6. Specification of Requirements:
    - Skill Level: The intention is to maximize, to the extent practicable, the equities dataset prediction accuracy above the minimum, acceptable threshold for each use-case.
    - Skill Constraints:
      - Metric: skill effectiveness based on prediction accuracy across various time intervals.
      - Horizon: skill effectiveness calculated for various time intervals--on the order of single digit days, weeks, and months.
      - Threshold: skill effectiveness evaluated with success thresholds based on meeting a use-case-specific, "fit for purpose" criterion.
      - Datasets: skill effectiveness measured primarily against continuous equities data with inconsistent sampling rates.
      - Target: skill effectiveness determined by meeting or exceeding use-case specific, metric value thresholds, for specified datasets, accross applicable time horizons, with higher priority given to shorter time intervals.
    - Skill Use-Cases: Required Skills are needed for the following use-cases, in approximate, decreasing order of priority:
      - Making "Human Supervised" Trading Decisions
      - Making and Supporting Rigorously Validated Research Claims
      - Risk Forecasts for Equity Positions
      - Model Architecture and Operation Validation
      - Model Performance Evaluation
7. Ultimately, the juniper-recurrence should have its own Conda environment (as juniper-harcot already does). Scikit-learn, statsmodels, arch, LightGBM, and any other required libraries, packages, or toolsets should be included in the juniper-recurrence conda environment. If temporary work-arounds are needed to avoid blockers and preserve momentum for the LMU Recurrence Model Equities Skill Study, we can employ a phased approach with intermediate steps as necessary.
```

### What Q6 changes

- **The criterion.** "Skill" is no longer one test. Under the study's A.6, skill meant beating a constant predictor on
  the next-day return. Now it means meeting or exceeding a use-case-specific, fit-for-purpose threshold, for specified
  datasets, across horizons, and maximising accuracy above that threshold where practicable. This also settles plan
  Part 1.2's SESOI fallback: the smallest effect of interest for each use case comes from that use case's threshold.
- **Use cases, in the Overtoad's priority order:**
  1. human-supervised trading decisions;
  2. rigorously validated research claims;
  3. risk forecasts for equity positions;
  4. model architecture and operation validation;
  5. model performance evaluation.

  The synthesis (S) orders its verdicts and recommendations by this list.
- **Horizons.** Single-digit days, weeks and months, with shorter horizons first. The study measured the next day only.
  - L5's reframed targets (T3.5, today 5 and 22 days) and the pooled design widen to a horizon grid that covers days,
    weeks and months.
  - The grid is fixed in the pre-registration, with T3.5's lag rule for overlapping targets.
- **Metric.** "Prediction accuracy across various time intervals" is not yet a computable metric. The pre-registration
  proposes, per use case, the concrete metrics and their thresholds, as a use-case by horizon table for the Overtoad to
  ratify. A metric or threshold is fixed before any result is read against it.
  - Candidate metrics, not rulings:
    - trading decisions: directional hit rate and economic value net of costs;
    - research claims: out-of-sample R2 against the historical mean, with multiple-testing control at a stated power;
    - risk forecasts: a volatility-forecast loss that stays valid under a noisy proxy, against HAR and GARCH;
    - architecture validation: the known-outcome benchmarks of L4 and L5;
    - performance evaluation: the full panel.
  - The thresholds' numbers come from L1's sources and each use case's economics, with the reasoning written down.
- **Datasets.** The Overtoad named continuous equities data with inconsistent sampling rates as the primary condition.
  So the real trading calendar (weekend and holiday gaps) stays in every equities benchmark rather than being
  regularised. The model's Δt handling (L0's J1 and J8; L1's RQ6) is central, not a side issue.

### What Q7 changes (a phased approach, as the Overtoad allowed)

- **Target state.** juniper-recurrence gets its own conda environment, as juniper-harcot has.
  - The spec lives in the juniper-recurrence repo, mirroring `juniper-harcot/conf/conda_environment.yaml` (name
    `JuniperHarcot`, `python=3.14`). The name `JuniperRecurrence` is suggested for consistency; the Overtoad may rename it.
  - It carries the model's and the app's dependencies, plus scikit-learn, statsmodels, arch, LightGBM and whatever else
    the arc needs (pandas, mpmath).
  - Both juniper-recurrence packages require Python >= 3.12. Check on the day of the build that conda-forge has
    LightGBM and arch for the chosen Python.
  - `juniper-recurrence/AGENTS.md` (line 155) says today that no dedicated on-host conda environment carries the app's
    dependencies; the spec's PR updates it.
- **Phase A (now; keeps momentum).** Model work stays on `JuniperCascor1`, which reproduces the study bit for bit.
  Where a baseline needs a package that environment lacks before the new one exists, an isolated virtual environment
  under `tmp/` on Q1's terms bridges the gap. No conda environment is changed in this phase.
- **Phase B (in parallel with Phase 1; needed before Phase 2's L5 baselines).**
  - Write the spec in juniper-recurrence as a small PR. Tell the adjacent R1-R4 session first: juniper-recurrence is
    where R1 to R3 edit, and plan Part 4.3 fences that repo.
  - Then create the environment on the host and record its package versions.
  - The parent `Juniper/AGENTS.md` conda table is unversioned and edited by the Overtoad: tell the Overtoad, do not edit it.
- **Phase C.** Move the arc's runs to the new environment only after its numerics reproduce the study's stored values,
  as the study's own parity checks (its B.1 and B.5) did: bit-exact, or with every difference documented. A different
  numpy or BLAS can change digits.

## Remaining, in order (plan Part 4.2)

1. **Record the Q6 and Q7 rulings in the plan.** In Part 13, mark both RULED and point to this handoff for the verbatim
   text. Carry Q6's consequences into Parts 1.2, 10 and 11 (the SESOI source, the horizon grid, the use-case order) and
   Q7's phases into Parts 4.4 and 13. Land it as a small PR of its own, or as the first commit of the pre-registration's
   PR.
2. **The Phase-1 pre-registration** (plan Part 10).
   - It fixes the rules that LD's, L0's (incl. N8) and L1's evidence will be read by: the SESOI derivation rule (now per
     use case, from Q6), the share-verdict rules and the N3/N4 gates.
   - It proposes the use case by horizon table of metrics and thresholds (Q6) for the Overtoad to ratify.
   - It also ratifies the statistical decision rules of Parts 1.2, 10 and 11, which bind only once ratified.
   - Its own review round, then push it and record its sha256 BEFORE any LD, L0 or L1 result is read.
3. **Phase 1, in parallel**: LD (dataset audit; owns #562), L0 (audit; extends #248), L1 (literature; raw-capture claim
   discipline), L3 (visualisation), L4's environment build (Q1), and Q7's Phase B (the juniper-recurrence conda
   environment).
   - Each line gets its own result review (HIGH = 3 lanes; L1 2; L3 1), its own PR, and a merge.
4. **Phases 2 to 4** per the plan, the shorter horizons first (Q6).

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
