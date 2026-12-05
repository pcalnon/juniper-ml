# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_build_common_brief.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-11-15 by hand for gate G5 (decision D12): line 44's WT and the home directory in lines 139 and 143 derive from Path.home() (the rewrite tool refuses the file, two of its needles standing inside string literals); as archived, WT read "<home>/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke" and both lines "<home>/Development/python/Juniper/".
"""Assemble round 34's common brief for the relaunch: the new head and "Since the freeze", then round 33's tail with
exact edits. The first launch's form of this tool, written by a fork of session 4d06bd18, is kept as
``tmp/phase16-round34/orch/pre_hand/r34_build_common_brief.py.launch1.txt`` (and round 33's builder's copied form as
``r34_build_common_brief.py.txt`` there); this form is the relaunch's, written by the fork of session 07e7105d that
drafted round 34's pre-launch pass, for the briefs rebuilt on that pass's freeze, ``1e5ac104``.

The edits to round 33's tail, each of which must match it once. The first launch's five, with their new texts carried
on: canopy's revisions, now to the commits the canopy primary was pulled to by 2026-11-12; the transcripts, twenty-four
now, with session ``4d06bd18``'s, its two forks' and its two lanes' in the primary's project directory and this
round's session's (``07e7105d``), with its fork's, in the worktree's own; the pre-banner copy round 33 kept; the
narrow reads of commands and questions, to which the relaunch adds the first launch's two Agent calls and its lanes'
last records and models, and this round's session's two AskUserQuestion calls, its quoted phrases' records, its
plain-string records' kinds and its Bash commands up to the freeze; and the lanes' scratch under
``tmp/phase16-round34/``. The relaunch's own: what
``origin/main`` held and who fetched it; ``:8211`` among the ports ``ss`` may be read for; the twelve repositories whose
reflogs are read; the PRs named for GitHub's GETs, and how a message or a body is printed; three new bullets (the
pre-launch pass's sources and the round's tools, the first launch's directory, and ``origin/main``'s objects); and, in
the Rules, that no lane directory exists yet, and that a commit message or a PR body may end in trailers.

Round 33's tail carries its "## Since the freeze" section between "## Sources you may read" and "## Rules"; this
round's replaces it. The placeholders ``@@LAUNCH@@`` (once), ``@@OPEN_PRS@@`` (once) and ``@@SFX@@`` (the suffix of the
facts read the brief cites, ``SFX_TIMES`` times) are filled at the build, the open PRs' line from
``orch/r34_open_prs.txt``. It refuses to overwrite the brief unless ``--replace`` is given, so that a brief built
before the launch is rebuilt only on purpose. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_build_common_brief.py <root> "<HH:MMZ on YYYY-MM-DD>" <facts suffix> [--replace]
"""

