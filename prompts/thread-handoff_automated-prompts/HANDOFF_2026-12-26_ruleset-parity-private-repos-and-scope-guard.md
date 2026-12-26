# Rulesets: bring every Juniper repo to parity, put all 14 in the scope guard, settle the release-train bypass

The Overtoad has upgraded the GitHub account so that private repositories can carry rulesets. This session gives the
four private Juniper repos the standard rulesets, brings the fleet's ruleset scope guard up to all 14 Juniper repos,
and makes sure the juniper-release-train app is a bypass actor on every repo where it applies. **Merge approval** is
granted for this work's pull requests. Changing a live ruleset changes shared infrastructure: show the Overtoad each
ruleset body (a dry run) before applying it, unless the Overtoad approves the whole batch at once.

**Written**: 2026-12-26 by Amp thread `T-01a2a9f5-6358-7494-a223-f70f94a76403`
(<https://ampcode.com/threads/T-01a2a9f5-6358-7494-a223-f70f94a76403>), on yamaguchi, at the end of the
orchestrator arc (`HANDOFF_2026-12-26_orchestrator-o7-moved-to-juniper-orchestrator-o8-next.md`, in this
directory). The Overtoad ruled the same day that juniper-orchestrator **stays public**.

## The census (2026-12-26, `gh api repos/pcalnon/<repo>/rulesets`)

Every ruleset body is saved in juniper-ml's primary checkout under
`tmp/ruleset-parity-2026-12-26/<repo>-<id>.json`. Re-read them live before changing anything.

| Repo | Visibility | Rulesets | Release-train bypass (`Integration 4362741`, `pull_request`) |
| --- | --- | --- | --- |
| juniper-ml, -canopy, -cascor, -cascor-client, -cascor-worker, -data, -data-client, -recurrence | public | `<repo>-rules` + `juniper-no-direct-push` | present on all 8 |
| juniper-deploy | public | `juniper-deploy-rules` + `juniper-no-direct-push` | **absent** |
| juniper-orchestrator | public | `juniper-orchestrator-rules` (30552000) + `juniper-no-direct-push` (30552001) | **absent**; GitHub answered 422 when it was added |
| juniper-harcot | private | **none** | — |
| juniper-cambium | private | **none** | — |
| juniper-k8s | private | **none** | — |
| juniper-slacker | private | **none** | — |

The standard pair, as on juniper-ml (13805432 and 21018943), with every ruleset scoped `~DEFAULT_BRANCH` and enforcement
`active`:

- `<repo>-rules`: rules `code_quality`, `code_scanning`, `creation`, `deletion`, `non_fast_forward`, `pull_request`,
  `required_signatures`, `required_status_checks`. Bypass: `DeployKey` (always), `RepositoryRole 5` (admin, always),
  `Integration 4362741` (release train, `pull_request` mode).
- `juniper-no-direct-push`: `pull_request` only, no bypass actors.

**Do not scope any ruleset `~ALL`.** The scope guard exists because the dependabot and Copilot bypass rows were removed
on the assumption that every ruleset is `~DEFAULT_BRANCH` (`notes/JUNIPER_2026-08-22_JUNIPER-ECOSYSTEM_BYPASS-CANDIDATE-DETERMINATION.md`).

## What the work needs to settle

1. **The release-train app applies to 8 repos by design, and all 8 already have it.** Its installation token is scoped
   to "exactly the 8 publishing repos" (§7 of `notes/JUNIPER_2026-07-22_JUNIPER-ECOSYSTEM_RELEASE-TRAIN-OPERATOR-RUNBOOK.md`),
   and `ceremony.py` refuses any `--repo` outside them. juniper-deploy's missing row was recorded as a known "portability
   delta" in `notes/JUNIPER_2026-08-20_JUNIPER-ECOSYSTEM_PR-BASE-BRANCH-GUARD-AUDIT.md`. juniper-orchestrator's 422 is
   most likely the same cause: the app is not installed there. None of the six repos outside the 8 publishes to PyPI.
   **Ask the Overtoad before widening it**: adding the row to another repo first needs the app installed on that repo
   (an Overtoad action in the app's settings), and a row on a repo the train never writes to is inert. If the Overtoad
   wants parity anyway, install the app on those repos first, then add the row.
2. **Required checks must name jobs that exist**, or every pull request waits forever on a context that never reports.
   Build each repo's `required_status_checks` from the contexts its own workflows publish, as
   `util/ad-hoc/2026-12-26_orch_repo_rulesets.py` did for juniper-orchestrator (copy juniper-ml's body, replace the
   check list, drop the app row the repo cannot take, skip a ruleset whose name already exists). Seen on 2026-12-26:
   - juniper-harcot (`ci.yml`, `pr-base-branch-guard.yml`): `Pre-commit`, `Documentation Lints`,
     `Unit Tests + Coverage (Python …)`, `Contract Tests (juniper-ml runner)`, `build`, `Guard PR base branch`. It has
     **no `Quality Gate` aggregate** and no CodeQL workflow.
   - juniper-cambium (`ci.yml`, `pr-base-branch-guard.yml`): `Pre-commit`, `Unit Tests + Coverage (…)`, `Quality Gate`,
     `Guard PR base branch`. No CodeQL workflow.
   - juniper-k8s and juniper-slacker: **no `.github/workflows/` at all.** Either add CI first (and the base-branch
     guard) or give them a ruleset without `required_status_checks` and `code_scanning`, and say which in the record.
     Ask the Overtoad which.
3. **Code scanning on a private repo needs GitHub Code Security** (formerly Advanced Security). Check whether the
   upgrade includes it (`gh api repos/pcalnon/juniper-harcot --jq .security_and_analysis`, which printed nothing on
   2026-12-26, so the answer was not visible then; the repo's Settings > Code security page shows it) before adding the
   `code_scanning` rule or a CodeQL workflow. Without it the rule blocks every merge. The `code_quality` rule has the
   same question.
4. **The scope guard covers 9 of 14 repos.** `util/ruleset_scope_guard.py`'s `FLEET` lists juniper-ml, -cascor,
   -canopy, -data, -data-client, -cascor-client, -cascor-worker, -deploy and -recurrence. Add juniper-orchestrator,
   -harcot, -cambium, -k8s and -slacker. The guard is **deliberately token-free** ("all 9 repos are public"), and the
   weekly sweep in `.github/workflows/docs-full-check.yml` ("Assert no ruleset is scoped ~ALL (fleet-wide)") passes
   only `GITHUB_TOKEN`, which cannot read another repo's private rulesets: an unauthenticated or wrong-repo read of a
   private repo is 404, which the guard must report as exit 2 ("could not verify"), never as clean. So the private
   four need a token with read access to their rulesets (a fine-grained PAT or an app token stored as a secret; the
   Overtoad provisions it). Keep the public repos token-free so the per-PR check still runs without a secret. Update
   the guard's docstring, its tests (find them with `rg -l ruleset_scope_guard tests/`), the workflow comment, the
   guard's `docs/REFERENCE.md` entries and the count "9" wherever it appears. **A test pins the old list**:
   `tests/test_ruleset_scope_guard.py::test_fleet_equals_registry_publishers_plus_deploy` requires `FLEET` to equal
   the release-train registry's publishing repos (`util/release_train/registry.yaml`) plus juniper-deploy. Change its
   definition to "every Juniper repo" with an explicit list, rather than adding the five to the registry (which would
   put them on the release train).
5. **Repo settings parity** (not rulesets, but the same intent): the four private repos have
   `delete_branch_on_merge=false` and `allow_auto_merge=false`, where juniper-orchestrator has both true.
   `util/safe_merge.py` arms auto-merge, so it cannot merge there until `allow_auto_merge` is on. Ask before changing.

## Verify the starting state

```bash
for r in juniper-cambium juniper-canopy juniper-cascor juniper-cascor-client juniper-cascor-worker juniper-data \
         juniper-data-client juniper-deploy juniper-harcot juniper-k8s juniper-ml juniper-orchestrator \
         juniper-recurrence juniper-slacker; do
  printf '%s: ' $r; gh api repos/pcalnon/$r/rulesets --jq '[.[].name]|join(", ")'
done
python3 util/ruleset_scope_guard.py --fleet          # from juniper-ml; exit 0 expected, 9 repos
gh api repos/pcalnon/juniper-harcot --jq .security_and_analysis
git -C /home/pcalnon/Development/python/Juniper/juniper-ml log -1 --oneline origin/main
```

After applying: the census table above should read the standard pair on all 14 (with whatever exceptions the Overtoad
rules for items 1 to 3), `ruleset_scope_guard.py --fleet` should audit 14 repos and exit 0, and a test PR on each
private repo should be mergeable (its required checks report).

## Rules

- Temp files in the repo's `tmp/`, never `/tmp`; ad-hoc scripts in `util/ad-hoc/` (a ruleset script for the private
  repos belongs in juniper-ml's, beside `2026-12-26_orch_repo_rulesets.py`).
- Signed commits only; never `--no-gpg-sign`. Worktrees under `/home/pcalnon/Development/python/Juniper/worktrees/`
  named `<repo>--<branch>--<YYYYMMDD-HHMM>--<sha8>`. juniper-harcot and juniper-cambium push over HTTPS.
- Merge with juniper-ml's `util/safe_merge.py` (`--repo <name>` for another repo). Subscribe CI after each push and
  PR comments after each PR.
- Record the outcome in a juniper-ml note (`notes/JUNIPER_2026-12-<DD>_JUNIPER-ECOSYSTEM_RULESET-PARITY-….md`), and
  name every document by filename in summaries, with the changed files listed.
