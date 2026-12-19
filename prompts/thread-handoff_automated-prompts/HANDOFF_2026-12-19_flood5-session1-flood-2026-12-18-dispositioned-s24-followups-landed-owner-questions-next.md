# Handoff: flood-5 session 1 -- the 2026-12-18 Cursor flood dispositioned; the S24 follow-ups landed; the Overtoad's questions next

**Date**: 2026-12-19 (times UTC, from `date -u` or an API)

**Arc**: the Cursor flood disposition, continued from flood-4 session 25 (its log ends 2026-12-14 03:42Z; the Overtoad's prompt says it stopped on usage limits) by Amp
thread `T-01a28e75-cc17-7205-b55b-bfafa1fd9a20` (<https://ampcode.com/threads/T-01a28e75-cc17-7205-b55b-bfafa1fd9a20>), in
the orchestrator worktree `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast`
(S). It continues `HANDOFF_2026-12-13_flood4-session24-all-27-cursor-prs-landed-rulings-s24-followups-next.md`.

**The running log is the detail**: `tmp/flood5/session1/STATE.txt` (every step, with times); landing logs
`tmp/flood5/session1/land/` (`lander.log` is the lander's); lane briefs and outputs `tmp/flood5/session1/val/<lane>/`
(`findings.txt`, `manifest.json`, `commit_message.txt`, `pr_body.md`, `close_comments.json`). Session 25's are under
`tmp/flood4/session25/`. RETAIN all of it.

**Merge approval**: typed with this session's first prompt ("Merge approval granted for this work arc."). A handoff cannot
carry it: the next session needs its own.

---

## Goal for the next session

```text
Continue the Cursor flood disposition arc from
prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-19_flood5-session1-flood-2026-12-18-dispositioned-s24-followups-landed-owner-questions-next.md.
Work in /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast.
Run the Verification block; read the tail of tmp/flood5/session1/STATE.txt and land/lander.log.

Done (verify on GitHub): every Cursor PR of the 2026-12-18 flood (#2988-#3008) is merged or closed. #2989 and #2991
merged to main directly (owner-maintained). Carried, each closed with a comment naming its carrier: juniper-ml#3020 (git
containment; #2994 #3003 #3004 #3007 #3001 #3005), #3021 (orchestrator pins + docs; #2992 #2993 #3002 #2988 #2995 #2997
#2999 #3008), #3022 (Ollama/local-LLM; #2996 #2998 #3000). #2990 had merged into #2988's Cursor branch (no comment); its
text is carried by #3021. The S24 follow-ups, all merged: #3023 (S24-Q4 pin, 2915f21c), #3024 (S24-Q2 pool guards,
b1a71e0c), #3025 (S24-Q2 migration note, 94a6840f), juniper-cascor#794 (S24-Q2 port, c189d7de, 2026-12-14),
juniper-canopy#867 (S24-Q3 hybrid, c3e3c2e3). The record PR (floods record + flood-4 record update + this handoff + the
lander) is the last.

Remaining:
1. Confirm the record PR MERGED (its lander may have died with the session); if open, read why (checks, BEHIND, DIRTY)
   and land it. Then compare S's untracked copies of this handoff and the lander with main's and remove them.
2. juniper-ml#2985 (the Overtoad's own branch: three superseded Cursor docs commits + papers/, prompts/, refs/,
   resources/install_ollama.bash, .amp/settings.json, conflicted_files.txt): the Overtoad decides.
3. Ask the Overtoad, in ONE dialog, the questions collected in the record's open-items section (lane questions for
   gitc, orchtests, llm, canopy-fold, pool-guards, the migration note's Q1-Q10); then build only what is ruled.
```

## Key context (traps met in this session)

- **`main` requires PRs to be up to date, and other arcs land all day.** Every merge restarts every other open PR's ~20 min
  CI. The orchestrator arc (Amp thread `T-01a28c8c-9adf-71b2-b4a1-b910a0a776c5`) asked for, and got, two holds (#3013,
  #3015). Coordinate with send_thread_message before arming a merge while another arc is landing.
- **A whole-file signed upload reverts what moved on `main`.** `util/ad-hoc/2026-12-19_flood5_lander.py` refuses to open
  a carrier unless every file it touches has, on `main`, the carrier parent's blob. Carriers were pre-stacked
  (#3020 -> #3021 -> #3022 -> #3023 -> #3024) so each landed without a re-cut.
- **A conflicting PR cannot be fixed in place without a force-push** (which needs approval): #3018 was re-cut as #3020 and
  closed. Adjacent CHANGELOG/REFERENCE entries conflict server-side even when each side contains the other's text.
- **juniper-canopy's Pre-commit (Python 3.14) leg failed** on PRs whose pre-commit environment was built fresh, from flake8-bugbear 26.12.10's B916, until the Overtoad's juniper-canopy#866 (cap
  bugbear) was landed here (bb6e03d5).
- **`pkill -f <pattern>` matched the shell running it** and killed it. Kill by pid.
- **REFERENCE's footer stamp drifts** (it read 0.6.118 under a 0.6.119 header); #3013 repaired it. No check compares the two.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast
date -u
git fetch origin main --quiet
git log --oneline -12 origin/main
tail -30 tmp/flood5/session1/STATE.txt
tail -15 tmp/flood5/session1/land/lander.log
for n in 3020 3021 3022 3023 3024 3025; do gh pr view $n --repo pcalnon/juniper-ml --json number,state,mergeCommit --jq '"#\(.number) \(.state) \((.mergeCommit.oid//"")[0:8])"'; done
gh pr view 867 --repo pcalnon/juniper-canopy --json state --jq .state
gh pr list --repo pcalnon/juniper-ml --state open --limit 100 --json number,author,title --jq '.[]|"\(.number) \(.author.login) \(.title)"'
git status --short
```

## Git status

- S: branch `worktree-hidden-scribbling-toast`, fast-forwarded to `main` during the session. Untracked: `tmp/` (keep) and,
  until the record PR merges, this handoff and `util/ad-hoc/2026-12-19_flood5_lander.py` (the record PR lands both; then
  compare with main's and remove the untracked copies).
- Never sweep other worktrees; the orchestrator arc's `orch-row1-*` worktrees and `curious-plotting-hummingbird` are live.

## Documents created or modified in this session

- **Landed (juniper-ml)**: #3020 `util/orchestrator/sandbox.py`, `util/orchestrator/gates.py`,
  `tests/test_orchestrator_git_containment.py`; #3021 `tests/test_orchestrator_bounds.py`; #3022
  `tests/test_ollama_bench_grades.py`, `tests/test_ollama_config_stage.py`; #3023 `tests/test_list_runs.py`; #3024
  `tests/test_service_fork_drift.py`, `juniper-service-core/CHANGELOG.md`; each with `docs/REFERENCE.md` (0.6.121 to
  0.6.125, both stamps), `CHANGELOG.md`, and for new suites `.github/workflows/ci.yml` and `.github/workflows/main-verify.yml`.
  #3025 the migration note `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md`. The record PR:
  `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CURSOR-FLOODS-2026-12-04-AND-2026-12-18-DISPOSITION.md`,
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`, this file,
  `util/ad-hoc/2026-12-19_flood5_lander.py`.
- **juniper-canopy#867** (merged c3e3c2e3): 26 files (`src/main.py`, settings, constants, `websocket_client.js`, five new tests, docs).
  **juniper-canopy#866** (the Overtoad's, landed here): `.pre-commit-config.yaml`.
- **Closed**: juniper-ml#3018 (superseded by #3020) and the 17 Cursor PRs listed above as carried (#2990 merged into a Cursor branch instead).
- **Referenced**: the flood-4 record `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`; the
  previous handoff `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-13_flood4-session24-all-27-cursor-prs-landed-rulings-s24-followups-next.md`;
  the orchestrator handoff `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-18_orchestrator-o3-landed-first-launch-and-o4-next.md`.
