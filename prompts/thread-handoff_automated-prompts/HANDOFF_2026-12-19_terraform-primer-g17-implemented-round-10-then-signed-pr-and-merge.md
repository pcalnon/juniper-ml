# Thread Handoff: Terraform primer gap G17 implemented; validation round 10, then the signed PR and the merge

**Date**: 2026-12-19
**Worktree**: `/home/pcalnon/Development/python/Juniper/worktrees/juniper-ml--docs--terraform-primer-g17--20261219-0808--1ef7d116` (branch `docs/terraform-primer-g17`, from `origin/main` at `1ef7d116`; nothing committed; the primer is modified, this handoff is untracked)
**Predecessor thread**: <https://ampcode.com/threads/T-01a28e51-ee8a-731b-80e2-d26a1224dfa2>
**Status**: written as insurance and not needed. The predecessor thread finished the arc itself: round 11 came back clean, and it opened and merged the signed PR from `docs/terraform-primer-g17`.

---

## Handoff goal

Finish closing gap G17 of the Terraform primer (`notes/JUNIPER_2026-12-05_JUNIPER-ECOSYSTEM_TERRAFORM-PRIMER.md`, merged in juniper-ml#3014): repeat validation rounds until one finds zero defects, then open a signed PR and merge it.

**The owner's request (2026-12-19, verbatim)**: "let's tackle the primer's documented gap. if necessary, we can write a handoff prompt, PR it, and recommence in a new session." The primer arc's standing merge approval ("Merge when validated", and "Merge approval granted for this work arc" on 2026-12-19) covers this PR once a round is clean and CI passes.

## Completed

- **Evidence home**: every run, round and source of the primer lives in the PRIMARY checkout's `tmp/terraform-primer/` (moved there from the retired `starry-churning-thimble` worktree; see its `README.txt`). The worktree's `tmp/terraform-primer` is a symlink to it. `tmp/terraform-primer/G17_WORKTREE.txt` names this worktree.
- **The code** (example tree `tmp/terraform-primer/example/juniper-fleet/.github/workflows/terraform.yml`, embedded with the harness's `embed`):
  - `workflow_dispatch` takes a `replace` input; with it, `plan-aws` and `apply-aws` run a rollout; without it, the drift jobs run as before;
  - the Plan step passes the input only as `$REPLACE` after a regex guard (`module.server["<key>"].aws_instance.this`, key `[a-z0-9-]+`);
  - a "Check the rollout replaces its server" step after the policy gate fails a plan that does not replace that address (`-replace` with an unknown address plans nothing and exits 0; verified on a real terraform 1.17.3 plan);
  - `plan-aws` concurrency group per event; plan artifact kept on every event but a pull request.
  - The Makefile, modules and policies did not change, so the definitive live run `20261205T133414Z` stands.
- **The text**: §7's job table, §9.9, §9.13, §10 G17 (now a VERIFY item: never dispatched on GitHub), Appendix A (static run `20261219T141829Z`), Appendix B (rounds 9-10 rows and a "G17 change" paragraph).
- **Validation**: round 9 (lanes B and C, fresh): B 0/2/3/1, C 0/1/3/0, all upheld and applied (`tmp/terraform-primer/validation/round9/own/{fixes-g17-text.json,fixes-r9.json,accepted-r9.txt}`). Round 10: B 0/0/1/0, C 0/0/1/2, all upheld; the shared minor tightened the rollout check to `(.change.actions | sort) == ["create", "delete"]` (static run `20261219T142323Z`, now cited in Appendix A). Round 11 was launched on `round11/primer-frozen.md` (sha256 `842d8060…`) with the same two lanes.

## Remaining

1. Read round 11's `tmp/terraform-primer/validation/round11/lane{B,C}/findings.txt` and `fixes.json`. Verify each claim; apply accepted edits with `util/ad-hoc/2026-12-05_terraform_primer_apply_fixes.py` (code edits go to the example tree first, then `embed`, then a new `static` run); fill the round-11 row and add a pending row. Repeat with a new round (brief: copy `round11/BRIEF-COMMON.txt`) until a round is clean; fill the clean round's row without a new pending row.
2. Pre-checks: markdownlint (`~/.cache/pre-commit/repo2m2h173s/node_env-default/bin/markdownlint --config .markdownlint.yaml`), `check-embed`, `python3 util/tmp_path_literal_check.py <files>`, `/opt/miniforge3/bin/pre-commit run --files <files>`, the doc-link check with the standard excludes plus `--exclude tmp`, the leak scan (copy the files into `tmp/terraform-primer/leakscan/` and run `tmp/terraform-primer/leakscan.sh` after pointing its `W=` at the primary checkout).
3. Open the PR with `python3 util/open_signed_pr.py --repo juniper-ml --branch docs/terraform-primer-g17 --add <local>:<repo path> ...` (the primer and this handoff), `--dry-run` first; body in #3014's format (Summary, Validation table, **Changed** list, Requirements "None tracked"); commit trailer `Amp-Thread-ID: <thread URL>`.
4. Merge with `python3 -u util/safe_merge.py --pr <n> --repo juniper-ml --execute`; read its `MERGED` line. Subscribe the thread to the PR's CI (the Amp GitHub App now has the permission).
5. Remove the worktree after merge (`git worktree remove`, `git branch -d docs/terraform-primer-g17`): its `tmp/terraform-primer` is only a symlink, so no evidence is lost.

## Traps

- Lanes write only `findings.txt` / `fixes.json` in their lane directory; they must not run harness `up`/`demo`/`down`/`all`, use sudo, write under `/tmp`, or open `secrets/` directories.
- The harness runs from the worktree (`util/ad-hoc/2026-12-05_run_terraform_primer_example.py`); with `--doc <primer>` it extracts, with `--source-dir tmp/terraform-primer/example/juniper-fleet` it uses the tree.
- Table rows cannot be wrapped; keep every line under 512 characters (markdownlint counts characters, awk counts bytes).
- Settled: the Makefile splices `REPLACE` into a single-quoted shell argument and a key may hold a quote; environments do not isolate self-hosted runners; "keep the plan role read-only" is rejected.

## Verification commands (starting state)

```bash
cd /home/pcalnon/Development/python/Juniper/worktrees/juniper-ml--docs--terraform-primer-g17--20261219-0808--1ef7d116
git status --short                    # M the primer, ?? this handoff
python3 util/ad-hoc/2026-12-05_run_terraform_primer_example.py --doc notes/JUNIPER_2026-12-05_JUNIPER-ECOSYSTEM_TERRAFORM-PRIMER.md --source-dir tmp/terraform-primer/example/juniper-fleet check-embed   # none
grep -n 'PENDING' notes/JUNIPER_2026-12-05_JUNIPER-ECOSYSTEM_TERRAFORM-PRIMER.md
ls tmp/terraform-primer/validation/round11/lane{B,C}/
```
