# LMU follow-ups: the recurrence releases are verified on PyPI; juniper-ml 0.11.7 is cut and waits at its `pypi` gate

PyPI serves juniper-recurrence-model 0.8.1, juniper-recurrence-client 0.4.0 and juniper-recurrence 0.9.1, each equal to
TestPyPI and to its tag. juniper-ml 0.11.7, which publishes the `[recurrence]` pin
`juniper-recurrence-client>=0.3.0,<0.5.0`, is cut and parked at the `pypi` gate of publish run **50733051882**. The gate
is the Overtoad's: **never approve it.** **Merge approval** for this work arc was granted by the Overtoad.

**Written**: 2026-12-21 ~05:15Z (`date -u`) by Amp thread `T-01a2954b-667c-71ea-9b3a-ce30cfd95cd8`
(<https://ampcode.com/threads/T-01a2954b-667c-71ea-9b3a-ce30cfd95cd8>). It continued
`HANDOFF_2026-12-20_lmu-followups-rec-model-0-8-1-client-0-4-0-app-0-9-1-at-pypi-gates.md` ("the predecessor"). Every
`HANDOFF_*` file named here is in `prompts/thread-handoff_automated-prompts/`.

- **Durable copy**: the primary's `tmp/lmu-followups-20261204/s-amp-T-01a2954b/`: `verify/` (the recurrence verifier's
  real and control logs) and `ml0117/` (manifests, the simulation log, every render, `review-r1/{a,b,c}/` and
  `review-r2/`, the co-change and fill outputs, `ceremony/` with `fill_after_cut.bash` and its logs).

## Status

| Item | Where | State |
|---|---|---|
| Recurrence model 0.8.1, client 0.4.0, app 0.9.1 | PyPI | verified by `util/ad-hoc/2026-12-21_verify_recurrence_model_0_8_1_client_0_4_0_app_0_9_1_published.py`: 0 failed checks; `--control` (0.8.0, 0.3.1, 0.9.0) fails the three content checks, exit 1 |
| juniper-ml 0.11.7 proposal | juniper-ml#3044, merge `fd18f3d0` | MERGED; its `ci.yml` run 50730885206 succeeded |
| Release `v0.11.7` | tag at `fd18f3d0`, Latest | cut by the local ceremony (`--target-sha`); Overview, Primary focus and Known Issues filled in both copies |
| Archive PR | juniper-ml#3045 (`release-notes/juniper-ml-v0.11.7`, head `418a06f6` = the fill) | MERGED; the archive on `main` and the Release body equal the reviewed filled text |
| Publish run 50733051882 | Build, TestPyPI, TestPyPI install: success; `Publish to PyPI` waiting, `pending_deployments` = `pypi` | **the Overtoad's gate; approve by 2027-01-20** |

TestPyPI serves 0.11.7; PyPI answers 404 until the gate.

## Decisions this session made (the Overtoad may change them)

- **0.11.7 is a PATCH.** `detect.py` proposed `minor` / 0.12.0 (repository `feat:` commits; the only shipping change is
  #3037's cap). `util/ad-hoc/2026-12-21_juniper_ml_0_11_7_manifest_override.py` set 0.11.7 after asserting detect's entry.
- **The notes were reviewed twice** (three reviewers, then one on the corrections; 0 MUST-FIX in round 2).
  `util/ad-hoc/2026-12-21_juniper_ml_0_11_7_cut_cochanges.py` applies 4 `docs/REFERENCE.md` edits (the compatibility
  paragraph) and 26 rewordings inside `[0.11.7]`, among them one new entry for the merged test PRs #2987, #2989, #2991.
  juniper-ml#3042 (stage 2, part 1) merged before the proposal; its entry is in `[0.11.7]`, marked unreleased (its
  service-core behaviors ship in service-core 0.8.0, which `[tools]` caps out).
- **Known Issues** (`util/ad-hoc/2026-12-21_juniper_ml_0_11_7_known_issues_notes.py`): an env holding client 0.3.1 keeps
  it under a plain `pip install -U` (floor stays 0.3.0); service-core 0.8.0 changes capped out; doc-tools unreleased;
  juniper-recurrence#248; juniper-ml#2831; juniper-data#536; the agent guard's "Still open" spellings.
- **A merge hold**: thread `T-01a295b6-08b5-7188-91e0-38da77a587df` disarmed auto-merge on juniper-ml#3043 and holds its
  `CHANGELOG.md` PRs until told #3044 and #3045 merged. Released on 2026-12-21 after #3045 merged.

## Remaining work

1. Confirm this handoff's PR is MERGED.
2. **After the Overtoad approves the gate**, verify 0.11.7 with a dated copy of
   `util/ad-hoc/2026-12-11_verify_juniper_ml_0_11_6_published.py`: PyPI = TestPyPI by sha256, the sdist equals tag
   `v0.11.7`, METADATA carries `juniper-recurrence-client<0.5.0,>=0.3.0; extra == "recurrence"`, and a `--version 0.11.6`
   control fails that check. Use `/pypi/juniper-ml/0.11.7/json`.
3. Post-release docs, as after 0.11.6: `docs/QUICK_START.md`'s `pip list` sample (it shows 0.11.6's resolution), and the
   parent `Juniper/AGENTS.md` meta-package bullet (unversioned; back up, exact-text script, diff).
4. Carried: `JuniperData` to juniper-data 0.18.0+; the juniper-deploy image pin for app 0.9.1; ml#2831, ml#2945, rec#248;
   the worktree removals the predecessor lists, plus this session's
   `Juniper/worktrees/juniper-ml--read--rec-releases--20261220-1619--923e491c` (now detached at `fd18f3d0`).

## Key context

- The simulator (`util/ad-hoc/2026-10-21_simulate_release_proposal.py`) puts the tree under the primary's `tmp/`, which is
  not a git repo, so `tests/test_soak_ledger.py` fails there (it finds the primary); it passes on a real checkout.
- `--target-sha` HALTs until that commit's `ci.yml` run completes (about 20 minutes for juniper-ml).
- The fill driver refuses unless both published copies equal the reviewed render; run it while the archive PR is still open.

## Changed

- juniper-ml: `pyproject.toml`, `CHANGELOG.md`, `README.md`, `AGENTS.md`, `docs/REFERENCE.md` (#3044); the three
  `util/ad-hoc/2026-12-21_juniper_ml_0_11_7_*` scripts (#3044); `notes/releases/RELEASE_NOTES_v0.11.7.md` (#3045).
- This handoff's PR: this file and `util/ad-hoc/2026-12-21_verify_recurrence_model_0_8_1_client_0_4_0_app_0_9_1_published.py`.

## Verify the state

```bash
gh pr view 3044 --repo pcalnon/juniper-ml --json state --jq .state; gh pr view 3045 --repo pcalnon/juniper-ml --json state --jq .state
gh api repos/pcalnon/juniper-ml/git/ref/tags/v0.11.7 --jq .object.sha                                         # fd18f3d0...
gh api repos/pcalnon/juniper-ml/actions/runs/50733051882/pending_deployments --jq '.[].environment.name'      # pypi until the gate
curl -s -o /dev/null -w '%{http_code}\n' https://pypi.org/pypi/juniper-ml/0.11.7/json                        # 404 until the gate
```
