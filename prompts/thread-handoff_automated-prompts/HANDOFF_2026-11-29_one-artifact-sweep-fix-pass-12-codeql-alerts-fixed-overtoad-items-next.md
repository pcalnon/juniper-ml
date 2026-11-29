# Handoff: one-artifact sweep. Fix pass 12 fixes the two CodeQL alerts v1.15.18's landing opened (juniper-ml#2700, plan v1.15.19); what is left is the Overtoad's and four unowned session items

**Written**: 2026-11-29 (`date -u`) by session `d769e173`, worktree
`ME=/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/purring-hugging-hippo`.
It lands with juniper-ml#2700 and supersedes this session's own handoff of ml#2687
(`prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-27_one-artifact-sweep-plan-v1-15-18-landed-overtoad-decisions-and-worktree-archive-next.md`).
That handoff's remaining work stands, but for juniper-observability 0.4.3, which PyPI has served since
2026-11-27T21:34:02Z (below). Its Verification does not: v1.15.18's writer's `--check` now exits 1. It refuses its Date
and Version edits, which v1.15.19 supersedes, and reports three of its insertions pending, inside which v1.15.19 inserts
(it writes nothing while an edit is refused). **Merge approval is per-session: ask the Overtoad again.**

## Done (the record is the plan, `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md`; read it, not this list)

- **The alerts**: after juniper-ml#2685 merged (2026-11-27T00:17:32Z, `26915cbb`), `main`'s CodeQL analysis (00:23:10Z) found #1145
  (`py/uninitialized-local-variable`, error) in `util/ad-hoc/2026-11-23_publish_port_template_identity.py` (`read_regular()`,
  line 793) and #1144 (`py/unused-local-variable`, note) in `util/ad-hoc/2026-11-23_publish_sweep_r2_review_probes.py:491`.
  Both files were landed byte for byte. The PR's own analyses had raised both before the merge (#1144 at 00:03:10Z,
  #1145 at 00:03:26Z) and then read 0.
  - #1145 is a false positive: the one path that skips the `raw` assignment is refused by the kind test after it, before
    `raw` is read. #1144 is real: the binding `text = saved.setdefault(...)` was never read.
- **The Overtoad's choice** (2026-11-29 01:57:01Z, this session's transcript, first timestamped entry): "let's go with
  option 1": fix both in one PR, proved to change no behaviour, with the pins moved and a plan note. Option 1 also said
  it needed the Overtoad's ruling on whether a one-line, behaviour-neutral change counts as the "new pass" that needs a
  review round; that reply did not give it.
- **The Overtoad's rulings** (2026-11-29 10:40:30Z, this session's transcript, first timestamped entry), asked together:
  **"No round needed (Recommended)"**: fix pass 12 is treated as fix pass 11 was, the proof and the two reviews being
  enough; and **"Yes, merge when green (Recommended)"**, for juniper-ml#2700.
