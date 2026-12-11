# Handoff: LMU follow-ups -- both deploy pins landed; cut juniper-ml 0.11.6 (the raised `[recurrence]` floors) next

**Written**: 2026-12-11 ~11:10Z (`date -u`) by session `flickering-crunching-brooks`.
- **Worktrees**:
  - juniper-ml `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/flickering-crunching-brooks` is
    detached at `origin/main`, with nothing committed locally. This handoff and the session's two `util/ad-hoc/` scripts
    land on `main` in their own PR:
    - `util/ad-hoc/2026-12-10_deploy_pin_recurrence_0_9_0.py`;
    - `util/ad-hoc/2026-12-11_deploy_pin_data_0_18_0.py`.
  - Both juniper-deploy worktrees this session made, #290's and #291's, are REMOVED. Neither held a `tmp/`.
  - **The dead session `829c2cef`'s worktree is `.claude/worktrees/ethereal-chasing-salamander`; leave it in place.** Its
    `tmp/s-ethereal-chasing-salamander/` holds ml#2926's evidence:
    - `verify-run.txt` and `verify-control.txt`;
    - the PR body;
    - the resolver JSONs.
    The evidence files, without its rebuildable `venv-resolve/`, are copied sha256-identical to the durable folder below.
    The worktree belongs to a dead session, so removing it needs an explicit signal.
- **Durable copies** (they survive `git worktree remove`), in the primary checkout's `tmp/lmu-followups-20261204/`:
  - `s-flickering-crunching-brooks/`:
    - both CHANGELOG entries and both PR bodies;
    - the pre-flight log and the merge logs;
    - both scripts;
    - the handoff's validation findings;
  - `s-829c2cef-ethereal-chasing-salamander/`.
