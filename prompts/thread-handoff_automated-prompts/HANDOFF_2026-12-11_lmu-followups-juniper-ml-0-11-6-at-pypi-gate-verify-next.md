# Handoff: LMU follow-ups -- juniper-ml 0.11.6 is cut and parked at the `pypi` gate; verify it after the gate

**Written**: 2026-12-11 ~17:05Z (`date -u`) by session `golden-kindling-starfish` (Claude Code session `016H76Ao31op7XA8Jcv9xkYw`).
- **Worktree**: juniper-ml `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/golden-kindling-starfish`,
  fast-forwarded to `main` `bd15d75e`. Its `tmp/s-golden-kindling-starfish/` holds every log, render, review and
  script of the cut. Its `review-r1/b/copy*` folders are four full-tree copies made by a reviewer agent, about 133 MB each.
- **Durable copy** (it survives `git worktree remove`): the primary's `tmp/lmu-followups-20261204/s-golden-kindling-starfish/`,
  6.6 MB, everything except those full-tree copies and the probe index.
- **Merge approval** is granted by the Overtoad for this arc. **Every PyPI gate is the Overtoad's: never approve one.**
- **Predecessor**: `HANDOFF_2026-12-11_lmu-followups-deploy-pins-landed-juniper-ml-0-11-6-cut-next.md` (ml#2932). Its
  steps 1 to 3 are closed (below). Its step 4 is this handoff's goal. Its steps 5 and 6 carry forward unchanged.

## Goal

After the Overtoad approves publish run **48831088708**'s `pypi` gate, verify what PyPI serves for juniper-ml 0.11.6,
then land the three post-release documents. **The gate is open from 2026-12-11. Approve by 2027-01-10 (day 30); the run
is canceled by 2027-01-15 (day 35).**

## How the predecessor's steps closed

1. **The pre-flight** was re-run from a simulated proposal tree with the floors raised:
   - `[recurrence]` resolves in 32 packages and `[all]` in 96, on Python 3.12, 3.13 and 3.14;
   - recurrence 0.9.0, model 0.8.0 and client 0.3.1.

   PyPI confirms juniper-recurrence 0.9.0 requires `juniper-recurrence-model>=0.8.0,<0.9.0`, the ruled model pin.
2. **The floor sites**: `util/ad-hoc/2026-12-11_juniper_ml_0_11_6_cut_cochanges.py` (on `main`) edits 10 sites and
   applies 17 rewordings:
   - The sites: the two pins, the test contract, four extras tables, README's compatibility table (re-rendered),
     `docs/REFERENCE.md`'s paragraph and its fault note, and the CHANGELOG entry.
   - The rewordings are inside `[0.11.6]`, from the reviews.
   - It asserts exact text, re-runs itself on its own output, and checks that undoing the rewordings and the entry
     gives the original section back.
3. **The cut**:
   - **Proposal juniper-ml#2935**, MERGED `bd15d75e` 16:36:48Z. Commit 1 is `propose.py`'s `6e7a789a`. Commit 2 is the
     co-changes, `71bdea46`. Both are GitHub-verified. Its 31 checks were green.
   - **Release `v0.11.6`**, published 16:59:01Z: Latest, tag at `bd15d75e` (local ceremony, `--target-sha`).
   - **Archive PR juniper-ml#2937** (`release-notes/juniper-ml-v0.11.6`), auto-merge armed. Its head `bd760ad7` is the
     Known Issues fill (below).
   - **Publish run 48831088708**: Build, TestPyPI and the TestPyPI install check succeeded, and `Publish to PyPI` is
     `waiting`. `pending_deployments` lists `pypi`, checked by hand (trap 6).
   - **Byte checks**:
     - the PR head's tree equals the probed simulation tree (`8db26cdc`);
     - the render at the merge equals the reviewed render (`cmp`);
     - both published copies equaled that render before the fill and equal the reviewed filled body after it.

## Remaining work, in order

1. **Wait for the gate. Do not approve it.** Re-probe with the commands below.
2. **Verify** with a dated `util/ad-hoc/` verifier built from two existing scripts:
   - `2026-11-07_verify_juniper_ml_0_11_4_published.py`: `--version`, `--expect` (ONE `requires_dist` entry, so two
     checks or an edit), `--resolve`;
   - `2026-12-08_verify_recurrence_app_0_9_0_published.py`: PyPI = TestPyPI = tag.

   Check:
   - PyPI's files equal TestPyPI's by sha256;
   - the wheel's METADATA carries `juniper-recurrence<0.10.0,>=0.9.0; extra == "recurrence"` and the model pin;
   - `--resolve` of `[recurrence]` and `[all]` yields recurrence 0.9.0 with model 0.8.0.

   The control `--version 0.11.5` must FAIL the floor checks; it must not die in argparse. Use the version-specific
   `/pypi/juniper-ml/0.11.6/json` (CDN lag). Optional, and worth it: measure the notes' user-facing claim in two
   throwaway venvs with `--dry-run --report`. Under 0.11.6, an env holding app 0.8.1 moves to 0.9.0 / 0.8.0; under
   0.11.5, an env holding 0.9.0 moves back to 0.8.1 / 0.6.0.
3. **QUICK_START sample**: `docs/QUICK_START.md`'s `pip list` block says "what `juniper-ml` 0.11.5 resolved to on
   2026-11-15". It shows recurrence 0.8.x and model 0.6.x, which the extras table above it now excludes. Refresh it from
   the PUBLISHED 0.11.6, as #2510 (0.11.4) and #2568 (0.11.5) did, with an `[Unreleased]` entry.
4. **Parent `Juniper/AGENTS.md`**:
   - Update the meta-package bullet of the released paragraph (round-1 finding B-09: lines ~282 and ~314-315 state
     0.11.5's pins), as `util/ad-hoc/2026-11-14_parent_agents_released_paragraph_0_11_5.py` did.
   - The file is UNVERSIONED, with no PR and no CI: back it up, edit with an exact-text script, and diff.
5. **A small docs follow-up (round-1 finding B-06)**: `docs/REFERENCE.md`'s compatibility paragraph says "0.7.0/0.7.1
   changed no floor". That is false: 0.7.0 raised `juniper-cascor-client` to `>=0.5.0`, and the paragraph omits 0.7.1's
   recurrence pins. The sentence was there before this cut, which left it alone. Edit only `_STEM`'s words:
   `ReferenceCompatibilityMatrixTest` pins the rest of the paragraph's shape.
6. **Carried from the predecessor**:
   - its step 5: the smokes owed at the next bring-up (restarting the stack is the Overtoad's call);
   - its step 6: rec#267, #248 (UNOWNED), P3-03/P3-09, harcot#31, ml#2831, R19's row, propose.py and the app README
     `**Version**` line, and REFERENCE's `default_ridge` rows. None is this arc's to take unasked.

## Key context

- **`detect.py` reported juniper-ml `UP_TO_DATE`, not MINOR**, because the floors move only on the `release/` branch and
  nothing that ships moved on `main`. `propose.py` proposes only `UNRELEASED_CHANGES` and refuses a
  `changelog_conflict`. `util/ad-hoc/2026-12-11_juniper_ml_0_11_6_manifest_override.py` asserted detect's exact entry and
  rewrote it to patch 0.11.6. After the merge, detect reports `BUMPED_NOT_RELEASED`, and the ceremony needs no override.
- **The release-day review found 33 problems in a four-week `[Unreleased]`**: round 1 found 28 with three reviewers
  (Added+Changed, Fixed, mechanics), and round 2, on the corrections, found 5. All were applied except two left as
  follow-ups (B-06, B-09). Findings are under the durable copy's `review-r1/` and `review-r2/`.
- **Known Issues** is filled in both copies by `util/ad-hoc/2026-12-11_juniper_ml_0_11_6_known_issues_notes.py`, driven
  by the durable copy's `ceremony/fill_after_cut.bash`. Five items:
  - juniper-recurrence#267;
  - six service-core changes that ship first in the unreleased 0.8.0, which `<0.8.0` caps out;
  - juniper-ml#2763;
  - juniper-data#536;
  - the agent guard's "Still open" spellings.
- **The co-change push hit HTTP 499** on a ~2 MB payload (REFERENCE.md is 1.47 MB). Nothing landed: the head was
  unchanged after 80 s. An identical retry, pinned to the same head, succeeded in 10 s.
- **This host's `gh` has no `pr checks --json`**: use `gh pr view N --json statusCheckRollup` (the durable copy's
  `wait_checks.bash`).
- **The preview script prints its three `# archive/tag/sections` lines to STDERR**; stdout is the body.
- **The sequence-safety probe** is a dangling `git commit-tree --no-gpg-sign` object on `origin/main`, built with a
  private index from the simulated files and never pushed. Both screens passed.
- Never write under `/tmp`; never print an environ. `MEMORY.md` is over its 20 KB target: add nothing to it without
  trimming.

## Verify the starting state

```bash
gh pr view 2935 --repo pcalnon/juniper-ml --json state,mergeCommit --jq '"\(.state) \(.mergeCommit.oid)"'   # MERGED bd15d75e...
gh pr view 2937 --repo pcalnon/juniper-ml --json state,mergeCommit --jq '"\(.state) \(.mergeCommit.oid)"'   # MERGED (auto-merge was armed)
gh api repos/pcalnon/juniper-ml/actions/runs/48831088708/jobs --jq '.jobs[] | "\(.name): \(.status) \(.conclusion)"'   # Publish to PyPI: waiting, until the gate
gh api repos/pcalnon/juniper-ml/actions/runs/48831088708/pending_deployments --jq '.[].environment.name'   # pypi, until the gate
curl -s -o /dev/null -w '%{http_code}\n' https://pypi.org/pypi/juniper-ml/0.11.6/json   # 404 until the gate, then 200
gh release view v0.11.6 --repo pcalnon/juniper-ml --json body --jq .body | command grep -c -E 'juniper-recurrence#267|juniper-data#536'   # >= 2: Known Issues filled
git fetch -q origin main && git show origin/main:pyproject.toml | command grep -n -E 'version =|juniper-recurrence(-model)?>='   # 0.11.6; model >=0.8.0,<0.9.0; >=0.9.0,<0.10.0
```
