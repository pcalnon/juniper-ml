# Handoff: LMU follow-ups -- juniper-recurrence 0.9.0 is cut and parked at its `pypi` gate; verify it after the Overtoad's approval

**Written**: 2026-12-08 ~00:50Z (`date -u`) by session `gentle-pondering-dragon`.
- **Worktrees**: juniper-ml `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/gentle-pondering-dragon`
  (branch `worktree-gentle-pondering-dragon`, nothing committed locally). This handoff and the cut's two `util/ad-hoc/`
  scripts land on `main` in their own PR. The read-only recurrence worktree
  `worktrees/juniper-recurrence--read--app-0-9-0-cut--20261207-1656--d9f1005f` is REMOVED (it held no `tmp/`).
- **Durable copy** (survives `git worktree remove`): the primary checkout's
  `tmp/lmu-followups-20261204/s-gentle-pondering-dragon/` holds every script, log, review, render and simulated tree.
- **Merge approval**: granted by the Overtoad for this arc. **Every PyPI gate is the Overtoad's: never approve one.**
- **Predecessor**: `HANDOFF_2026-12-07_lmu-followups-r3b-landed-app-0-9-0-release-next.md` (on `main` since ml#2918).

## Goal

The Overtoad's ruling 2 of 2026-12-05 asked for juniper-recurrence's app **0.9.0**: one release carrying #252, R3b and
R19's floors. It is cut. Once the Overtoad approves the `pypi` gate of publish run **47956228155**:
1. verify what PyPI serves;
2. hand over the Overtoad's two calls: the deploy image pin, and juniper-ml's `[recurrence]` caps.

## Completed in this session

- **The predecessor's step 2 rested on a false premise.** It expected the propose run to open a juniper-ml ceiling PR.
  `propose.py` never opens a meta follow-on for a sibling-repo upstream: the dry run reads
  `escaped -> deferred (juniper-ml meta stays manual per Q-META; no follow-on PR)`, and the run opened 0 follow-ons.
  The real problem behind it is review finding S-2:
  - juniper-ml 0.11.5 caps `[recurrence]` (and so `[all]`) at `juniper-recurrence<0.9.0` and
    `juniper-recurrence-model<0.7.0`;
  - so `pip install -U "juniper-ml[all]"` moves an environment holding 0.9.0 back to 0.8.1, with model 0.6.0;
  - the notes now say so. The decision is the Overtoad's (remaining work, step 4).
- **Proposal juniper-recurrence#268**, opened by `propose.py --execute --cross-repo --release-date 2026-12-08` from a
  local throwaway ecosystem root.
  - A co-change commit, `e826e5ee`, followed: 33 exact-text edits from
    `util/ad-hoc/2026-12-08_juniper_recurrence_0_9_0_cut_cochanges.py`. It was built from the PR head, and every file
    was compared byte for byte with the reviewed copy before the push and after it.
  - It carries the R19 floors: `juniper-service-core>=0.7.2,<0.8.0`, and `juniper-observability[prometheus]>=0.4.2`
    under `[observability]`.
  - It makes `[0.9.0]` true on release day: it compares with 0.8.1, not with `main`'s unreleased intermediate states.
  - It fixes the carriers: the app README, which is the PyPI page (`Version: 0.2.0`; which tags predate the
    one-artifact publisher); `AGENTS.md:121` and `:250`; and `conf/conda_environment.yaml`.
  - **MERGED `bb6116e6`** (2026-12-08 00:38:58Z, signed); all six push runs on it are green.
- **Reviews**: three independent agents.
  - Round 1: claims C-1 to C-17, and scope plus the security header, S-1 to S-21. Four MUST-FIXes each; three of them
    were found by both reviewers.
  - Round 2 reviewed the corrections, R2-1 to R2-8, and found no MUST-FIX.
  - The final body equals round 2's independently patched preview, byte for byte.
  - Their files are in the durable copy: `review1-claims/`, `review1-scope/`, `review2/`.
- **Checks on the release tree**:
  - the app suite on Python 3.13: 606 passed, 98.56%, per-file gate PASS;
  - pinning service-core 0.7.1, or observability 0.4.1 under the extra, is refused with the new floors and accepted
    without them;
  - every pre-commit hook passes on the six files; version drift OK; `AGENTS.md` at 19,901 of 20,000 characters.
- **Ceremony**, run locally with `--target-sha bb6116e6…`, `--cross-repo` and `--release-date 2026-12-08`:
  - **Release `juniper-recurrence-v0.9.0`** (00:42:58Z, Latest; the tag points at `bb6116e6`);
  - archive PR **juniper-ml#2921**, armed for squash;
  - the security header filled in both copies from `util/ad-hoc/2026-12-08_juniper_recurrence_0_9_0_security_notes_header.py`
    (archive commit `8be16b3f`, then `gh release edit`), and both read back equal to the reviewed fill. The severity is
    "None: not reachable in this service": the app never configures Sentry.
- **Gate**: in publish run 47956228155, Build, `Publish to TestPyPI` and `Verify the TestPyPI install` all succeeded.
  `Publish to PyPI` is WAITING and `pending_deployments` lists `pypi`. This was checked by hand: the first
  `PENDING_PYPI_APPROVAL`, at `--monitor-timeout 30`, was premature (trap 6). **Approve by 2027-01-07; GitHub cancels
  the run by 2027-01-12.** TestPyPI serves 0.9.0; PyPI answers 404.
- **Image**: publish-image.yml run 47956228163 succeeded. GHCR has `juniper-recurrence:0.9.0` and `:0.9`. That
  workflow has no environment gate.

## Remaining work, in order

1. Confirm juniper-ml#2921 and this handoff's PR are MERGED.
2. **After the Overtoad approves the gate**, verify with a new dated copy of
   `util/ad-hoc/2026-12-07_verify_model_0_8_0_data_0_18_0_published.py`:
   - the PyPI files' sha256 equals TestPyPI's;
   - every archive member is blob-identical to tag `juniper-recurrence-v0.9.0` (`bb6116e6`);
   - METADATA carries the two floors and model `>=0.8.0,<0.9.0`;
   - a `--control` against 0.8.1 fails.
3. The deploy image pin (juniper-deploy) is the Overtoad's call.
4. **Ask the Overtoad about juniper-ml's `[recurrence]` caps (S-2)**, if this session's closing question went
   unanswered. Options:
   - a meta patch release after the gate, widening to `juniper-recurrence>=0.9.0,<0.10.0` and
     `juniper-recurrence-model>=0.8.0,<0.9.0`;
   - fold the change into the next meta release;
   - widen on `main` only.
5. **Not this arc's to take unasked**:
   - juniper-recurrence#267 (the client cannot send `alignment`) and #248 (UNOWNED);
   - P3-03 and P3-09; harcot#31; juniper-ml#2831;
   - R19's row in `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`. Both halves are
     now cut (data 0.18.0, app 0.9.0), but that is another arc's document;
   - `propose.py` does not carry the app README's `**Version**` line (stale from 0.2.0 to 0.8.1; set by hand this time);
   - `docs/REFERENCE.md`'s stale `default_ridge` rows (flagged in ml#2917).

## Key context

- **Landing**: no local commit. Use `util/open_signed_pr.py`, `util/push_signed_commit.py --expected-head` and
  `util/safe_merge.py` (read its `MERGED` line).
- **Never pipe a mutating script through `tail`.** The first co-change push failed unseen: its error went to
  unbuffered stderr, ahead of buffered stdout. And under `pipefail` with `set -e`, `N=$(ls glob | wc -l)` exits
  silently when nothing matches; that killed the first ceremony attempt before it ran. Use `find`.
- **A floor under an extra reaches only `pip install -U "pkg[extra]"`**, and `pip check` does not check a requirement
  that sits under an extra. Both were measured by the reviewers (pip 26.2.1 and 26.3).
- **The cut script's anchors**: an edit whose new text contains its old text cannot be told applied from owed. The
  script anchors such an edit across the next entry's first line, and a guard checks that every pair is disjoint.
- **The worktree guard** refuses compound commands that name git: put such steps in a script.
- **Memory**: the arc's file is `project_lmu_followups_r1_r5_arc_2026-12-02.md`. This cut's traps are in
  `reference_release_train_ceremony_traps_2026-09-09.md` (the 2026-12-08 section). `MEMORY.md` is over its 20 KB
  target: add nothing to it without trimming.
- Never write under `/tmp`; never print an environ.

## Verify the starting state

```bash
gh pr view 268 --repo pcalnon/juniper-recurrence --json state,mergeCommit --jq '"\(.state) \(.mergeCommit.oid)"'   # MERGED bb6116e6...
gh release view juniper-recurrence-v0.9.0 --repo pcalnon/juniper-recurrence --json tagName,publishedAt --jq '"\(.tagName) \(.publishedAt)"'
gh run view 47956228155 --repo pcalnon/juniper-recurrence --json status,conclusion --jq '"\(.status)/\(.conclusion)"'   # waiting/ until approved
gh api repos/pcalnon/juniper-recurrence/actions/runs/47956228155/pending_deployments --jq '.[].environment.name'      # pypi until approved
curl -s -o /dev/null -w '%{http_code}\n' https://pypi.org/pypi/juniper-recurrence/0.9.0/json                          # 404 until the gate, then 200
gh pr view 2921 --repo pcalnon/juniper-ml --json state --jq .state                                                    # MERGED
```
