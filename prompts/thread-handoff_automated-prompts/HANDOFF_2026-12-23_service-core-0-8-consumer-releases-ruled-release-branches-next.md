# Service-core 0.8 consumer releases: the Overtoad ruled the versions and the route; the release branches are next

juniper-cascor 0.15.0 requires `juniper-service-core>=0.8.0,<0.9.0`, and every published juniper-canopy, juniper-data
(`[api]`) and juniper-recurrence caps it `<0.8.0`. So a fresh `juniper-ml[servers]` or `[all]` (0.11.7) silently resolves
cascor 0.14.0. This arc releases the three consumers with the cap widened to `<0.9.0`, then juniper-ml 0.12.0 floored on
them, then pins the new images in juniper-deploy. **Nothing is changed or released yet.** The Overtoad ruled the plan on
2026-12-23 (below).

**Written**: 2026-12-23 (local) by Amp thread `T-01a2a2cb-909c-73de-9655-2f36747751e1`
(<https://ampcode.com/threads/T-01a2a2cb-909c-73de-9655-2f36747751e1>). It grew out of
`HANDOFF_2026-12-23_lmu-followups-closeout-recurrence-smokes-passed-arc-complete.md` (that arc is complete). Every
`HANDOFF_*` file named here is in `prompts/thread-handoff_automated-prompts/`.

**Authorization (the Overtoad, 2026-12-23)**: merge approval for this work arc, which covers merging the release-proposal
PRs (Gate 1) and cutting the GitHub Releases. **Gate 2 stays with the Overtoad**: never approve a `pypi` environment.

## Issues

| Issue | Asks for | Needed by |
|---|---|---|
| [juniper-canopy#875](https://github.com/pcalnon/juniper-canopy/issues/875) | canopy with `juniper-service-core>=0.7.2,<0.9.0` | `[servers]`, `[all]` |
| [juniper-data#577](https://github.com/pcalnon/juniper-data/issues/577) | data's `[api]` with the same range | `[servers]`, `[all]` |
| [juniper-recurrence#279](https://github.com/pcalnon/juniper-recurrence/issues/279) | recurrence with the same range | `[all]` |

Measured 2026-12-23 with `pip install --dry-run` (Python 3.12, 3.14): `juniper-canopy==0.10.0 juniper-cascor==0.15.0`,
`juniper-cascor[api,juniper-data]==0.15.0 juniper-data[api]>=0.17.1` and `juniper-cascor==0.15.0
juniper-recurrence>=0.9.0,<0.10.0` each fail with `ResolutionImpossible`; `juniper-cascor[api]` alone resolves 0.15.0 with
service-core 0.8.0.

## The Overtoad's rulings (2026-12-23: "Approve all four as recommended")

1. **Versions**: juniper-canopy **0.11.0** (the release train proposes a minor: `main` has unreleased changes since
   0.10.0), juniper-data **0.18.1** and juniper-recurrence **0.9.2** (patches; the train calls both up to date, so the cap
   is their only change, plus data's pending `[Unreleased]` Fixed entry, below), juniper-ml **0.12.0** (the train proposes
   a minor; 0.11.7's `[tools]` caps service-core `<0.8.0`, `main`'s `<0.9.0`).
2. **Route**: the cap change rides each repo's `release/*` branch, and **no lock is regenerated**, so the images keep
   service-core 0.7.2. In canopy and data a `pyproject.toml` change on any branch but `release/**` fires
   `lockfile-update.yml`'s full `--upgrade` regeneration; canopy 0.10.0 moved its floors the same way (`57d90dec`, #818).
   The train opens proposals only for `UNRELEASED_CHANGES` packages, so data's and recurrence's `release/*` branches are
   built by hand with the co-changes the train would make.
3. **juniper-ml 0.12.0's floors**: `[servers]` floors `juniper-canopy[juniper-cascor,juniper-data]>=0.11.0` and
   `juniper-data[api]>=0.18.1`; `[recurrence]` floors `juniper-recurrence>=0.9.2,<0.10.0`. So `pip install -U` moves an
   existing environment.
4. **Gate 2** is the Overtoad's for every publish run.

## Remaining work, in order

1. **Verify each consumer against service-core 0.8.0 before its release.** CI runs the lock (0.7.2), so it proves
   nothing about 0.8.0. Install the package with `juniper-service-core==0.8.0` into a scratch venv under the repo's `tmp/`
   and run its suite. Recurrence is the one with exposure: it uses `create_app`, which in 0.8.0 passes `telemetry=` with
   every FastAPI telemetry switch off (see `notes/releases/RELEASE_NOTES_juniper-service-core_v0.8.0.md`). Canopy and
   data import only the auth-posture and dependency-floor helpers.
2. **The three consumer proposals, in parallel.** Each is a version bump + CHANGELOG move + the cap widened to
   `>=0.7.2,<0.9.0` with a dated comment + `Closes` the repo's issue above.
   - **canopy 0.11.0**: `gh workflow run release-train.yml -R pcalnon/juniper-ml -f mode=propose -f packages=juniper-canopy`,
     then add the second commit as #818 did: the cap, the CHANGELOG line, and the **three fallback version literals**
     (`src/__init__.py`, `juniper_canopy/__init__.py`, `src/canopy_constants.py`'s `resolve_app_version`; propose.py bumps
     none, and `test_d8_d11_phase4_truth_up.py` pins each). Model: `util/ad-hoc/2026-11-14_cascor_canopy_release_cochanges.py`.
     The CHANGELOG has an old `## [0.10.0] - 2025-12-06` heading; check no old `[0.11.0]` collides.
   - **data 0.18.1**: hand-built `release/juniper-data-v0.18.1` branch, as `5d84220` (#565): `pyproject.toml` version and
     cap, `juniper_data/__init__.py`'s fallback `__version__`, `AGENTS.md` Version and Last Updated, CHANGELOG
     `[Unreleased]` -> `[0.18.1]`. The release-train report (run 51338853342) flags
     `UP_TO_DATE but CHANGELOG [Unreleased] lists ['fixed']`: read what is unreleased and ship it in 0.18.1.
   - **recurrence 0.9.2**: hand-built `release/*` branch, as `bb6116e` (#268): `juniper-recurrence/pyproject.toml` cap,
     `juniper_recurrence/_version.py`, `juniper-recurrence/CHANGELOG.md`, and the carriers that state the floor or version
     (`juniper-recurrence/README.md`, `AGENTS.md`, `conf/conda_environment.yaml`). Model:
     `util/ad-hoc/2026-12-08_juniper_recurrence_0_9_0_cut_cochanges.py`. Only the app moves; model and client stay.
   - Read the runbook first: `notes/JUNIPER_2026-07-22_JUNIPER-ECOSYSTEM_RELEASE-TRAIN-OPERATOR-RUNBOOK.md` §3.2 (Gate 1
     review items) and §3.3 (ceremony). Co-change scripts go under juniper-ml `util/ad-hoc/`.
3. **Merge each proposal, then cut its Release** with
   `gh workflow run release-train.yml -R pcalnon/juniper-ml -f mode=ceremony -f packages=<pypi_name>` (archive PR in
   juniper-ml + Release + publish monitor to `PENDING_PYPI_APPROVAL`). **Stop there and tell the Overtoad Gate 2 is
   waiting.** Confirm each on PyPI afterwards.
4. **juniper-ml 0.12.0**, once all three are on PyPI: the floors of ruling 3 (and the extras table in `AGENTS.md`), then
   propose + ceremony. Before cutting, `pip install --dry-run "juniper-ml[servers]"` and `"[all]"` from the checkout must
   resolve cascor 0.15.0 with service-core 0.8.0.
5. **juniper-deploy**: pin the canopy 0.11.0, data 0.18.1 and recurrence 0.9.2 images (precedent juniper-deploy#299), and
   run `scripts/test_recurrence_snapshots.sh` and `scripts/test_canopy_recurrence_smoke.sh --published` from a **fetched**
   `origin/main` (the last arc ran from a stale checkout once).
6. Write each release up in the parent `Juniper/AGENTS.md` (unversioned) Data Contract list, and update the cascor 0.15.0
   bullet's "No published juniper-ml extra reaches it" once 0.12.0 ships.

## Changed

- juniper-ml (this handoff's PR): this file, and row 27 (new) of
  `prompts/latest-handoff-prompts/handoff_2026-12-12_latest-handoff-prompts-list-1.md`.
- GitHub: juniper-data#577 and juniper-recurrence#279 opened; a cross-link comment on juniper-canopy#875.
- No code, pin or release changed.

## Verify the state

```bash
for i in "juniper-canopy 875" "juniper-data 577" "juniper-recurrence 279"; do set -- $i; gh issue view $2 -R pcalnon/$1 --json number,state --jq '"\(.number) \(.state)"'; done   # all OPEN
gh api repos/pcalnon/juniper-canopy/contents/pyproject.toml --jq .content | base64 -d | grep -n 'juniper-service-core'                       # >=0.7.2,<0.8.0
gh api repos/pcalnon/juniper-data/contents/pyproject.toml --jq .content | base64 -d | grep -n '"juniper-service-core'                        # >=0.7.2,<0.8.0
gh api repos/pcalnon/juniper-recurrence/contents/juniper-recurrence/pyproject.toml --jq .content | base64 -d | grep -n '"juniper-service-core'  # >=0.7.2,<0.8.0
python3 -I util/ad-hoc/2026-11-07_parent_agents_released_paragraph_reprobe.py   # canopy 0.10.0, data 0.18.0, recurrence 0.9.1, ml 0.11.7, cascor 0.15.0
gh pr list -R pcalnon/juniper-canopy --search 'release in:title' --state open   # none yet
```

Git state at writing: juniper-ml `main` clean at `50d95305` apart from untracked `tmp/`; no worktree left for this arc
besides the one this handoff's PR uses.
