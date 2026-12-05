# Handoff: LMU follow-ups -- model 0.8.0 and juniper-data 0.18.0 wait at their PyPI gates; R3b and the app 0.9.0 release next

**Written**: 2026-12-05 ~08:50Z (`date -u`) by session `velvet-stirring-hippo`.
- **Worktree**: `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/velvet-stirring-hippo`, branch
  `worktree-velvet-stirring-hippo`. Nothing is committed locally; this handoff, its predecessor and the security-header
  script land in one juniper-ml PR.
- **Durable copy** (survives `git worktree remove`): the primary checkout's
  `tmp/lmu-followups-20261204/s-velvet-stirring-hippo/`: the scripts, both releases' previews and filled notes, the two
  release-day reviews (`review-data-0.18.0/`, `review2-data-0.18.0/`), the ceremony logs (`ceremony/`), the bench-cap
  and #252 records.
- **Merge approval**: granted by the Overtoad for this arc (again on 2026-12-05). **Every PyPI gate is the Overtoad's:
  never approve one.**
- **Predecessor**: `HANDOFF_2026-12-04_lmu-followups-r4-r3a-opened-releases-252-r3b-next.md` (archived in the same PR).

## Goal

Once the Overtoad approves model 0.8.0's gate, land R3b (closes juniper-recurrence#247), then cut the app's one
release, 0.9.0.

## Completed in this session

- **Model 0.8.0, at its `pypi` gate.** Ceiling juniper-recurrence#263 (`06bb05b5`, the app's three model pins
  `<0.9.0`), then the proposal #262 (`13cd98ee`). The release train's ceremony cut `juniper-recurrence-model-v0.8.0` on
  `13cd98ee` at 07:07Z. Publish run 47492427055: Build, TestPyPI and the install check are green, and `pypi` is pending.
  Approve by **2027-01-04** (day 30); GitHub cancels it on 2027-01-09. Notes archive juniper-ml#2908: MERGED.
- **#252 = juniper-recurrence#264, MERGED `b976f507`.** The floor `>=0.7.0,<0.9.0` in the three pins, the GCV abstention
  stated without a version condition (`settings.py`, `schemas.py`, README), and the lock moved model 0.6.0 -> 0.7.0 alone
  (31 pins). The app suite passed against the published 0.7.0 (568 on Python 3.12 to 3.14).
- **Bench caps = juniper-recurrence#265, MERGED `5dbda748`**: `[bench]` and `[bench-equities]` admit
  `juniper-data<0.19.0`. The bench passed against 0.18.0's tree (40 passed, 1 skipped).
- **juniper-data 0.18.0, at its `pypi` gate.** The proposal juniper-data#565 (`5d842200`) is hand-made in the four-file
  shape (the train looks for `juniper_data/_version.py`; the carrier is `__init__.py`'s fallback), on a `release/`
  branch. It carries:
  - the `[api]` floor `juniper-service-core>=0.7.2`;
  - P3 D-07's retro-note, with `BREAKING (contract):` on `[0.17.0]`'s #437 entry;
  - a CHANGELOG entry for the image lock's 56 pin moves;
  - W5.7 (#486) moved to `### Changed` as `BREAKING (default):` (this session's call, by D-07's logic; the PR body
    says so);
  - the fixes of two independent release-day reviews (21 findings, 8 of them must-fix; then 5).
  
  The local ceremony (`--target-sha 5d842200`) cut `v0.18.0` at 08:38Z. Publish run 47500120282 is green to `pypi`,
  pending; approve by **2027-01-04**. GHCR serves `0.18.0`. The security header is filled in the Release body and the
  archive, from `util/ad-hoc/2026-12-05_juniper_data_0_18_0_security_notes_header.py`. Archive juniper-ml#2910
  (auto-merge armed; its fill commit `279d23d9` is signed).
- **The Overtoad's rulings, 2026-12-05:**
  1. Cut data 0.18.0 now, **waiving R-DATA-2's gates P3-03 and P3-09** (consolidated plan §5; a later release
     carries them), with the items already ruled for 0.18.0.
  2. **The app is released once, as 0.9.0, after R3b**, carrying #252, R3b and ruling 1 of 2026-11-09's floors.

## Remaining work, in order

