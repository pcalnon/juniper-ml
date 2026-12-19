# Thread Handoff: Terraform primer, rounds 1-3 done; round 4, then the signed PR and the merge

**Date**: 2026-12-05
**Worktree**: `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/starry-churning-thimble` (branch `worktree-starry-churning-thimble`, at `f2d058038`; nothing committed, nothing staged)
**Predecessor session**: https://claude.ai/code/session_016H76AorqehEDpEpFn1sgbB

---

## Handoff goal

Continue the Terraform primer arc: run validation round 4 on the primer, repeat until a round finds zero defects, then open the signed PR and merge it.

**The owner's request (verbatim)**: "let's create a primer for Terraform. development of this primer should follow the same process, format, and requirements utilzed during the developmnet of the API and K8s primers. let's ensure best practices are included. the focus should be on use in linux environments. the primer should include terraform use for creating and configuring linux servers, maintainig system state, and for policy as code. Reusable modules and task automation should be included as well as use in CI/CD pipelines. the primer should also include differences and similarities between on-prem and cloud implementations. also included should be a rigorously documented and explained, from-scratch implementation for a non-trivial use case validation should be performed iaw requirements used for previous primers, to avoid and correct for hallucinations while limiting token use as practicable."

**The owner's answers**:

- VMs on the workstation are approved: "ensure that this process is fully documented to allow clean-room repeatability".
- Merge: **"Merge when validated"**. This is explicit merge approval for this primer PR once a validation round finds zero defects and CI passes.
- Scale: "K8s scale, ~1.5–2k lines". The draft is 2,898 lines because the complete runnable example is embedded. Its prose is about 1,240 lines at 80 columns. Say so in the final report.

### Completed

- **The primer**, `notes/JUNIPER_2026-12-05_JUNIPER-ECOSYSTEM_TERRAFORM-PRIMER.md` (untracked):
  - §0 and Part I (§1-§8);
  - Part II, §9.1-§9.16: the worked example `juniper-fleet`, 43 files embedded between `<!-- example-file: juniper-fleet/... -->` markers;
  - §10, gaps G1-G17;
  - Appendix A (the harness and its runs), Appendix B (the validation record, row 4 is `ROUND-4-PENDING`), Appendix C (sources).
- **Three validation rounds**, three adversarial lanes each:
  - A: Terraform and tooling.
  - B: Linux, cloud, CI and clean-room repeatability.
  - C: evidence, consistency and coverage.

  The findings went 81 → 38 → 22, with 0 blockers in every round. Every finding was checked against its source before it was applied. Round 3's major was found by all three lanes: the Conftest inline-ingress rule refused every in-place security-group update. It is fixed.
- **The definitive run**, `tmp/terraform-primer/runs/20261205T133414Z`: the code was extracted from the current primer, and all stages ran (`static`, `evidence`, `up`, `demo`, `down`). It has 104 records (72 commands, 32 assertions), all passing. `conftest verify` passed 19/19, and `terraform test` passed 4 + 2 + 6 + 1 runs. §9.14-§9.16 and Appendix A quote it. The VMs, database and volume are torn down, and the image is still cached.
- **Scripts**, all untracked, all new:
  - `util/ad-hoc/2026-12-05_run_terraform_primer_example.py`: the harness;
  - `util/ad-hoc/2026-12-05_bootstrap_terraform_primer_tools.bash`;
  - `util/ad-hoc/2026-12-05_fetch_terraform_primer_sources.bash`, which now also saves `source-files/` and the pinned postgres entrypoint;
  - `util/ad-hoc/2026-12-05_terraform_schema_summary.py`;
  - `util/ad-hoc/2026-12-05_terraform_primer_source_grep.py`;
  - `util/ad-hoc/2026-12-05_terraform_primer_apply_fixes.py`;
  - `util/ad-hoc/2026-12-05_terraform_primer_replace_region.py`;
  - `util/ad-hoc/2026-12-05_terraform_primer_wrap_long_lines.py`.
- **The PR body draft**, `tmp/terraform-primer/pr/PR_BODY.md`. It is stale: update the placeholders `PROSE-LINES`, `CODE-LINES`, `ROUND-1-OUTCOME` and `ROUND-2`, the run id (now `20261205T133414Z`, 104 records), and the rounds 2-4 rows of the validation table.

### Remaining