- **Merge approval**: granted by the Overtoad for this arc. **Every PyPI gate is the Overtoad's: never approve one.**
- **Predecessor**: `HANDOFF_2026-12-08_lmu-followups-app-0-9-0-at-pypi-gate-verify-next.md` (on `main` since ml#2922).
  Its steps 1 to 4 are closed (below). Its step 5 carries forward with two sub-items reworded.

## Goal

Cut **juniper-ml 0.11.6**, the meta-package patch release the Overtoad ruled on 2026-12-09.
- Raise `[recurrence]` to `juniper-recurrence>=0.9.0,<0.10.0` and `juniper-recurrence-model>=0.8.0,<0.9.0` "on a
  `release/` branch", then cut 0.11.6 through a GitHub Release.
- `[all]` is the self-reference `juniper-ml[clients,worker,servers,tools,recurrence]`, so it takes the same floors with
  no edit of its own.
- After the cut, `pip install -U "juniper-ml[recurrence]"` moves an environment to app 0.9.0 with model 0.8.0. Today it
  moves an environment holding 0.9.0 back to 0.8.1 with model 0.6.0.
- Run the release to `pypi` pending. The gate is the Overtoad's. After the approval, verify what PyPI serves.

## How the predecessor's steps closed

1. ml#2921 (`c64c6bdc`) and ml#2922 (`d70ffd1d`) are MERGED.
2. **Verify** was done by session `829c2cef` in worktree `ethereal-chasing-salamander`, which wrote no handoff:
   - the PR is ml#2926, MERGED `fff52c24`;
   - the script is `util/ad-hoc/2026-12-08_verify_recurrence_app_0_9_0_published.py`;
   - PyPI equals TestPyPI and the tag, the floors are in METADATA, and 16 of 16 checks pass;
   - the 0.8.1 control fails exactly the 7 content checks.
3. **The Overtoad's two rulings were found unexecuted in that dead session's dialog.** It asked both calls on 2026-12-08
   at 11:43:55Z. The Overtoad answered on 2026-12-09 at 09:56:43Z. The session died on an API error at 10:02:41Z, with
   no tool call after the answer.
   - Meta caps: **"0.11.6, raise floors"**. That is this handoff's goal.
   - Deploy pin: **"Move it now"**. That is **juniper-deploy#290, MERGED `5a7e7a84`** (2026-12-10 23:18:54Z, signed):
     - it moves `juniper-recurrence:0.8.1` -> `0.9.0` (GHCR index `sha256:4ddeff9a…`, revision `bb6116e6`);
     - offline, the image reports model 0.8.0, observability 0.4.2 and service-core 0.7.2;
     - its CHANGELOG entry records the rollback caveat: a snapshot saved with `alignment="current"` restores as
       `"previous"` under 0.8.1.
4. **This session asked a third call: the juniper-data pin.** The Overtoad answered "Move it now" on 2026-12-11 at
   10:43Z. It became **juniper-deploy#291, MERGED `dc4b5224`** (10:50:13Z, signed):
   - it moves `juniper-data:0.17.1` -> `0.18.0`, in both compose services and the Helm tag;
   - GHCR index `sha256:332d76a1…`, revision `5d842200`;
   - the image moves to observability 0.4.4, service-core 0.7.2 and sentry-sdk 3.0.2;
   - the entry records W5.7's breaking default and the opt-in `JUNIPER_DATA_EQUITIES_ALLOW_TRUNCATION`;
   - `--fail-on-stale` exits 0, so no pin in the stack is stale.

## Remaining work, in order

1. **The pre-flight is done.** `util/ad-hoc/2026-10-18_preflight_extras_against_pypi.py`, run with the two floors
   edited in a scratch copy, resolves on Python 3.12, 3.13 and 3.14:
   - `[recurrence]` in 32 packages;
   - `[all]` in 96 packages;
   - recurrence 0.9.0, model 0.8.0, client 0.3.1, data 0.18.0, observability 0.4.4 and service-core 0.7.2.

   Re-run it if PyPI moves.
2. **The floor sites.** Edit them with a dated `util/ad-hoc/` script that asserts exact text. Models:
   `2026-11-06_raise_recurrence_floor_0_8_1.py` (ml#2473) and `2026-11-13_juniper_ml_0_11_5_cut_cochanges.py`.

   The census ran on `main` `3d0d7f09`, every line number checked by an independent agent. It excludes `tmp/`, `notes/`,
   `prompts/`, `reports/`, `CHANGELOG.md` and `util/ad-hoc/`:
   - `pyproject.toml:109-110`.
   - `tests/test_pyproject_extras.py:198-199`, the exact-string test.
   - **`docs/REFERENCE.md:139-140`, the split-column "Available Extras" table.** The package name and the range sit in
     different cells, so a combined-string search cannot see them, and `propose.py`'s docstring (lines 62-67) warns of
     exactly this (ml#1458). `test_reference_extras_table_matches_pyproject` fails until both rows move.
   - `README.md:96`. Then regenerate the compatibility table with `util/ad-hoc/2026-09-21_sync_readme_compat_table.py`,
     and check that `README.md:48` and `:50` moved: they are split-column too.
   - `AGENTS.md:226`, plus its `**Last Updated**:` line (the UTC date, taken at upload).
   - `docs/QUICK_START.md:63`.
   - `docs/REFERENCE.md:189`: the matrix paragraph. Its `recurrence` clause ("0.11.5 sets them to …") must name 0.11.6's
     pins, or `ReferenceCompatibilityMatrixTest` fails.
     - **The matrix has no recurrence column** ("The three `recurrence` pins have no columns here"), and `pyproject.toml`
       is otherwise unchanged since `v0.11.5`, so the `0.11.x` row's cells do not move.
     - The cut also owes the `**Version**` cell at `:113`. The release-train proposal rewrites the four sites that name
       the meta's release.
   - `docs/REFERENCE.md:6333` goes stale: it says `[recurrence]` "floors `juniper-recurrence>=0.8.1,<0.9.0`". Reword it
     to cover 0.11.4 to 0.11.5 and then 0.11.6's floor.
     - `:6338` and `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md:724` carry the same command, a repair recipe for an
       environment still on 0.8.0. It stays true, so treat both alike: leave both, or update both.
3. **The cut.** Follow the order that worked for 0.11.5, in the traps memory's 2026-11-13 section:
   1. Simulate the proposal (`2026-10-21_simulate_release_proposal.py`).
   2. Run the cut script on the copy.
   3. Preview the notes with `2026-09-12_ceremony_notes_preview.py --released-version 0.11.5`.
   4. Get an independent review, then a SECOND review of the corrections.
   5. Run the sequence-safety screens on a probe commit.
   6. Run `propose.py --execute`.
   7. Rebuild the co-change files from the PR branch and `cmp` them with the reviewed copy.
   8. Push with `push_signed_commit.py --expected-head`.
   9. Merge, re-render at the merge SHA, and `cmp` again.
   10. Run `ceremony.py --execute --target-sha <merge sha> --monitor-timeout 30`, then `gh release edit`, then `diff -B`.
   11. Continue until `pypi` is pending, and check `pending_deployments` by hand: an early `PENDING_PYPI_APPROVAL` can
       be premature (trap 6).

   **The floors go on `release/juniper-ml-v0.11.6`**, as the ruling's text says: in the proposal's co-change commit,
   with their CHANGELOG entry placed in `[0.11.6]`.
4. **After the Overtoad's gate, verify.** No existing script does the whole job, so build a dated verifier from two:
   - `util/ad-hoc/2026-11-07_verify_juniper_ml_0_11_4_published.py` reads one version's PyPI metadata. It takes
     `--version` and `--expect`, which checks ONE `requires_dist` entry, so the two floors need two checks or an edit.
     It also takes `--resolve`. It has no `--control` flag and no tag comparison. Its control is a second run,
     `--version 0.11.5`, which must fail the floor check, not die in argparse.
   - `2026-12-08_verify_recurrence_app_0_9_0_published.py` is the model for PyPI = TestPyPI = tag.

   Then update the parent `Juniper/AGENTS.md` released paragraph, as `2026-11-14_parent_agents_released_paragraph_0_11_5.py`
   did. That file is unversioned: edit it with care.
5. **Smokes are owed at the next bring-up, and restarting the stack is the Overtoad's call.** Neither pin PR ran them,
   by the ruling:
   - recurrence: `scripts/test_recurrence_snapshots.sh` and `scripts/test_canopy_recurrence_smoke.sh`;
   - the data and canopy smokes, because the data image's runtime packages moved.
6. **Not this arc's to take unasked.** Carried from the predecessor's step 5, item by item:
   - juniper-recurrence#267 (the client cannot send `alignment`) and #248 (UNOWNED);
   - P3-03 and P3-09; harcot#31; juniper-ml#2831;
   - R19's row in `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`. Both halves are
     cut (data 0.18.0, app 0.9.0) and now deployed by pins, but that document belongs to another arc;
   - `propose.py` does not carry the app README's `**Version**` line;
   - `docs/REFERENCE.md`'s stale `default_ridge` rows (flagged in ml#2917).

## Key context

- **`detect.py` WILL propose MINOR.** It treats `### Added` and `### Changed` entries as features and maps any feature to
  MINOR (`detect.py:109` and `:888`). `[Unreleased]` has both headings. The ruling is **0.11.6**: edit the `--json`
  manifest's `proposed_version` / `proposed_bump` before `propose.py --manifest`, asserting the old values first (the
  0.11.2 trap).
- **`[Unreleased]` becomes the Release body: 1,072 lines under Added, Changed and Fixed, with no `### Security` as of
  `3d0d7f09`.** Re-check at the cut; with no security heading, there is no security header to fill.
  - For every long-lived PR since `v0.11.5`, outline the section's headings and compare them with
    `git show <merge>^:CHANGELOG.md` (the 0.11.5 trap 1: misfiled categories).
  - Run `util/ad-hoc/2026-11-24_released_section_drift.py`.
  - Have a reviewer read the whole rendered body as an outside reader would on release day (the 0.11.5 trap 2: entries
    that contradict each other).
- **A floor under an extra reaches only `pip install -U "pkg[extra]"`, and `pip check` does not check a requirement
  under an extra.** pip does not record which extras were installed. The reviewers measured both with pip 26.2.1 and
  26.3. Say this in the notes; it is why the meta's caps decided what users got.
- **The cut script's anchors.** An edit whose new text contains its old text cannot be told applied from owed. Anchor such
  an edit across the next entry's first line, and guard that every pair is disjoint (the 2026-12-08 cut script did both).
  A cut script must also check its own OUTPUT: re-run every step on the edited text and require "nothing owed" (the
  0.11.5 trap 5).
- **Shell traps.**
  - Never pipe a mutating script through `tail`. Redirect it to a log, then read the log.
  - Under `pipefail` with `set -e`, `N=$(ls glob | wc -l)` exits silently when nothing matches. Use `find`.
- **The worktree guard.** It refuses any git command a worktree session points at juniper-ml's primary checkout or at
  another worktree (`git -C <path>`). Run git in your own worktree: `git fetch` there, then `git show origin/main:…`. It
  also refuses compound commands holding git-like substrings (`github`, `gitleaks`, `.github`); put those steps in a
  script file. `git -C` into a sibling repository's checkout (juniper-deploy, juniper-recurrence) was allowed.
- **juniper-ml has no PR-triggered lockfile regen.** `lockfile-update.yml` runs on cron and dispatch only, so the
  `release/` rule that protects the data, cascor and canopy locks does not bite here. The ruling's `release/` placement
  is still the plan.
- **Landing**: no local commit.
  - Open PRs with `util/open_signed_pr.py`, putting trailers in `--commit-body-file`.
  - Push to an open PR with `util/push_signed_commit.py --expected-head`.
  - Merge with `util/safe_merge.py`, and read its `MERGED` line.
- **Release tools** need their own directory on `sys.path`: run `propose.py` without `-I`, from a fresh worktree at exactly
  the current `main`.
- **Write refuses the primary's `tmp/`.** Draft in your worktree's `tmp/`, then copy to the durable folder with Bash.
- **Memory**: the arc's file is `project_lmu_followups_r1_r5_arc_2026-12-02.md`, updated through 2026-12-11. The cut
  traps are in `reference_release_train_ceremony_traps_2026-09-09.md`: the 2026-10-25 to 2026-11-13 sections for
  juniper-ml cuts, and the 2026-12-08 section for this arc. `MEMORY.md` is over its 20 KB target: add nothing to it
  without trimming.
- Never write under `/tmp`; never print an environ.

## Verify the starting state

Run these from your own juniper-ml worktree:

```bash
gh pr view 290 --repo pcalnon/juniper-deploy --json state,mergeCommit --jq '"\(.state) \(.mergeCommit.oid)"'   # MERGED 5a7e7a84...
gh pr view 291 --repo pcalnon/juniper-deploy --json state,mergeCommit --jq '"\(.state) \(.mergeCommit.oid)"'   # MERGED dc4b5224...
gh api "repos/pcalnon/juniper-deploy/contents/docker-compose.yml?ref=main" --jq .content | base64 -d | command grep -n -E 'juniper-(recurrence|data):0'   # 164, 523: data 0.18.0; 598: recurrence 0.9.0
curl -s https://pypi.org/pypi/juniper-ml/json | python3 -c 'import json,sys; print(json.load(sys.stdin)["info"]["version"])'   # 0.11.5 until the cut
git fetch -q origin main && git show origin/main:pyproject.toml | command grep -n -E 'juniper-recurrence(-model)?>='   # 109: model >=0.6.0,<0.7.0; 110: >=0.8.1,<0.9.0 (0.11.5's) until the cut
gh pr list --repo pcalnon/juniper-ml --search 'head:release/juniper-ml-v0.11.6' --state all --json number,state   # [] until the proposal
```