import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
LAUNCH = sys.argv[2]
SFX = sys.argv[3]
REPLACE = "--replace" in sys.argv[4:]
ORCH = ROOT / "tmp/phase16-round34/orch"
D = ROOT / "reports/e2e-canopy-2026-09-02/drafts"
R33 = D / ("lane16PR" + "33_common_brief.md")
OUT = D / ("lane16PR" + "34_common_brief.md")
SFX_TIMES = 9
WT = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
PRIMARY_PROJECT = "~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/"
WT_PROJECT = "~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/"
R34 = "tmp/phase16-round" + "34"
text = R33.read_text(encoding="utf-8")
tail = text[text.index("## Sources you may read") :]
EDITS = [
    (
        "  working-tree file. `origin/main` held `main`'s head at this round's launch.\n",
        "  working-tree file. `origin/main` held `main`'s head at this round's relaunch: the orchestrator fetched it right\n"
        "  before, and you fetch nothing.\n",
    ),
    (
        "    `origin/main` from 00:58:59Z to 03:15:33Z) and `63a2f3d7` (canopy `main` since 01:21:24Z, canopy#802, the\n"
        "    primary's `origin/main` since 03:15:33Z, and its head since 08:33:07Z), all held locally;\n",
        "    `origin/main` from 00:58:59Z to 03:15:33Z), `63a2f3d7` (canopy `main` from 01:21:24Z to 2026-11-09 10:21:36Z,\n"
        "    canopy#802, the primary's `origin/main` from 03:15:33Z and its head from 08:33:07Z, each to 2026-11-09 10:37:12Z),\n"
        "    `b4b01904` (canopy `main` from 10:21:36Z to 14:59:18Z, canopy#806, the primary's `origin/main` from 10:37:12Z to\n"
        "    15:00:07Z, and its head from 10:37:12Z to 21:57:01Z), `d2cc7cd1` (canopy `main` from 14:59:18Z to 15:29:00Z,\n"
        "    canopy#807, and the primary's `origin/main` from 15:00:07Z to 15:30:56Z), `609a26a3` (canopy `main` from\n"
        "    15:29:00Z, canopy#808, and the primary's `origin/main` from 15:30:56Z to 21:57:00Z), `7e777a13` (the primary's\n"
        "    head from 21:57:01Z to 2026-11-10 11:56:40Z), `0b657c6b` (its head from 11:56:40Z to 20:43:43Z), `3f4b3f22` (its\n"
        "    head from 20:43:43Z to 2026-11-12 02:00:50Z), `0d7c393f` (its `origin/main` from 00:43:38Z to 08:01:20Z, and its\n"
        "    head from 02:00:50Z to 08:06:12Z), `51426d9c` (its `origin/main` from 08:01:20Z to 08:37:42Z, and its head from\n"
        "    08:06:12Z to 11:28:41Z), `ee265fde` (canopy `main` from 08:24:26Z to 2026-11-13 00:34:12Z, canopy#815, the\n"
        "    primary's `origin/main` from 08:37:42Z to 2026-11-13 00:34:27Z, and its head since 11:28:41Z), `b9417b2f` (canopy\n"
        "    `main` from 2026-11-13 00:34:12Z to 01:02:06Z, canopy#816, and the primary's `origin/main` from 00:34:27Z to\n"
        "    01:05:34Z) and `55ac2168` (canopy `main` since 01:02:06Z, canopy#817, and the primary's `origin/main` since\n"
        "    01:05:34Z), all held locally;\n",
    ),
    (
        "- **The process table, read-only and narrowly:** `ss -ltnpH` for the ports below, `ps -o pid=,ppid=,lstart= -p <pid>`,\n",
        "- **The process table, read-only and narrowly:** `ss -ltnpH` for the ports below and for `:8211`, the recurrence\n"
        "  port, `ps -o pid=,ppid=,lstart= -p <pid>`,\n",
    ),
    (
        "- **The stopping session's notice, and seventeen transcripts' times and prompts.** Of the round-20 session's\n",
        "- **The stopping session's notice, and twenty-four transcripts' times and prompts.** Of the round-20 session's\n",
    ),
    (
        "  `80aca1e5-01a1-4887-8295-a053da107ff1.jsonl`, `4f56e8ee-e610-42c5-a025-e22198059e08.jsonl` and\n"
        "  `07876821-8668-4d69-8aaa-444ffd082500.jsonl` (all now in\n"
        "  `" + PRIMARY_PROJECT + "`), and this round's session's,\n"
        "  `" + WT_PROJECT + "6290230e-773d-4556-9e85-5789e2958b57.jsonl`,\n"
        "  with its fork's, `…/6290230e-773d-4556-9e85-5789e2958b57/subagents/agent-a17fe384ca4538082.jsonl`, read only their\n",
        "  `80aca1e5-01a1-4887-8295-a053da107ff1.jsonl`, `4f56e8ee-e610-42c5-a025-e22198059e08.jsonl`,\n"
        "  `07876821-8668-4d69-8aaa-444ffd082500.jsonl`, `6290230e-773d-4556-9e85-5789e2958b57.jsonl`, with its fork's,\n"
        "  `…/6290230e-773d-4556-9e85-5789e2958b57/subagents/agent-a17fe384ca4538082.jsonl`, and\n"
        "  `4d06bd18-73ce-4aff-8a7b-01d7ba62b3a8.jsonl`, the transcript of the session that wrote round 33's pass and made\n"
        "  round 34's first launch, with its two forks',\n"
        "  `…/4d06bd18-73ce-4aff-8a7b-01d7ba62b3a8/subagents/agent-af5831fbbfc447512.jsonl` and\n"
        "  `…/subagents/agent-a06ced760baed73f4.jsonl`, and its two lanes', `…/subagents/agent-a352c748a8f85a914.jsonl` and\n"
        "  `…/subagents/agent-a608d4cd0cfe20ac9.jsonl` (all now in\n"
        "  `" + PRIMARY_PROJECT + "`), and this round's session's,\n"
        "  `" + WT_PROJECT + "07e7105d-dd51-48d8-b29f-17aee98863a8.jsonl`,\n"
        "  with its fork's, `…/07e7105d-dd51-48d8-b29f-17aee98863a8/subagents/agent-a0542deeb703fd9ea.jsonl`, read only their\n",
    ),
    (
        "  `tmp/phase16-round32/orch/r32rp_before_banner.md` (\"Since the freeze\"). Of session `4f56e8ee`'s transcript and its\n"
        "  fork's, `…/4f56e8ee-e610-42c5-a025-e22198059e08/subagents/agent-adccee59442f947f3.jsonl`, you may also print, by a\n"
        "  script of your own, the `name` and the `command` input of each `tool_use` part at the lines round 32's record and\n"
        "  the archive record's Round 31 section cite for the run classes (525, 988, 1249, 1340, 1453, 1690, 1712, 1786 and\n"
        "  1803 of the first; 153, 375, 403 and 411 of the fork's), and nothing else.\n",
        "  `tmp/phase16-round32/orch/r32rp_before_banner.md`, and the one round 33 kept,\n"
        "  `tmp/phase16-round33/orch/r33rp_before_banner.md` (\"Since the freeze\"). Of session `4f56e8ee`'s transcript and its\n"
        "  fork's, `…/4f56e8ee-e610-42c5-a025-e22198059e08/subagents/agent-adccee59442f947f3.jsonl`, you may also print, by a\n"
        "  script of your own, the `name` and the `command` input of each `tool_use` part at the lines round 32's record and\n"
        "  the archive record's Round 31 section cite for the run classes (525, 988, 1249, 1340, 1453, 1690, 1712, 1786 and\n"
        "  1803 of the first; 153, 375, 403 and 411 of the fork's) and at line 1456 of the first, which round 33's record\n"
        "  cites, and nothing else. Of session `6290230e`'s transcript you may print the same, with the `file_path` input of\n"
        "  an Edit or Write call, at the lines round 33's record and `tmp/phase16-round33/orch/r33_findings_rederived.md`\n"
        "  cite (1195 to 1201, 1421, 1439, 1481, 1506, 1608, 1625, 1631, 1649, 1673, 1696, 1755, 1778, 1883, 1901, 1907,\n"
        "  1932, 1936 and 3142), and nothing else; of session `af588a27`'s,\n"
        "  `" + PRIMARY_PROJECT + "af588a27-c09e-40b6-9479-8233f10f712b.jsonl`,\n"
        "  only its records' `type` and `timestamp` keys at its lines 5094 to 5110. Of session `4d06bd18`'s transcript, you\n"
        "  may print its AskUserQuestion call at line 418 (the owner's question on O13's list scope, with its options) by\n"
        "  `" + R34 + "/o/r34_ask_options.py`; of it and its first fork's, by a script of your own, the line, the\n"
        "  `timestamp` and the `command` input of each `tool_use` part that runs a Bash command, up to the record of round\n"
        "  33's freeze's commit (2026-11-09 15:19:43Z); of its two Agent calls at lines 2220 and 2222, which launched the\n"
        "  first launch's lanes, the `timestamp`, the `subagent_type`, the `description` and the prompt's length, never its\n"
        "  text; and of each of those two lanes' transcripts, its line count, the `model` of its assistant records, and its\n"
        "  last record's `type`, `timestamp` and, where that record is an API error message, its text; and nothing else. Of\n"
        "  this round's session's transcript, you may print its AskUserQuestion calls at lines 397 and 1245 (the owner's\n"
        "  three questions of 2026-11-12 00:36:37Z, on #2360's order, O13's list and round 34, and the one of 08:06:27Z, on\n"
        "  gate G-TMP, each with its options) by the same tool, their answers being in the ask sweeps' kept outputs; for a\n"
        "  phrase the artifact quotes from it, the line, type, timestamp and origin of each record that holds the phrase, by\n"
        "  `" + R34 + "/o/r34_phrase_records.py`, which prints none of a record's text; of each of its plain-string\n"
        "  `user` records, its `origin` kind, its opening marker and where the session stood (the last part of its `cwd`, and\n"
        "  its `gitBranch`), by `" + R34 + "/orch/fork_relaunch/rl_record_kind.py`,\n"
        "  which prints no text either; and of it and its fork's, by a script of your own, the line, the `timestamp` and the\n"
        "  `command` input of each `tool_use` part that runs a Bash command, up to the record of the freeze's commit\n"
        "  (2026-11-13 00:20:12Z); and nothing else, and no prompt text.\n",
    ),
    (
        "- **The primaries' reflogs**, for O13's pulls and the record's fetches: `.git/logs/HEAD` and\n"
        "  `.git/logs/refs/remotes/origin/main` of each repository directly under `" + str(Path.home()) + "/Development/python/Juniper/`,\n"
        "  read as files by a script that prints only each entry's old and new sha, its time and its message's first\n"
        "  words; for this, run no git in them.\n",
        "- **The primaries' reflogs**, for O13's pulls and the records' fetches: `.git/logs/HEAD` and\n"
        "  `.git/logs/refs/remotes/origin/main` of each repository directly under `" + str(Path.home()) + "/Development/python/Juniper/`,\n"
        "  twelve since juniper-harcot was cloned there on 2026-11-10 (`" + R34 + "/o/r34_head_reflogs.py` names\n"
        "  them), read as files by a script that prints only each entry's old and new sha, its time and its message's first\n"
        "  words; for this, run no git in them. juniper-harcot is a private repository: print nothing of it but those.\n",
    ),
    (
        "- **GitHub, read-only:** `gh pr view` and `gh api` GETs. Create, comment on and edit nothing, and run no GraphQL\n"
        "  mutation.\n",
        "- **GitHub, read-only:** `gh pr view`, `gh pr list` and `gh api` GETs, among them of juniper-ml#2360, #2543, #2546,\n"
        "  #2547, #2549 to #2551, #2553 and #2554 and of the siblings' PRs and commits the artifact names. Create, comment on\n"
        "  and edit nothing, and run no GraphQL mutation. Read a PR's auto-merge request, a commit's author, committer or\n"
        "  message, a PR's body and a timeline's actors only through a `--jq` that prints no email address: a squash commit's\n"
        "  message and many PR bodies end in attribution trailers. The account has 5,000 REST calls an hour, shared by every\n"
        "  session on it: page no more than you need.\n",
    ),
    (
        "  `hooks.SessionStart` of `~/.claude/settings.json`.\n",
        "  `hooks.SessionStart` of `~/.claude/settings.json`.\n"
        "- **Round 34's pre-launch pass's sources and this round's tools**, read-only, in\n"
        "  `" + WT + "/" + R34 + "/`:\n"
        "  `orch/fork_pre/`, `orch/pass_facts/`, the `orch/r34_pre_*` files, `orch/pass_r34_pre_template.py.txt`,\n"
        "  `orch/tree_36ef/`, `orch/pr2360_probe/`, `orch/pre_hand/`, `orch/r34_facts_*_stdout.txt`, the kept copy of the\n"
        "  relaunch handoff, the first launch's kept outputs and this brief's own files in `orch/`, `replay_pre/` with the two\n"
        "  replay outputs beside it, `blobs/`, and the tools in `o/` (The artifact, above, says what each holds). Four of\n"
        "  these files end in attribution trailers that hold an email address: `orch/r34_pre_freeze_msg.txt`,\n"
        "  `orch/r34_pre_banner_commit_body.txt`, `orch/pr2360_probe/wobbly_tmp_pr2360/commit_body_1.txt` and\n"
        "  `orch/fork_pre/main_187e3258_message.txt`, the last in thirteen lines. Read each only through a filter that drops\n"
        "  every line holding `@`. Run no tool of `o/` in the worktree: the build tool writes the pass and its kept texts,\n"
        "  the builder check its kept spec, the banner tool its kept outputs, and the gate script restores four tracked files\n"
        "  from `4963cb52`, rewrites them and stages them. Copy what you run, with its inputs at the same relative paths,\n"
        "  into a scratch root, and run it there.\n"
        "- **Round 34's first launch**, `" + R34 + "/launch1_ratelimited/`: its two lanes' scratch (`lane16PR34A/`,\n"
        "  `lane16PR34B/`), its three briefs as sent (`briefs/`) and its common brief's three sources (`brief_sources/`).\n"
        "  Read ONLY names, counts, sizes and times (`ls`, `stat`, `find … | wc -l`) and `sha256sum`; open no file there.\n"
        "  Those lanes reported nothing, and their work is not yours to read: this round's review is your own.\n"
        "- **`origin/main`'s objects**, with `git show origin/main:<path>`, `git ls-tree origin/main -- <path>`, and `git log`\n"
        "  and `git diff` on its commits: the relaunch handoff with its banner; `main`'s R-OBS handoff,\n"
        "  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-12_r-obs-sc-2-follow-ups-four-ruled-four-open.md`, for\n"
        "  the two statements the artifact takes from it; gate G-TMP's checker and baseline,\n"
        "  `util/tmp_path_literal_check.py` and `conf/tmp_path_literal_baseline.json`; the convention doc,\n"
        "  `notes/JUNIPER_2026-10-26_JUNIPER-ECOSYSTEM_REPO-TMP-DIRECTORY-CONVENTION.md`; `AGENTS.md`, `CHANGELOG.md`,\n"
        "  `docs/REFERENCE.md` and `.github/workflows/ci.yml` where the artifact cites them; the launcher's tests and helper\n"
        "  that #2360's last commit touched; and the three scripts the artifact gives by blob, `util/isolated_stack.bash`,\n"
        "  `util/reap_pytest_orphans.bash` and the leg launcher, `util/ad-hoc/2026-09-04_canopy_verify_instance.bash`. Read\n"
        "  `main` at an earlier commit the artifact names (`187e3258`, `15b5d9bb`, `348777f4`, `fd6102c3`, `c85c960c`) the\n"
        "  same way, and print a commit's message only without its lines that hold `@`. To run `main`'s checker, copy it and\n"
        "  its baseline into your scratch and give it a scratch tree: never run it, or its `--update-baseline`, in the\n"
        "  worktree.\n",
    ),
    (
        "  (create it). It is this worktree's gitignored `tmp/`. **Write nothing under `/tmp`**, not even a scratch file: the\n"
        "  owner forbade it on 2026-10-26.\n",
        "  (create it; none exists, the first launch's having been moved away). It is this worktree's gitignored `tmp/`.\n"
        "  **Write nothing under `/tmp`**, not even a scratch file: the owner forbade it on 2026-10-26.\n",
    ),
    (
        "    \"an email address\" and give the file. Commit objects carry one in their author lines, so do not print commit\n"
        "    headers. Never run `env`, `printenv` or `set` unfiltered.\n",
        "    \"an email address\" and give the file. Commit objects carry one in their author lines, so do not print commit\n"
        "    headers, and a commit message or a PR body may end in attribution trailers that hold one: print one only without\n"
        "    its lines that hold `@`. Never run `env`, `printenv` or `set` unfiltered.\n",
    ),
    ("tmp/phase16-round" + "33/<your lane>/", "tmp/phase16-round" + "34/<your lane>/"),
]
for old, new in EDITS:
    if tail.count(old) != 1:
        sys.exit(f"edit does not match once: {old[:60]!r} ({tail.count(old)})")
    tail = tail.replace(old, new)
