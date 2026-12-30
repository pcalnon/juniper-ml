# Ruleset parity: land juniper-ml#3170, which conflicts with main again and waits on a secret

All 14 Juniper repos carry the standard ruleset pair, and nothing remains to change on GitHub's rulesets or repo settings. One pull request is left: juniper-ml#3170, which takes the fleet's ruleset scope guard from 9 repos to 14 and holds the record note. It is held for a secret only the Overtoad can create, and it conflicts with `main` again. This session resolves the conflict, merges once the hold is lifted, confirms the weekly sweep, and cleans up.

**Written**: 2026-12-30 by Amp thread `T-01a2b90a-532a-7257-b98b-e86df7c08d7b` (<https://ampcode.com/threads/T-01a2b90a-532a-7257-b98b-e86df7c08d7b>), on yamaguchi. Every state below was measured at about 21:05Z that day; re-measure it before acting. It replaces `HANDOFF_2026-12-26_ruleset-parity-private-repos-and-scope-guard.md` (in this directory), whose five items are all settled.

## The Overtoad's rulings

- 2026-12-27: "merge approval granted for this work arc."
- 2026-12-27: "Apply all eight, enable both settings; k8s and slacker also need CI workflows & checks". All of it is done (see "Already done").
- 2026-12-30: "Take the reformat out of #3170, keep both version rows, and hold the merge for the secret". The reformat is out. **The hold stands**: do not merge #3170 until the secret `JUNIPER_RULESET_READ_TOKEN` exists on juniper-ml, or the Overtoad says to merge without it.

## What is open

**juniper-ml#3170** (<https://github.com/pcalnon/juniper-ml/pull/3170>), branch `feature/ruleset-parity-all-14`, head `c6c71f025`, in the worktree `/home/pcalnon/Development/python/Juniper/worktrees/juniper-ml--feature--ruleset-parity-all-14--20261227-1350--6c8953ca` (clean, level with its remote).

- **It conflicts with `main`** (`mergeable=CONFLICTING`): `main` is at `a2496acfd`, 22 commits ahead, and `git merge-tree` reports conflicts in `CHANGELOG.md` and `docs/REFERENCE.md` only.
- CI was fully green on `c6c71f025`, before `main` moved. The Overtoad's review of 2026-12-29 reads "Approved", but it is a comment-type review made on `618415c1`, the reformat commit that was later taken out. The merge approval is the work-arc ruling above, not that review.
- Its diff is nine files, +458 −50: `util/ruleset_scope_guard.py`, `tests/test_ruleset_scope_guard.py`, `.github/workflows/docs-full-check.yml`, `.github/workflows/ci.yml` (comment only), `docs/REFERENCE.md`, `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md`, `CHANGELOG.md`, `util/ad-hoc/2026-12-27_private_repo_rulesets.py` (new) and `notes/JUNIPER_2026-12-27_JUNIPER-ECOSYSTEM_RULESET-PARITY-ALL-14-REPOS.md` (new, the record).

**The secret does not exist.** `gh secret list -R pcalnon/juniper-ml` shows five names and `JUNIPER_RULESET_READ_TOKEN` is not one. The Overtoad creates it: a fine-grained personal access token limited to juniper-harcot, juniper-cambium, juniper-k8s and juniper-slacker, with the repository permission "Metadata: read" and nothing else, stored as a juniper-ml Actions secret. A session cannot create it and must never ask for the token in a thread.

**Why the hold.** The weekly sweep (`.github/workflows/docs-full-check.yml`, Mondays 06:00 UTC, next on 2027-01-04) runs the guard with `--fleet`. A workflow's `GITHUB_TOKEN` cannot read another repo's private rulesets, so with the 14-repo guard on `main` and no secret, its step "Assert no ruleset is scoped ~ALL (fleet-wide)" exits 2 every week. On `main` today the guard still lists 9 repos, and that step passed on 2026-12-28 (run 52238376625).

**Why landing it matters.** The record note exists only on this branch, and four merged pull requests already point at it by filename: juniper-harcot#39, juniper-cambium#11, juniper-k8s#16 and juniper-slacker#2 (the first two in their `AGENTS.md`).

## The conflict, and how it was resolved last time

It comes back each time `main` takes the next `docs/REFERENCE.md` version number or adds a `CHANGELOG.md` entry, and five other open pull requests edit `docs/REFERENCE.md` (#3233, #3231, #3230, #3229, #2985). My suggestion, not a ruling: resolve it at the moment the merge can follow, so it is done once.

The method that produced `c6c71f025`:

1. `git merge origin/main`, then take `main`'s side of both conflicted files (`git checkout --theirs -- CHANGELOG.md docs/REFERENCE.md`).
2. Re-apply this pull request's edits to them. `git diff c6c71f025^2 c6c71f025 -- docs/REFERENCE.md CHANGELOG.md` prints exactly those edits (34 changed lines and one 13-line entry): 13 text changes about the scope guard, the version in the header **and** the footer, one version-history row, and one `CHANGELOG.md` entry under Unreleased.
3. Give the scope-guard row the next free version. `main` is at 0.6.165, and its 0.6.164 is now a Dependabot entry, so today the row becomes 0.6.166. The same number appears in the `CHANGELOG.md` entry and in the pull request body (`tmp/pr-body.md` in the worktree is the body as last written).
4. Check the result: `git diff --numstat origin/main -- docs/REFERENCE.md` reads about 19 added and 15 removed, and the pull request is nine files again.

**Do not reformat `docs/REFERENCE.md`.** A Markdown-lint pass over the whole file (commit `618415c1`, now superseded) truncated the `KILL_WORKERS` troubleshooting row and trimmed a meaningful space out of about 30 code spans; the Overtoad ruled it out of this pull request. If an editor reformats on save, discard that.

Push the merge commit from the session. A commit Copilot pushes leaves the three workflow runs at `action_required`, and the pull request then shows only five skipped Cursor checks, which is not a pass.

## Once the hold is lifted

1. Resolve the conflict as above, push, and wait for CI on the new head.
2. Optional proof before merging, untested: `gh workflow run docs-full-check.yml -R pcalnon/juniper-ml --ref feature/ruleset-parity-all-14` should run the branch's 14-repo guard with the secret.
3. Bring the record note up to date in the same push: its Status line and §7 list the secret and this merge as open.
4. Merge with `python3 util/safe_merge.py --pr 3170 --execute` from juniper-ml (without `--execute` it is a dry run).
5. Run the sweep once on `main` (`gh workflow run docs-full-check.yml -R pcalnon/juniper-ml`) and read the step "Assert no ruleset is scoped ~ALL (fleet-wide)" by itself. The job has 14 steps, and its runs of 2026-12-07, 2026-12-14 and 2026-12-21 all failed at another step, "Lint ci-tools pins across consumer repos". A guard step that was skipped because an earlier step failed is not a pass.
6. Remove the worktree and the local branch, then `git worktree prune`. The worktree's `tmp/` holds only `pr-body.md` and scratch comparisons under `refcmp/`. Keep `tmp/ruleset-parity-2026-12-26/` and `tmp/ruleset-parity-2026-12-27/` in juniper-ml's primary checkout: the record note's §2 cites them.

If the Overtoad says to merge without the secret, do steps 1, 3 and 4 and tell him the sweep will exit 2 from 2027-01-04 until the secret exists.

## Already done (do not redo)

- **Rulesets**: 28 on 14 repos, all `active` and scoped `~DEFAULT_BRANCH`. `GH_TOKEN=$(gh auth token) python3 util/ruleset_scope_guard.py --fleet` from the worktree audits 14 repos and exits 0.
- **The four private repos** each have `<repo>-rules` and `juniper-no-direct-push`, `allow_auto_merge` and `delete_branch_on_merge` on, a green `main`, and no open pull request. Required checks: juniper-harcot 9, juniper-cambium 9, juniper-k8s 4, juniper-slacker 5. They have no `code_scanning` or `code_quality` rule, because code scanning is not enabled on them (the account is a user account).
- **CI for juniper-k8s and juniper-slacker**: juniper-k8s#16 and juniper-slacker#2, merged. Three juniper-k8s `.bash` files are runbook prose that does not parse; `util/check_shell_syntax.bash` there names and skips them. They were left unchanged on purpose.
- **The release-train bypass** stays on the 8 publishing repos. No ruling was asked for on widening it.
- The record note's §9 says how to change a private repo's required checks with `util/ad-hoc/2026-12-27_private_repo_rulesets.py`.

## Things that cost time

- `gh pr edit 3170 --body-file …` fails with a Projects-classic GraphQL error. `gh api -X PATCH repos/pcalnon/juniper-ml/pulls/3170 -F body=@tmp/pr-body.md` works.
- `util/safe_merge.py` refuses a repo whose ruleset has no `required_status_checks` rule.
- `tests/test_ruleset_scope_guard.py::test_fleet_equals_registry_publishers_plus_deploy` was changed in place, under its name. Keep it so, and do not add the five repos off the release train to `util/release_train/registry.yaml`.
- Thread `T-01a2b90a-532a-7257-b98b-e86df7c08d7b` still holds a comment subscription on #3170 (`127b2c3c-d69d-43a6-b1a2-a0c75af3d912`) and will also receive its events. Subscribe this thread after its own push.
- Noticed, not changed: juniper-ml's `AGENTS.md` hazard on unsigned commits says the repos carry `required_signatures` "(all 9 as of 2026-08-12)". All 14 do since 2026-12-27. Ask before editing it; the file is under the memory budget gate.

## Verify the starting state

```bash
cd /home/pcalnon/Development/python/Juniper/worktrees/juniper-ml--feature--ruleset-parity-all-14--20261227-1350--6c8953ca
git status --short && git fetch origin && git log -1 --format='%h %G? %s'          # clean; c6c71f025, G
git rev-list --count HEAD..origin/main                                             # 22 on 2026-12-30
gh pr view 3170 -R pcalnon/juniper-ml --json state,mergeable,mergeStateStatus,headRefOid
gh secret list -R pcalnon/juniper-ml                                               # is JUNIPER_RULESET_READ_TOKEN there?
GH_TOKEN=$(gh auth token) python3 util/ruleset_scope_guard.py --fleet | tail -3    # 14 repos, 28 rulesets, exit 0
python3 -m unittest tests/test_ruleset_scope_guard.py                              # 20 tests
git diff --stat c6c71f025^2 c6c71f025                                              # the nine files, +458 -50
```

This file is untracked in juniper-ml's primary checkout. Start by reporting what the verification shows and whether the secret exists; if it does not, ask the Overtoad whether to wait or to merge without it.
