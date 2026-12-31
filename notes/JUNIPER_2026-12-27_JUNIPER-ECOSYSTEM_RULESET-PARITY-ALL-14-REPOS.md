# Ruleset parity: all 14 Juniper repos carry the standard pair

- **Project**: Juniper ecosystem (the note lives in juniper-ml)
- **Author**: Paul Calnon (authored via Amp)
- **Date**: 2026-12-27
- **Version**: 0.1.1
- **Status**: Done. The two items §7 held open were settled on 2026-12-31.
- **Work order**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-26_ruleset-parity-private-repos-and-scope-guard.md` (below: HANDOFF).
- **Related**: [`JUNIPER_2026-08-22_JUNIPER-ECOSYSTEM_BYPASS-CANDIDATE-DETERMINATION.md`](JUNIPER_2026-08-22_JUNIPER-ECOSYSTEM_BYPASS-CANDIDATE-DETERMINATION.md) (why no ruleset may be scoped `~ALL`), [`JUNIPER_2026-07-22_JUNIPER-ECOSYSTEM_RELEASE-TRAIN-OPERATOR-RUNBOOK.md`](JUNIPER_2026-07-22_JUNIPER-ECOSYSTEM_RELEASE-TRAIN-OPERATOR-RUNBOOK.md) (the release-train app's 8 repos).

On 2026-12-27 the four private Juniper repos (juniper-harcot, juniper-cambium, juniper-k8s, juniper-slacker) got the standard ruleset pair, so all 14 Juniper repos now carry it: 28 rulesets, every one `active` and scoped `~DEFAULT_BRANCH`. The Overtoad's GitHub plan had refused rulesets on a private repository until its upgrade in late December.

The same day `util/ruleset_scope_guard.py` went from 9 repos to all 14, juniper-k8s and juniper-slacker got their first CI workflows, and each private repo merged a pull request under its new rules. The scope guard's change, juniper-ml#3170, waited for a secret only the Overtoad could create; he created it on 2026-12-31 (§7).

---

## 1. The Overtoad's rulings (2026-12-27)

| Question (HANDOFF item) | Ruling |
|---|---|
| Apply the eight ruleset bodies the dry run printed? | Yes, as one batch. |
| juniper-k8s and juniper-slacker have no workflows: rulesets without required checks, or CI first? | Both: apply the rulesets, and give the two repos CI workflows and required checks. |
| Turn on `allow_auto_merge` and `delete_branch_on_merge` on the four private repos? | Yes. |

No ruling was asked for or made on widening the release-train bypass (§5).

## 2. The census after the work

Measured live on 2026-12-27; the bodies are saved under `tmp/ruleset-parity-2026-12-27/` in juniper-ml's primary checkout (`<repo>-<id>.json`, and `census-after.tsv`). Each repo's second ruleset is `juniper-no-direct-push` (`pull_request` only, no bypass actors).

| Repo | Visibility | `<repo>-rules` (id) | `juniper-no-direct-push` (id) | Required checks | Code scanning rules | Release-train bypass |
|---|---|---|---|---|---|---|
| juniper-ml | public | `juniper-ml-rules` (13805432) | 21018943 | 17 | yes | yes |
| juniper-canopy | public | `juniper-canopy-rules` (14249530) | 21019065 | 21 | yes | yes |
| juniper-cascor | public | `juniper-cascor-rules` (15081045) | 21019063 | 25 | yes | yes |
| juniper-cascor-client | public | `juniper-cascor-client-rules` (13490605) | 21019069 | 20 | yes | yes |
| juniper-cascor-worker | public | `juniper-cascor-worker-rules` (14250447) | 21019070 | 22 | yes | yes |
| juniper-data | public | `juniper-data-rules` (14748749) | 21019066 | 22 | yes | yes |
| juniper-data-client | public | `data-client-rules` (13316681) | 21019067 | 20 | yes | yes |
| juniper-recurrence | public | `juniper-recurrent-rules` (20634527) | 21019073 | 11 | yes | yes |
| juniper-deploy | public | `juniper-deploy-rules` (14715370) | 21019071 | 16 | yes | no |
| juniper-orchestrator | public | `juniper-orchestrator-rules` (30552000) | 30552001 | 7 | yes | no |
| juniper-harcot | private | `juniper-harcot-rules` (30654690) | 30654692 | 9 | no | no |
| juniper-cambium | private | `juniper-cambium-rules` (30654697) | 30654698 | 9 | no | no |
| juniper-k8s | private | `juniper-k8s-rules` (30654701) | 30654703 | 4 | no | no |
| juniper-slacker | private | `juniper-slacker-rules` (30654704) | 30654705 | 5 | no | no |

Every `<repo>-rules` has `creation`, `deletion`, `non_fast_forward`, `pull_request`, `required_signatures` and `required_status_checks`, and the bypass actors `DeployKey` and `RepositoryRole 5` (admin), both `always`. "Code scanning rules" means `code_scanning` and `code_quality`. "Release-train bypass" means `Integration 4362741` in `pull_request` mode.

## 3. What the private repos' rulesets require

`util/ad-hoc/2026-12-27_private_repo_rulesets.py` built each body from juniper-ml's live rulesets, and printed it before sending it. It differs from `juniper-ml-rules` in three ways.

**Required checks are the contexts each repo's own workflows publish.** Before sending anything the script checked each one against the check runs of the repo's recent pull requests.

| Repo | Required checks |
|---|---|
| juniper-harcot | `Quality Gate`, `Pre-commit`, `Documentation Lints`, `Unit Tests + Coverage (Python 3.12)`, `(Python 3.13)`, `(Python 3.14)`, `Contract Tests (juniper-ml runner)`, `Build Package`, `Guard PR base branch` |
| juniper-cambium | `Quality Gate`, `Pre-commit`, `Unit Tests + Coverage (model, Python 3.12)`, `(model, Python 3.13)`, `(model, Python 3.14)`, `(bench, Python 3.12)`, `(bench, Python 3.13)`, `(bench, Python 3.14)`, `Guard PR base branch` |
| juniper-k8s | `Quality Gate`, `Shell Scripts`, `Inventory and Python`, `Guard PR base branch` |
| juniper-slacker | `Quality Gate`, `Tests (Python 3.12)`, `Tests (Python 3.13)`, `Tests (Python 3.14)`, `Guard PR base branch` |

juniper-harcot's informational Python 3.15 leg is not required. HANDOFF said juniper-harcot had no `Quality Gate` and named its build job `build`; by 2026-12-27 it had the gate, and the job's context is `Build Package`.

**No `code_scanning` or `code_quality` rule.** Code scanning is not enabled on the four repos: `GET /repos/pcalnon/<repo>/code-scanning/alerts` answers 403 "Code scanning is not enabled for this repository". `pcalnon` is a user account, and the plan upgrade brought rulesets on private repositories, not GitHub Code Security. Either rule would wait on a result no tool uploads, and block every merge. When one of these repos goes public it takes both rules, with a CodeQL workflow.

**No release-train bypass row** (§5).

## 4. CI for juniper-k8s and juniper-slacker

Neither repo had a `.github/workflows/` directory. Each got `ci.yml` and the fleet's portable `pr-base-branch-guard.yml`, byte-identical to juniper-ml's.

- **juniper-k8s#16** (merged, `5c7b752f`). `Shell Scripts` runs the new `util/check_shell_syntax.bash`: `bash -n` and shellcheck at severity error on every tracked script. `Inventory and Python` loads every tracked YAML file and compiles every tracked Python file. `Quality Gate` aggregates.
  - Three `.bash` files are runbook prose, not scripts, and do not parse: `util/cluster_scripts/k8-01_cluster-infra_install.bash`, `util/control_scripts/cp-04_k8s_cilium_install.bash` and `util/control_scripts/cp-05_node-join_init.bash`. They were left unchanged. The check names them in `RUNBOOK_DRAFTS` and skips them, and fails if one starts to parse or leaves the tree while still listed.
- **juniper-slacker#2** (merged, `840f2a9a`). `Tests (Python 3.12 / 3.13 / 3.14)` installs `requirements.txt`, compiles every tracked Python file and runs `tests/`. `Quality Gate` aggregates.

The order mattered. The two rulesets were first applied without `required_status_checks`, because a context nothing reports blocks every merge. `util/safe_merge.py` then refused both pull requests ("no required_status_checks rule"), so the required checks were added once each pull request's first run had published them, and the tool merged both under the rule they introduced.

## 5. The release-train bypass stays at 8 repos

The juniper-release-train app (`Integration 4362741`) is a bypass actor on the 8 publishing repos, which is every repo its installation covers (§7 of `JUNIPER_2026-07-22_JUNIPER-ECOSYSTEM_RELEASE-TRAIN-OPERATOR-RUNBOOK.md`). The other six (juniper-deploy, juniper-orchestrator and the four private repos) publish nothing to PyPI, and GitHub refuses the row for an app not installed on the repository (422). Nothing was changed. Widening it would need the app installed on those repos first, and the row would be inert there.

## 6. The scope guard covers all 14

`util/ruleset_scope_guard.py`'s `FLEET` gained juniper-orchestrator and the four private repos (juniper-ml#3170).

- A private repo answers 404 to a caller that cannot read it, and a workflow's `GITHUB_TOKEN` reaches its own repo only. The guard reads the four with `JUNIPER_RULESET_READ_TOKEN`, or with `GITHUB_TOKEN` / `GH_TOKEN` when that is unset, and sends that token to them alone. An unreadable private repo is exit 2, never clean.
- A repo with no rulesets now fails a `--fleet` run on its own. Before, the empty-list check looked at the whole run, so one bare repo passed behind the others' rulesets.
- `tests/test_ruleset_scope_guard.py::test_fleet_equals_registry_publishers_plus_deploy` was changed in place, under its name: `FLEET` equals the release-train registry's publishers, juniper-deploy, and the five repos off the train, which the test lists. They were not added to `util/release_train/registry.yaml`, which would have put them on the release train.

Measured on 2026-12-27 with `GH_TOKEN=$(gh auth token) python3 util/ruleset_scope_guard.py --fleet`: 14 repos, 28 rulesets, none scoped `~ALL`, exit 0.

## 7. The read-token secret, settled on 2026-12-31

1. **The `JUNIPER_RULESET_READ_TOKEN` secret exists on juniper-ml.** The Overtoad created it on 2026-12-31 at 11:19Z. Its specification: a fine-grained personal access token limited to the four private repos, with the repository permission "Metadata: read" and nothing else. GitHub's permission table lists `GET /repos/{owner}/{repo}/rulesets` and `GET /repos/{owner}/{repo}/rulesets/{ruleset_id}` under it.
2. **juniper-ml#3170 was held until the secret existed**, and carries this note. The weekly sweep in `.github/workflows/docs-full-check.yml` runs on Mondays at 06:00 UTC, and with the guard at 14 repos it exits 2 while the four private repos are unreadable.

The proof is run 52957091802, that workflow dispatched on the pull request's branch before the merge. Its step "Assert no ruleset is scoped ~ALL (fleet-wide)" audited 14 repos and 28 rulesets with no probe failure, and the whole job passed.

When a token expires, the sweep exits 2 and names the variable; the public repos are unaffected, because the token is never sent to them.

## 8. Settings changed, and proof that each repo merges

`allow_auto_merge` and `delete_branch_on_merge` went from `false` to `true` on the four private repos, matching the ten public ones. `util/safe_merge.py` arms auto-merge, so it could not merge there before.

Each private repo then merged a pull request through `util/safe_merge.py` with every required context green:

| Pull request | What it changed | Merged at |
|---|---|---|
| juniper-k8s#16 | CI and the base-branch guard (§4) | `5c7b752f` |
| juniper-slacker#2 | CI and the base-branch guard (§4) | `840f2a9a` |
| juniper-harcot#39 | `AGENTS.md` and a comment in `.github/workflows/ci.yml` said no ruleset governs the repo; both now describe the two rulesets | `e86bfc8a` |
| juniper-cambium#11 | `AGENTS.md` said no ruleset can exist while the repo is private; it now describes the two rulesets | `01a8c8e5` |

## 9. To change a private repo's required checks

A renamed job, or a changed Python matrix, without a matching ruleset change leaves every pull request waiting on a context that never reports. Change `CHECKS` in `util/ad-hoc/2026-12-27_private_repo_rulesets.py`, run it without `--apply` to read the body, then with `--apply`. It replaces only a ruleset whose live body differs from the one it builds, and refuses a context that GitHub Actions published on none of the repo's three most recently updated pull requests. So the workflow change goes up as a pull request first, and the ruleset follows once that pull request's run has published the new context.