1. Confirm juniper-ml#2910 and this handoff's PR MERGED.
2. **After the Overtoad approves each gate**, verify it from the version endpoint (`/pypi/<pkg>/<ver>/json` answers
   200; the aggregate endpoint lags), and that PyPI's files carry TestPyPI's sha256 (the one-artifact contract).
3. **R3b** (closes #247), once model 0.8.0 is on PyPI (the app's CI installs the model from PyPI under the pin):
   - App: `alignment: Literal["previous", "current"] = "previous"` on `TrainRequest` and `CrossValRequest`, passed
     through `build_lmu_regressor` (`_readout.py`) and the CLI (`main.py`). For `"current"` with a linear GCV readout,
     log a WARNING; every readout is accepted (no refusal).
   - Also in the app: `ReadoutDiagnostics.alignment`; the floor `juniper-recurrence-model>=0.8.0,<0.9.0` in the three
     pins; a targeted lock move 0.7.0 -> 0.8.0 with a dated header paragraph (#264's is the model); tests, docs,
     CHANGELOG.
   - juniper-ml: add `"alignment"` to `TRAIN_KEYS_RECURRENCE` (`util/experiments/run_experiment.py`), with a test.
4. **App 0.9.0** (one release): #252, R3b, and the floors `juniper-observability>=0.4.2` and
   `juniper-service-core>=0.7.2` (R19 of `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`;
   the lock already pins both). After it, juniper-ml's `[recurrence]` caps (`juniper-recurrence<0.9.0`,
   `juniper-recurrence-model<0.7.0`) hold the meta-package back: whether a meta release follows is the Overtoad's.
5. **Not this arc's to take unasked:**
   - P3-03 and P3-09 (unowned);
   - juniper-data's docs still say the Dependabot store lacks `CODECOV_TOKEN` (review finding D18-21);
   - juniper-deploy's data image pin can move to 0.18.0 after PyPI (the Overtoad's call);
   - juniper-ml#2831 (the study harness's `ProtoLMU` against the read-only `alignment`), for the reevaluation arc;
   - harcot#31; canopy's schema snapshot for `feature_set`; #248 stays UNOWNED.

## Key context

- **Landing.** No local commit. Open with `util/open_signed_pr.py`, add to a branch with `util/push_signed_commit.py`
  (`--expected-head`), merge with `util/safe_merge.py` and read its `MERGED` line. Blob-check every whole-file upload's
  base first: `tmp/lmu-followups-20261204/r2-review/check_base_blobs.py` in the primary.
- **The worktree guard** refuses compound commands that name git, and reads "GitHub" or `origin/main` inside one as
  git: put such logic in a script.
- **Cut order that worked for a sibling security release**: in the ceremony-traps memory, section "2026-12-05".
  `fill_after_cut.bash` (the durable copy's `ceremony/`) refuses unless both published copies equal the reviewed render.
- **Interpreters.** juniper-data: `/opt/miniforge3/envs/JuniperData/bin/python -B`. The app at CI's resolution: a fresh
  venv. The AGENTS.md lints are in `JuniperCascor1`'s `bin/`.
- **Memory.** The arc's file is `project_lmu_followups_r1_r5_arc_2026-12-02.md`. `MEMORY.md` is 24.3 KB against a 20 KB
  target: add nothing without trimming.
- Never write under `/tmp`; never print an environ.

## Verify the starting state

```bash
gh pr view 2910 --repo pcalnon/juniper-ml --json state --jq .state                      # MERGED
gh run view 47492427055 --repo pcalnon/juniper-recurrence --json status --jq .status     # waiting until approved
gh run view 47500120282 --repo pcalnon/juniper-data --json status --jq .status           # waiting until approved
curl -s -o /dev/null -w '%{http_code}\n' https://pypi.org/pypi/juniper-recurrence-model/0.8.0/json   # 404 until approved
curl -s -o /dev/null -w '%{http_code}\n' https://pypi.org/pypi/juniper-data/0.18.0/json              # 404 until approved
gh issue view 247 --repo pcalnon/juniper-recurrence --json state --jq .state             # OPEN until R3b
gh api repos/pcalnon/juniper-recurrence/commits/main --jq .sha                           # 5dbda748... or later
```