cut, rest = tail.index("## Since the freeze"), tail.index("## Rules")
since = (ORCH / "r34_common_since.md").read_text(encoding="utf-8")
prs = (ORCH / "r34_open_prs.txt").read_text(encoding="utf-8").strip()
for mark, value, times in (("@@LAUNCH@@", LAUNCH, 1), ("@@OPEN_PRS@@", prs, 1)):
    if since.count(mark) != times:
        sys.exit(f"the placeholder {mark} does not occur {times} time(s)")
    since = since.replace(mark, value)
if since.count("@@SFX@@") != SFX_TIMES:
    sys.exit(f"the placeholder @@SFX@@ occurs {since.count('@@SFX@@')} times, not {SFX_TIMES}")
since = since.replace("@@SFX@@", SFX)
if not since.endswith("\n\n"):
    sys.exit("this round's 'Since the freeze' must end with a blank line")
tail = tail[:cut] + since + tail[rest:]
out = (ORCH / "r34_common_head.md").read_text(encoding="utf-8") + "\n" + tail
if "@@" in out:
    sys.exit("a placeholder is left in the brief")
if out.count("\n## Rules\n") != 1:
    sys.exit("the '## Rules' heading does not stand on its own line once")
if OUT.exists() and not REPLACE:
    sys.exit(f"refusing to overwrite {OUT} (give --replace to rebuild it)")
OUT.write_text(out, encoding="utf-8")
print("wrote", OUT, len(OUT.read_text(encoding="utf-8").splitlines()), "lines")
