# Handoff: one-artifact sweep. Plan v1.15.20 records the first Release through a swept publisher and the Overtoad's five rulings of 2026-11-30 (juniper-ml#2731); fix pass 13 is next

**Written**: 2026-11-30 (`date -u`) by session `30dd287a`, worktree
`ME=/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/quiet-inventing-penguin`.
It lands with juniper-ml#2731 and supersedes the handoff of ml#2700
(`prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_one-artifact-sweep-fix-pass-12-codeql-alerts-fixed-overtoad-items-next.md`),
whose remaining work it re-read item by item against its sources. **Merge approval is per-session: ask the Overtoad
again.**

## Done (the record is the plan, `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md` v1.15.20; read it, not this list)

- **The predecessor's verification, re-run on `main` (`98d41b97`)**: ml#2700 MERGED (`d8224b66`, 2026-11-29 11:12:45Z);
  CodeQL alerts 1145 and 1144 `fixed` (11:19:28Z); `main`'s analysis of `d8224b66` reads 326 results, its parent's 328;
  the equivalence proof `RESULT: PASS` (13 of 13); the review archive's check 70 PASS; the done-check `18 of 18 pass`.
  Its n6 (the auto-memory line) was already done, at 11:13Z.
  - One check no longer holds as written: v1.15.19's writer's `--check` exits 1, because juniper-ml#2703's spelling
    sweep respelled one word of its section 5 note three times (a word diff finds nothing else). On v1.15.20 it also
    refuses three anchors this revision supersedes. Run v1.15.20's writer instead.
- **Gap 16 is done.** juniper-ci-tools-v0.10.0 (Release 2026-11-29 01:55:33Z, cut by the run_tests lane) is the first
  Release through a swept publisher. `util/ad-hoc/2026-11-29_swept_release_sha256_check.py` (new) reads
  `RESULT: PASS` (its round-1 version's run `20261130T003852Z`; as landed, review round 3's run `20261130T014042Z`):
  - the tag's commit `7e485e9a` contains juniper-ml#2673's merge `e2e463ea`, which changed `publish-ci-tools.yml`, and
    the file is the same blob at the tag;
  - every job and every checking step of run 46213391196 succeeded, the install job in a Release for the first time;
  - SHA256SUMS, the artifact, TestPyPI and PyPI hold the same two files (wheel `4608a2e5…`, sdist `6f6a193a…`);
  - its negative control, observability-v0.4.3's run (made before that publisher's port), fails on four counts.
  - The republish job has never run: it runs only on a dispatch, and every publisher run since 2026-11-24 is a release run.
- **Evidence for two of the Overtoad's items**: 0.10.0's PyPI files carry provenance `environment: pypi`; both upload
  jobs of 0.10.0 and of 0.4.3 pulled the publish action's image `ghcr.io/pypa/gh-action-pypi-publish:7245906f…` at
  `sha256:411241df…`, which GHCR still served at 00:39:40Z on 2026-11-30.