1. **Round 4.**
   - Freeze `tmp/terraform-primer/validation/round4/primer-frozen.md` with its sha256.
   - Write `round3-to-round4.diff` against `round3/primer-frozen.md`.
   - Copy `round3/BRIEF-COMMON.txt` to round 4 and update its round numbers, paths, the definitive run (`20261205T133414Z`), the ID prefix (`A4-`), and the round-3 record files (`round3/own/accepted-r3.txt`, `fixes-r3.json`, `fixes-r3-results.json`, `appB-r3.json`, `apply_code_fixes.py`).
   - Launch three lanes in one message (`general-purpose` agents). Their briefs are in the round-3 Agent prompts; the lenses are as above.
   - Convergence model from the K8s primer (PR #2101): a lane whose round comes back clean need not run again unless its area changes.
2. **Triage each round.**
   - Verify the key claims yourself; drop duplicates across lanes.
   - Apply code fixes to `tmp/terraform-primer/example/juniper-fleet/`, then run `embed`, then apply the text fixes with the apply tool.
   - Fill the Appendix B row.
   - If any code changed, re-run the harness (`all`) and update the §9.14-§9.16 and Appendix A figures, as rounds 2 and 3 did; see `round3/own/fixes-r3-results.json` for the shape.
   - Repeat until a round finds 0 defects.
3. **Pre-checks on the final primer:**
   - markdownlint;
   - `check-embed`;
   - G-TMP: `python3 util/tmp_path_literal_check.py <files>`;
   - the CodeQL prescreen, on every new `.py`: `python3 util/ad-hoc/2026-10-05_codeql_python_prescreen.py <file>`;
   - the leak scan: copy the 9 files into `tmp/terraform-primer/leakscan/`, then run `bash tmp/terraform-primer/leakscan.sh`;
   - the doc-link check, with the standard excludes plus `--exclude tmp`.
4. **Open the PR** with `python3 util/open_signed_pr.py --repo juniper-ml --branch docs/terraform-primer --add <local>:<repo path> ... --message ... --commit-body-file ... --title ... --body-file tmp/terraform-primer/pr/PR_BODY.md`.
   - Add 10 files: the primer, the 8 scripts, and this handoff file.
   - Do a `--dry-run` first.
   - The commit body ends with the trailer paragraph `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` / `Claude-Session: https://claude.ai/code/session_016H76AorqehEDpEpFn1sgbB`.
   - The PR body ends with `🤖 Generated with [Claude Code](https://claude.com/claude-code)` and the session URL.
   - Follow the format of #2101: Summary, Grounding, Validation table, a **Changed** list naming every file, and Requirements ("None tracked").
5. **Merge.** Wait for CI, then merge with `python3 -u util/safe_merge.py`. Read its `MERGED` line: exit 0 alone does not mean merged.

### Key context and traps

- **The worktree guard** refuses Bash commands containing `github`, `gitleaks` or `.github` together with compound syntax. Put such steps in a script or JSON file, and run multi-`cd` steps separately.
- **The apply tool** (`--doc --fixes ... --accept IDs`):
  - A bare ID expands to all of that finding's edits; `#n` selects one.
  - An edit whose `old` overlaps a `new` applied in the same run is skipped. Apply chained edits in a second run.
  - To take one edit of a multi-edit finding, copy it under a new ID (see `round3/own/add_single_edits.py`).
- **Line length:** after edits, run the wrap script. Table rows cannot wrap; shorten them by hand (markdownlint limit 512). The `notes/` folder is excluded from the pre-commit markdownlint hook, but keep the primer clean.
- **The harness:** `python3 -u util/ad-hoc/2026-12-05_run_terraform_primer_example.py --image /home/pcalnon/Development/python/Juniper/juniper-ml/tmp/terraform-primer/images/ubuntu-26.04-server-cloudimg-amd64.img all`. It takes about 7 minutes; run it in the background.
  - It sets `SEED_DIR`/`TMPDIR` to `~/.local/state/juniper-fleet/<run-id>`. A long `TMPDIR` (over about 90 characters) breaks provider plugin sockets, which are limited to 108 bytes.
  - `up` refuses to start if `jf-*` libvirt objects, the lab route or port 55432 already exist.
- **Lane briefs** forbid:
  - `up`/`demo`/`down`/`all`, VM changes and sudo;
  - writing to `/tmp`;
  - printing secrets, or opening any `secrets/` directory or `.env*` file;
  - sending owner data anywhere.

  Lanes write `findings.txt` and `fixes.json` (a `.md` write is refused). They use the shared plugin cache `tmp/terraform-primer/validation/plugin-cache`.
- **Settled claims; do not re-litigate:**
  - "keep the plan role read-only" is rejected, because S3 `use_lockfile` writes `<key>.tflock`;
  - environments do not isolate self-hosted runners; GitHub's page says so, and the primer quotes it.
- **Retention:** `tmp/terraform-primer/` holds every run, round and evidence file. Keep it, per the `tmp/` retention rule. Delete only re-downloadable provider caches inside lane directories, after their round closes.

### Verification commands (starting state)

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/starry-churning-thimble
git status --short                       # 9 untracked files (+ this handoff once written)
wc -l notes/JUNIPER_2026-12-05_JUNIPER-ECOSYSTEM_TERRAFORM-PRIMER.md          # 2898
python3 util/ad-hoc/2026-12-05_run_terraform_primer_example.py --source-dir tmp/terraform-primer/example/juniper-fleet check-embed   # "differ from the tree: none"
~/.cache/pre-commit/repo2m2h173s/node_env-default/bin/markdownlint --config .markdownlint.yaml notes/JUNIPER_2026-12-05_JUNIPER-ECOSYSTEM_TERRAFORM-PRIMER.md   # no output
command grep -n 'ROUND-4-PENDING' notes/JUNIPER_2026-12-05_JUNIPER-ECOSYSTEM_TERRAFORM-PRIMER.md
virsh -c qemu:///system list --all --name | command grep -c '^jf-'   # 0
```
