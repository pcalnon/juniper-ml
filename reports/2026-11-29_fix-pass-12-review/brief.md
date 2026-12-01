# Fix pass 12: independent adversarial review brief

**For**: one fresh agent, independent of the session that wrote the change (`d769e173`). **Written**: 2026-11-29.
**Your job is to refute.** Assume every claim below is wrong until you have re-derived it from its source.

## What happened

- juniper-ml#2685 (merged 2026-11-27T00:17:32Z as `26915cbb`) landed plan v1.15.18 and the one-artifact template sweep's
  scripts byte for byte. `main`'s CodeQL analysis of the merge then opened two alerts:
  - #1145 `py/uninitialized-local-variable` (error), `util/ad-hoc/2026-11-23_publish_port_template_identity.py:793`
    (the port checker, `read_regular()`);
  - #1144 `py/unused-local-variable` (note), `util/ad-hoc/2026-11-23_publish_sweep_r2_review_probes.py:491` (`suite()`).
- The checker's landed bytes (`a452db3d…`) are the ones every port was checked with. The sweep's record,
  `reports/2026-11-23_one-artifact-template-sweep-reviews/dispositions.md` (§ "Fix pass 11", its **FINAL.** paragraph),
  says "Any later change to it is a new pass". Its stopping rule: no port until a complete review round reports no
  BLOCKER and no MAJOR; fix pass 11 then fixed MINORs and NITs without another round.
- The Overtoad chose to fix both in one PR, proved behaviour-neutral, with the pins moved and a plan note. The session
  calls the checker's change fix pass 12.

## The change (this worktree, uncommitted; the PR is built later through the signed-commit API)

Worktree: `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/purring-hugging-hippo`, at `main` `8c65939b`.
The landed originals are in `tmp/v1_15_19/orig/` (also `git show 26915cbb:<path>`). Compare with `diff -u`.

Modified:
- `util/ad-hoc/2026-11-23_publish_port_template_identity.py`: `raw = b""` before `read_regular()`'s first test, a
  docstring paragraph, a header `Changed:` line.
- `util/ad-hoc/2026-11-23_publish_sweep_r2_review_probes.py`: `text = saved.setdefault(...)` → the bare call with a
  comment; a header `Changed:` line.
- `util/ad-hoc/2026-11-26_publish_port_check_pr_head.bash`: the pinned checker sha256 (`want=`) and its header.
- `util/ad-hoc/2026-11-26_publish_port_verify_all_mains.bash`: its header.
- `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md`: v1.15.19, written by the writer below.

New:
- `util/ad-hoc/2026-11-29_checker_fix_pass_12_equivalence.py`: the proof (statement diff + differential run).
- `util/ad-hoc/2026-11-29_consolidated_plan_v1_15_19_fix_pass_12.py`: the plan writer (10 anchored edits; the
  Validation entry still holds the placeholders `REVIEW_RESULT` and `GATES_RESULT`, filled in after you report).
- `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_one-artifact-sweep-fix-pass-12-codeql-alerts-fixed-overtoad-items-next.md`
  (`#NNNN` is the PR number, not yet known).
- this brief.

Session evidence (read it, do not trust it): `tmp/v1_15_19/done_check_new.out` and `done_check_old.out` (the done-check
with each checker), `tmp/v1_15_19/check_pr_head_207.out`, `tmp/v1_15_19/mutate_equivalence.py` and its runs under
`tmp/v1_15_19/mut/`, `tmp/v1_15_19/date_messages.py` (dates a transcript message by its entries).

## Attack these

A. **Behaviour.** Does anything either file returns, raises, prints or does differ from the landed version, on any
   input? Think about every path through `read_regular()`, exceptions inside the `with` block, and `suite()`'s loop.
B. **CodeQL.** Will the fixed sites still raise their alerts? Does any NEW or CHANGED file contain a pattern CodeQL's
   default Python suite flags (an unused import, variable or global; a name read before it is bound; a file not
   always closed; `except BaseException`; `import x` with `from x import`; implicit string concatenation inside a list
   or tuple; an unguarded `next()` in a generator)? `util/ad-hoc/2026-10-05_codeql_python_prescreen.py` is a predictor
   with known blind spots; reason past it.