- **juniper-ml#2700** (branch `docs/plan-v1-15-19-fix-pass-12`) carries:
  - fix pass 12: the checker binds `raw = b""` before its first test (`a452db3d…` → `859a20c7…`, 1929 lines); the probes
    keep the `setdefault` call and drop the binding (`bc697f2b…` → `9f7e4add…`). Each header gains a `Changed:` line.
  - `util/ad-hoc/2026-11-26_publish_port_check_pr_head.bash` now pins `859a20c7…`; `…verify_all_mains.bash`'s header
    names it.
  - the proof, `util/ad-hoc/2026-11-29_checker_fix_pass_12_equivalence.py`. Each file's statement diff against
    `26915cbb` is exactly the expected one, and `read_regular()` of both versions answers 13 of 13 cases alike. Eight
    mutants fail it, the review's three among them, and the unchanged control passes.
  - plan v1.15.19 (`notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md`), written by
    `util/ad-hoc/2026-11-29_consolidated_plan_v1_15_19_fix_pass_12.py` (11 anchored edits): its §5 note "Fix pass 12,
    2026-11-29" and a line under gap 16 in "What remains", a header bullet and its pointer to ml#2695's news, a §6 line
    for this worktree, a Validation record entry and "Changed by this plan".
  - the review: `reports/2026-11-29_fix-pass-12-review/` (both rounds' briefs, findings and fixes), and this handoff.
    One fresh agent found 1 BLOCKER (this handoff still listed 0.4.3's `pypi` gate as open), 2 MAJOR, 8 MINOR and 9
    NIT. Each was re-checked at its source and applied, except n1, deferred to fix pass 13 (the checker's new docstring
    says "the one path that skips the read", where two paths do; changing it would move the pin again); n5 (round 1's
    `brief.md` stays as the reviewer read it); and n6, the "refuses any checker but `a452db3d...`" of the auto-memory
    file `reference_codeql_unused_global_cascor.md`, due once this PR is on `main` (Remaining work, 3). A second agent
    checked the corrections (the Validation record of `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md`).
  - the plan header's pointer to the news `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`
    records on 2026-11-29 (ml#2695): 0.4.3 on PyPI, and R-OBS-SC-3 moved to 0.4.5. v1.15.19 does not carry it into the
    other passages of `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md`, and no session holds that:
    ml#2697's handoff, the R-OBS-SC-2 lane's newest, does not name the plan (Remaining work, 2).
- **Behaviour**: the done-check (`util/ad-hoc/2026-11-26_publish_port_verify_all_mains.bash`) printed `18 of 18 pass`
  with each checker at 02:07Z on 2026-11-29 (juniper-ml `main` `8c65939b`), every line equal but the clock's and the
  checker's. `check_pr_head.bash` passed juniper-cascor-client#207's head with the new pin.
- **Why nobody saw them**: the CodeQL prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) has no rule
  for a name read before it is bound, and its unused-local rule judges names, not bindings. And #2685's own analyses went quiet: of its 14 merge-ref analyses, the
  last six reported 0 results, so no review thread was posted. Why is not established.

## Remaining work

The plan's §5 note on the template sweep ("What remains") and its §6 mid-wave sitting
(`notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md`) are the authority. In short:

1. **With the Overtoad** (ask; do not act):
   - the two decisions the arc's record (`reports/2026-11-23_one-artifact-template-sweep-reviews/dispositions.md`) leaves to
     the plan (M11-C: pin the build job's steps before the build, as install
     scripts are; M11-E: accept the publish action's re-pushable image tag in writing, or record its digest);
   - the retention of `juniper-ml/tmp/worktree-archive-2026-11-23/` (R18) and `…/worktree-archive-2026-11-26/`; R16 and R17
     (`notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`);
   - removing `ethereal-munching-peacock` and `moonlit-percolating-sun` (R41) and this worktree, `purring-hugging-hippo`,
     each only once ALL of its `tmp/` is archived. Not done for any of the three. This one's: `tmp/v1_15_18/`,
     `tmp/v1_15_19/`, `tmp/fix-pass-12-equivalence/`, `tmp/plan-pr/` and `tmp/publish-port-*/`, copied with `cp -a`
     (`tmp/v1_15_19/review2/` keeps four dangling symlinks of round 2's own tests);
   - the trusted-publisher check (v1.15.17's). juniper-observability 0.4.3's `pypi` gate (run 45739959764) is no longer
     open: PyPI has served 0.4.3 since 2026-11-27T21:34:02Z.
2. **Unowned session work** (no session holds any of it). The 0.4.3 re-read filed under gap 16 is done: PyPI serves
   TestPyPI's files (wheel `4817790d…`, sdist `14c6c7db…`), as ml#2695 records (R14's row) in
   `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`. Left:
   - SWEEP items 28 and 29: a template change through cascor, then every port, then a reviewed checker pass, which is
     now fix pass 13;
   - the residuals' wording (`find_spec` comments' "installs and imports", the banners' "runs the package"): a pin
     round over all ports together;
   - the first Release through a swept publisher: the same sha256 check;
   - the passages of `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md` that still say
     0.4.3 waits at its `pypi` gate (its header's v1.15.18 bullet, §5's first-Release note) or that R-OBS-SC-3 is 0.4.4:
     mark them from the 2026-11-29 entries of `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`
     (ml#2695).
3. **After the merge** (this session's, if it has not done it): n6, the line of the auto-memory file
   `reference_codeql_unused_global_cascor.md` that says `check_pr_head.bash` "refuses any checker but `a452db3d...`"
   (`grep -n 'refuses any checker' ~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/memory/reference_codeql_unused_global_cascor.md`
   then prints nothing).

## Traps (new this session)

- **A PR's CodeQL analyses can raise an alert and then stop reporting it, and the merge opens it on `main`.** #2685's
  first heads raised both alerts; its last six read 0, so no thread was posted. After a multi-commit landing, compare
  `main`'s `results_count` before and after the merge (`gh api "repos/pcalnon/juniper-ml/code-scanning/analyses?ref=refs/heads/main&per_page=10"`).
- **`util/ad-hoc/2026-11-26_flood4_s16_helpers_check.py --list` takes a FILE naming one path per line.** Given the
  scripts themselves, it reads their lines as paths and reports 1,791 files with problems. Pass the scripts positionally.
- **A fast-forward over untracked copies**: git refuses while the worktree holds untracked files that the target
  tracks. Prove each byte-identical to `origin/main`'s blob, move them aside under `tmp/`, then fast-forward
  (`tmp/v1_15_19/ff_to_main.bash`).
- **This session's worktree guard refuses `python3 -c` with multi-line code and heredocs**, as well as complex `git`
  lines. Write the script with the Write tool and run the file.

## Verification (one per call, from a checkout of `main` after the merge)

```bash
gh pr view 2700 --repo pcalnon/juniper-ml --json state,mergedAt,mergeCommit
gh api repos/pcalnon/juniper-ml/code-scanning/alerts/1145 --jq '.state'
gh api repos/pcalnon/juniper-ml/code-scanning/alerts/1144 --jq '.state'
gh api "repos/pcalnon/juniper-ml/code-scanning/analyses?ref=refs/heads/main&per_page=10" --jq '.[] | [.created_at, .commit_sha[0:8], .results_count] | @tsv'
python3 util/ad-hoc/2026-11-29_consolidated_plan_v1_15_19_fix_pass_12.py --check
/opt/miniforge3/envs/JuniperCascor1/bin/python3 -I util/ad-hoc/2026-11-29_checker_fix_pass_12_equivalence.py
python3 util/ad-hoc/2026-11-26_archive_one_artifact_sweep_reviews.py --check
PYTHON=/opt/miniforge3/envs/JuniperCascor1/bin/python3 bash util/ad-hoc/2026-11-26_publish_port_verify_all_mains.bash
```

Expected: MERGED; `fixed` twice, once `main`'s analysis of the merge has run; the merge commit's analysis reads two
results fewer than its first parent's (a smaller drop, or a rise, means a new alert); `--check` exit 0; `RESULT: PASS`
(13 of 13); 70 PASS; `18 of 18 pass`.

## Git state

- `$ME`: branch `worktree-purring-hugging-hippo` at `8c65939b`, fast-forwarded from `b91cecbc` once its 92 changed
  entries were each proved byte-identical to `origin/main`'s blob: the 91 untracked ones were moved to
  `tmp/v1_15_19/pre-ff-untracked/` and the plan's edit was reverted. Its working tree holds this PR's files,
  uncommitted: the PR is built through the signed-commit API. Its gitignored `tmp/` holds the evidence listed above;
  keep it until archived.
- `ethereal-munching-peacock` and `moonlit-percolating-sun`: unchanged by this session since ml#2687.

## Documents referenced / changed

- **Referenced**:
  - ml#2687's handoff (above), which this one supersedes;
  - `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md` (v1.15.19);
  - `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`;
  - `reports/2026-11-23_one-artifact-template-sweep-reviews/dispositions.md` (the FINAL note and the stopping rule).
- **Changed by juniper-ml#2700**: the plan (`notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md`);
  `util/ad-hoc/2026-11-23_publish_port_template_identity.py`,
  `util/ad-hoc/2026-11-23_publish_sweep_r2_review_probes.py`, `util/ad-hoc/2026-11-26_publish_port_check_pr_head.bash`
  and `util/ad-hoc/2026-11-26_publish_port_verify_all_mains.bash` (modified);
  `util/ad-hoc/2026-11-29_checker_fix_pass_12_equivalence.py`, `util/ad-hoc/2026-11-29_consolidated_plan_v1_15_19_fix_pass_12.py`,
  `reports/2026-11-29_fix-pass-12-review/` and this handoff (new).
- **Changed outside the repository**: the auto-memory file `reference_codeql_unused_global_cascor.md` (a paragraph
  appended on 2026-11-27: the prescreen's two blind spots and the PR analyses that read 0); `MEMORY.md` unchanged by this
  session.