- **The stale passages are marked** from `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`
  (ml#2695, ml#2705): 0.4.3 on PyPI since 2026-11-27; R-OBS-SC-3 at 0.4.5 and 0.4.4 a profiling patch; R21's second
  pass and R22 done; R15's floor PRs merged; no cascor release or image from cascor's `main` before cascor's port.
- **The Overtoad's rulings of 2026-11-30** (four in one AskUserQuestion, asked 2026-11-29 23:46:54Z, answered 2026-11-30
  00:33:05Z, this session's transcript, first timestamped entries):
  - M11-C: **"Pin in fix pass 13 (Recommended)"**: fix pass 13 also pins each publisher's pre-build `run:` scripts
    beside the install pins, with one pin round over all 18 publishers, then the reviewed checker pass.
  - M11-E: **"Record digest, accept tag (Recommended)"**: the plan records `sha256:411241df…` and accepts that the
    runner pulls by tag; no template change.
    - The question said no record of the template's review held a digest. Review round 1 found that the canopy port
      review's saved log of 0.4.3's TestPyPI job holds that same digest. The plan records the correction; it changes no
      part of the ruling.
  - Housekeeping (multi-select): **"R41: the sweep's 3 worktrees"**, **"R16: the 3 older worktrees"** and **"R17:
    the guard's scratch dir"**.
  - Merge: **"Yes, merge when green (Recommended)"**, for this session's PR, to a question with two conditions: its
    required checks pass on the current head, and its independent review leaves no BLOCKER or MAJOR open
    (`util/safe_merge.py`).
  - A fifth, after the dry run showed five worktrees dirty (asked 01:29:05Z, answered 09:41:46Z): **"Yes, via
    --force-archived (Recommended)"**: the five go with `git worktree remove --force` through the archive's
    `remove_worktrees.bash` (version 2), which forces a removal only once `verify_archived.py` passes. Not chosen: "Only
    the clean one now" and "Keep all six for now".
- **The archive** (`juniper-ml/tmp/worktree-archive-2026-11-30/`): the `tmp/` of the six worktrees and
  `juniper-ml/tmp/retry-after-guard-ssq1mano/` were moved there on 2026-11-30 (renames 00:37:52Z to 00:46:38Z), all
  seven PROVED (its `SOURCES.tsv`): 1,015,394 files (each in `MANIFEST.sha256`), 13,858 links, 32 special files, about
  20.6 GB. Its `README.md` flags R16's possibly substituted contents and names the canopy log that holds the M11-E digest.
  - The Overtoad's dry run then showed five of the six worktrees dirty outside `tmp/`. Every such file is now archived too
    (`<name>/uncommitted/`, with `uncommitted.tsv`), and classified against git: ethereal's 39 and 8 of moonlit's 9 are on
    `main`, now or in its history; the ninth is juniper-ml's port writer before its landing's CodeQL `_` renames; the
    three R16 trees' 2,547 to 2,663 entries each are the 2026-11-20..22 rename's substitution of versions git holds. No
    uncommitted work was found.
- **Reviews** (`reports/2026-11-29_plan-v1-15-20-review/`): round 1, 1 BLOCKER, 1 MAJOR, 8 MINOR and 7 NIT, applied
  (R1-16's error handling completed in round 2); round 2, 0 BLOCKER, 3 MAJOR, 4 MINOR and 5 NIT, applied (the check's
  three publishers with other step or job names, the merge ruling's condition), R2-02 by new work in place of its fixes:
  the archive of the uncommitted files and the script's version 2. Round 3 (narrow) closed each of round 2's MAJORs and found 0 BLOCKER, 1 MAJOR, 7 MINOR and 3 NIT in the new work, all applied; its MAJOR, R3-01 (`verify_archived.py` hashed no live file, so a re-edited dirty file would pass), is fixed, and the round's own harness, re-run, now refuses that case.

## Remaining work

1. **With the Overtoad** (ask; do not act):
   - **the six worktree removals** (R41 and R16, ruled 2026-11-30; their `tmp/` is archived): the Overtoad's to run,
     since a worktree-isolated session's guard refuses git on another worktree. First the dry run, which prints for each
     worktree the count and first ten of its dirty entries, any ignored entries outside caches and the verifier's
     verdict: `! bash /home/pcalnon/Development/python/Juniper/juniper-ml/tmp/worktree-archive-2026-11-30/remove_worktrees.bash --force-archived`;
     then the same with `--execute --force-archived`. Version 2 of the script removes `purring-hugging-hippo` plainly
     and each of the five dirty ones with `--force` only after `verify_archived.py` proves its dirty set, and each dirty
     file's content, unchanged since the archive and every archived copy intact (the plan's §6; the content check is
     review round 3's). **Ruled 2026-11-30 09:41:46Z: "Yes, via --force-archived (Recommended)"** (the Done list above). Whether the Overtoad has run it: `git worktree list | grep -c -E 'ethereal-munching-peacock|moonlit-percolating-sun|purring-hugging-hippo|giggly-foraging-sunbeam|sparkling-percolating-meadow|agent-a54a0a279acc3a863'` prints 0 once all six are gone.
   - R18: the retention of `juniper-ml/tmp/worktree-archive-2026-11-23/`, and of the 2026-11-26 and 2026-11-30 archives
     (each kept under the 2026-10-26 retention rule until ruled);
   - the trusted-publisher check, which needs the Overtoad's PyPI login (v1.15.17's; the plan's §6, mid-wave sitting).
2. **Unowned session work** (no session holds any of it):
   - **Fix pass 13**: SWEEP item 28 (no publish job ties the version in SHA256SUMS to the release tag; juniper-ml's
     `Assert release tag matches built version` step is the model) and item 29 (the republish job's gate runs after the
     `pypi` approval; a check job before the gate would close it), each through juniper-cascor's template and then every
     port, together with M11-C's pre-build pins (one pin round over all 18 publishers), then a reviewed checker pass
     that also takes fix pass 12's n1 (`reports/2026-11-29_fix-pass-12-review/`), under the FINAL note and the stopping
     rule of `reports/2026-11-23_one-artifact-template-sweep-reviews/dispositions.md`. The plan's §5, the note on the
     template sweep, "What remains", is the authority.
   - The residuals' wording (the `find_spec` comments' "installs and imports", the banners' "runs the package"): a pin
     round over all ports together.
   - Each later Release through a swept publisher: run the check on it. The next is likely juniper-observability 0.4.4
     (the R-OBS-SC-2 lane's profiling patch), through juniper-ml's `publish-observability.yml` (port merge `e2e463ea`).
3. **This session's worktree** (`quiet-inventing-penguin`): archive its `tmp/` (listed in the plan's "Changed by this
   plan") before it is removed.

## Traps (new this session)

- **A worktree-isolated session cannot run git on another worktree.** Its guard refuses `git -C <other worktree>`
  (even `status`), compound command lines and heredocs. Cross-worktree git goes to the Overtoad as a `!` command or to a
  session started in the primary checkout; plain file moves (Bash) are allowed.
- **`xargs command grep` runs nothing**: `command` is a shell builtin, so xargs cannot exec it, and with `2>/dev/null`
  the failure reads as "no match". Use `xargs grep` (GNU grep; the `grep` alias is ugrep) and positive-control any
  search that finds nothing.
- **The install step's name differs by port**, three ways on `main` (2026-11-30): "Verify TestPyPI install" (cascor's
  `publish.yml`, canopy, data, data-client, cascor-client, cascor-worker and juniper-ml's `publish.yml`), "Verify install
  from TestPyPI" (cascor's protocol, recurrence's three and juniper-ml's other sub-packages but model-core) and "Verify
  install from TestPyPI (no-deps, version-only import)" (cascor's model and juniper-ml's model-core). And juniper-data's
  run lists `Notify consumer repos / ...` jobs, the one extra job the port checker allows. Judge all of them, or the
  check fails a good Release.
- **download-artifact logs `Expected Digest: sha256:…`**, the artifact zip's digest, near docker's own `Digest:` line.
  Only the line after the timestamp, followed by `Status: … for <image>`, is the image's.
- **The approvals API has no timestamps** and lists newest first; the order a gate opened in is in the deployment's
  statuses (`gh api repos/<repo>/deployments/<id>/statuses`).

## Verification (one per call, from a checkout of `main` after the merge)

```bash
gh pr view 2731 --repo pcalnon/juniper-ml --json state,mergedAt,mergeCommit
python3 util/ad-hoc/2026-11-29_consolidated_plan_v1_15_20_first_swept_release.py --check
python3 -I util/ad-hoc/2026-11-29_swept_release_sha256_check.py --repo pcalnon/juniper-ml --tag juniper-ci-tools-v0.10.0 --package juniper-ci-tools --version 0.10.0 --workflow publish-ci-tools.yml --port-merge e2e463ea
PYTHON=/opt/miniforge3/envs/JuniperCascor1/bin/python3 bash util/ad-hoc/2026-11-26_publish_port_verify_all_mains.bash
gh api "repos/pcalnon/juniper-ml/code-scanning/analyses?ref=refs/heads/main&per_page=5" --jq '.[] | [.created_at, .commit_sha[0:8], .results_count] | @tsv'
cat /home/pcalnon/Development/python/Juniper/juniper-ml/tmp/worktree-archive-2026-11-30/SOURCES.tsv
```

Expected: MERGED; `--check` exit 0; `RESULT: PASS` (exit 0); `18 of 18 pass`; the merge commit's analysis reads no
more results than its first parent's (a rise means a new alert, as #2685's did); every row of `SOURCES.tsv` PROVED.

## Git state

- `$ME`: branch `worktree-quiet-inventing-penguin`, fast-forwarded to `main` `f63ccdf2` (ml#2712, `CHANGELOG.md`
  only) at 01:25:25Z on 2026-11-30; re-read `origin/main` when the PR is built. Its
  working tree holds this PR's files, uncommitted: the PR is built through the signed-commit API. Its gitignored `tmp/`
  holds the evidence the plan lists; keep it until archived.

## Documents referenced / changed

- **Referenced**: the predecessor handoff (above); the plan, `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md`;
  `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`;
  `reports/2026-11-23_one-artifact-template-sweep-reviews/dispositions.md`; and ml#2708's handoff,
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_run-tests-rollout-cascor-client-and-worker-landed-engine-0-10-1-next.md`.
- **Changed by juniper-ml#2731**: the plan (v1.15.20); `util/ad-hoc/2026-11-29_consolidated_plan_v1_15_20_first_swept_release.py`
  and `util/ad-hoc/2026-11-29_swept_release_sha256_check.py` (new); `reports/2026-11-29_plan-v1-15-20-review/` (new);
  and this handoff (new).
- **Changed outside the repository**: `juniper-ml/tmp/worktree-archive-2026-11-30/` (new), into which six worktrees'
  `tmp/` and `juniper-ml/tmp/retry-after-guard-ssq1mano/` were moved, and the five dirty worktrees' 7,911 uncommitted
  files outside `tmp/` copied, with the scripts that classify, verify and remove them; and the auto-memory files `reference_host_grep_is_ugrep_honouring_ignore_files.md` (a bullet: `xargs command grep` runs nothing, which reads as no match) and `reference_worktree_isolated_session_command_refusals.md` (a paragraph: `git -C` into another worktree of the same repository is refused); `MEMORY.md` unchanged.
