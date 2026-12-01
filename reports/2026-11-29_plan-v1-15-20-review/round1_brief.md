# Review brief: consolidated plan v1.15.20 (round 1), session 30dd287a, 2026-11-29

You are an independent, adversarial reviewer. A session wrote a record revision of a long planning document and two
small scripts. Find what is wrong before it is published. Assume every claim is false until you have re-derived it
from a primary source. Your findings decide whether this lands.

## Where everything is

- Worktree (read everything here; run commands from it):
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/quiet-inventing-penguin`
  - It is at `98d41b97` (juniper-ml `main`), with these UNCOMMITTED changes (see them with `git diff` and
    `git status --short`; untracked files are new):
    - `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md` (modified: v1.15.19 -> v1.15.20);
    - `util/ad-hoc/2026-11-29_consolidated_plan_v1_15_20_first_swept_release.py` (new: the writer that made the
      plan's edit; its docstring says why);
    - `util/ad-hoc/2026-11-29_swept_release_sha256_check.py` (new: the check the revision records).
- The predecessor's handoff, which named the work: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_one-artifact-sweep-fix-pass-12-codeql-alerts-fixed-overtoad-items-next.md`
  (its "Remaining work", item 2, the fourth and third bullets).
- The source of the R-OBS-SC-2 news: `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`,
  sections "Checked and changed, 2026-11-26 to 2026-11-29" and "Checked and changed, 2026-11-29", and its section 4,
  gap 16.
- The check's own runs: `tmp/swept-release-check/*/*/result.txt` in the worktree (ci-tools 0.10.0 twice, the second
  after a regex fix; observability 0.4.3 as a negative control).

## What the change claims (verify each; do not trust this list either)

1. juniper-ci-tools-v0.10.0 (Release published 2026-11-29 01:55:33Z) is the FIRST Release in any of the eight
   publishing repositories (juniper-cascor, -canopy, -data, -data-client, -cascor-client, -cascor-worker,
   -recurrence, juniper-ml) to run a publisher swept by the one-artifact template sweep (cascor#777 and the 15 ports
   merged 2026-11-24 to 2026-11-26; juniper-ml's port is juniper-ml#2673, merge `e2e463ea`).
2. Its run 46213391196's jobs, steps, times, the `pypi` approval, the artifact, SHA256SUMS, TestPyPI's and PyPI's
   files (sha256 `4608a2e5…`, `6f6a193a…`) and their provenance environments, as the plan's new section 5 bullet
   "The first Release through a swept publisher" states them.
3. The publish action image digest `sha256:411241df…` pulled by both upload jobs of 0.10.0 and of 0.4.3, and served by
   GHCR for `ghcr.io/pypa/gh-action-pypi-publish:7245906f…` on 2026-11-29; and that no record of the template sweep's
   review holds a digest.
4. Every passage of the plan that still put juniper-observability 0.4.3 at its `pypi` gate, or gave R-OBS-SC-3 0.4.4,
   or had R21's second pass / R22 still to come, is now marked. Hunt for the ones it MISSED (grep the plan for
   `0.4.4`, `pypi\` gate`, `PyPI has no`, `R22`, `second pass`, `0.4.3`, `waits at`, `newest`), and judge whether each
   mark is accurate and placed under the right passage.
5. The verification facts in the new Validation record entry (alerts 1145/1144 fixed; analyses 326 vs 328; the
   equivalence proof, the archive check, the done-check), and the claim that v1.15.19's writer's `--check` exits 1 on
   `main` only because juniper-ml#2703 respelled one word of its note three times.
6. The check script: can it PASS when it should not? Read it line by line. Consider: annotated tags; several release
   runs or attempts; `filter=latest`; job-name matching; an artifact holding two files of one name; SHA256SUMS
   parsing; dict equality of index files vs SHA256SUMS; an index that 404s; provenance parsing; the digest regexes.
   Run it yourself if useful (it writes only a new directory under the worktree's `tmp/swept-release-check/`).
7. The writer: idempotent (`--check` now exits 0); anchors unique; no new line over 512 characters; nothing it
   inserts contradicts text elsewhere in the plan (scoping statements, counts, "the newest", "no Release has", "the
   first", "done").

Also judge: is anything the predecessor handoff listed as remaining work dropped or misdescribed by this revision
(residue loss)? Does any sentence overstate what was measured (a "first", a "no record", an "exactly")?

## Rules

- Read-only, except that you WRITE exactly two files:
  `tmp/s30dd287a/review1/findings.txt` and `tmp/s30dd287a/review1/fixes.json` (under the worktree). A `.md` write is
  refused for you; use these names.
- Never write anything under `/tmp` (nor `/var/tmp`); use the worktree's `tmp/` if you need scratch (`tmp/s30dd287a/review1/scratch/`).
- No git command that changes state (no commit, add, checkout, stash, reset, fetch is fine). Do not edit the plan or
  the scripts. Do not run the writer without `--check`.
- Network: read-only GETs only (`gh api` GETs, PyPI/TestPyPI JSON and integrity APIs, GHCR). Never send a secret,
  token, email address or other personal detail anywhere.
- The host's `grep` is ugrep and honours `.gitignore`, so a recursive `grep` skips `tmp/`: use `command grep`.
- Cite a time only when a tool printed it.

## Output

`findings.txt`: one block per finding, most severe first:

```
ID: R1-01
SEVERITY: BLOCKER | MAJOR | MINOR | NIT
WHERE: <file>:<line or quoted anchor>
CLAIM: <what the text says>
EVIDENCE: <the command you ran and the output that refutes or qualifies it>
FIX: <the exact replacement text, or what to do>
```

End with a summary line: `TOTAL: <n> BLOCKER, <n> MAJOR, <n> MINOR, <n> NIT`, and one paragraph on residue loss.

`fixes.json`: a JSON list of `{"id": ..., "file": ..., "old": <exact text>, "new": <exact text>, "why": ...}` for every
finding with a mechanical fix (`old` must occur exactly once in the file as it stands).

Your final message: the TOTAL line and the IDs of every BLOCKER and MAJOR, one line each.