C. **The proof.** Could `…equivalence.py` pass while behaviour changed? Is its expected statement diff too loose (for
   example, blind to where a statement sits, or to a changed docstring hiding code) or wrong? Is the `fstat` swap
   simulation faithful to what `read_regular()` does? Does importing the checker as a module have side effects? Run
   it, run the mutation driver, and write at least one mutant of your own that changes behaviour; report whether the
   check catches it.
D. **Pins.** Is every place that names the checker's sha256 as CURRENT updated, and every historical record (the
   archive under `reports/2026-11-23_one-artifact-template-sweep-reviews/`, the earlier handoffs) rightly left alone?
   Does anything else on `main` pin `a452db3d…` or `bc697f2b…` (tests, CI, other scripts)? `bash -n` and
   `shellcheck` both bash files.
E. **The record's facts.** Re-derive each fact in the writer's new texts and the handoff from its source: alert numbers,
   rules, severities, lines, states and instances (`gh api repos/pcalnon/juniper-ml/code-scanning/alerts/1145`,
   `.../1144`, `.../instances`); the analyses (`gh api "repos/pcalnon/juniper-ml/code-scanning/analyses?ref=refs/pull/2685/merge&per_page=30"`
   and `?ref=refs/heads/main`), including "14 analyses, one per pushed head (13 batches and one BEHIND refresh)",
   "seven of the first eight reported 1 or 2 results and the last six 0", "326 results to 328"; PR #2685's commits
   (`gh api repos/pcalnon/juniper-ml/pulls/2685/commits --paginate`); hashes (`sha256sum`) and line counts (`wc -l`);
   the Overtoad's words and time (`python3 -I tmp/v1_15_19/date_messages.py "let's go with option 1"`); the FINAL note
   and stopping rule as quoted; the done-check and PR-head outputs; the memory files' times
   (`stat` on `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/memory/reference_codeql_unused_global_cascor.md`
   and `reference_commit_pr_mechanics_hub.md`); the run directories named in "Created outside the repository".
F. **The writer.** Exact anchors; idempotent (`--check` exits 0 now); the long-line guard; which v1.15.18 texts it
   changes (expected: only the Date and Version lines' text); the Markdown it produces (list nesting, blank lines
   around lists, MD032).
G. **The handoff.** Accurate, complete against the plan's "What remains", its goal statement near ~1,200 words or
   under, every verification command correct and its expected output right, every document it cites named by file.

## Constraints

- Read-only, except your outputs under `tmp/v1_15_19/review/` and tool outputs under this worktree's `tmp/`. **Never
  write under `/tmp` or `/var/tmp`.** No `git` commit, stage, stash, push or checkout; no edit to any tracked file.
- GitHub: GET requests only (`gh api` without a method, `gh pr view`). Never print a token or secret value.
- This worktree's Bash guard refuses complex `git` lines, heredocs and multi-line `python3 -c`: write a script under
  `tmp/v1_15_19/review/` with the Write tool, then run the file.
- Do not run `util/reap_pytest_orphans.bash`, `util/juniper_chop_all.bash` or anything that stops processes.
- The checker needs PyYAML: use `/opt/miniforge3/envs/JuniperCascor1/bin/python3`.

## Output

- `tmp/v1_15_19/review/findings.txt`: one block per finding:
  `ID | SEVERITY | where (file:line or plan passage) | claim | evidence (command and output excerpt) | proposed fix`.
  Severity: BLOCKER (behaviour changed, a pin broken, or a false statement that would mislead an action); MAJOR (a false
  or unsupported fact in the record, or a check that can pass vacuously); MINOR (imprecise or incomplete); NIT (wording).
- `tmp/v1_15_19/review/fixes.json`: a JSON list of `{"id", "severity", "file", "old", "new"}`, exact strings, one per
  text fix you propose (none for a finding with no text fix).
- Your final message: the counts by severity and the three most important findings, under 200 words.
