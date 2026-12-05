<!-- markdownlint-disable -->

# Phase 16 (the port) ledger validation, round 8 — validator reports (verbatim)

Two lanes reviewed the frozen local commit 33d3605e (juniper-ml worktree distributed-giggling-clarke, branch docs/canopy-e2e-phase16), round 7's pass and what came with it: the 29 substitutions of util/ad-hoc/2026-10-26_phase16_ledger_round7_corrections.py, among them the reaper rule's end on protection, O13's options, item 29's canopy removal by worktree removal alone and the legs' guard files, the data venv's reach and h1021's note; the orchestrator's four gate helpers, archived; round 7's 20 archived probes, six edited by the CodeQL fixer; and what had happened since the freeze: the owner's 2026-10-26 directive that no file be written under /tmp, and the guard pid files written at 19:26:55Z. Briefs: reports/e2e-canopy-2026-09-02/drafts/lane16PR8_common_brief.md and lane16PR8{A,B}_phase16_port_brief.md.

## Lane 16P-R8A — replay and re-derivation of round 7's pass, records, probes and gate helpers

*agent `a29e42055344c174a` · round 1 · last-assistant-text (not resumed) · 24356 chars*

VERDICT: SOUND-WITH-FIXES

Round 7's pass replays byte for byte, and its `--check` and docstring are accurate. Every figure, quote and source line I re-derived holds. That covers round 7's 20 probes, the four gate helpers, the archive run (20 / 0 / 256 of 276; 254 / 2), the table shapes and the triage (86 / 64 / 1 / 2 / 19, 5 open P1, 14 open P2). Round 7's ruling on `/usr/lib/tmpfiles.d/tmp.conf` is right: the file has read `q /tmp 1777 root root 10d` since it was installed on 2026-09-07.

There are three MAJORs:
- **MAJOR 1** is round 7's own. Its reaper rule ends once the five servers up today are guarded, and protects nothing that item 35 will start.
- **MAJORs 2 and 3** come from the owner's post-freeze `/tmp` directive and the guards written at 19:26:55Z. They overtake the rule's end condition, item 29's legs and trio bullets, O13, and the next-round recipe.

There are also two MINORs and four NITs.

**Names used** (line numbers at `33d3605e`, cited code at `f694a450`, unchanged on the branch):
- **ledger**: `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
- **h1025**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
- **parent**: `…/HANDOFF_2026-10-03_canopy-consolidated.md`
- **r6h**: `…/HANDOFF_2026-10-25_canopy-phase16-round6-next.md`
- **PR draft**: `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`
- **pass**: `util/ad-hoc/2026-10-26_phase16_ledger_round7_corrections.py`
- **reaper**: `util/reap_pytest_orphans.bash`
- **stack**: `util/isolated_stack.bash`
- **launcher**: `util/ad-hoc/2026-09-04_canopy_verify_instance.bash`
- **A1 wrapper**: `util/ad-hoc/2026-09-23_a_n2_stack.bash`

## Findings

### MAJOR 1 — The reaper rule protects only the five servers up today; item 35's own cascor would be reapable

**Claim.**
- ledger:14697-14699: "Until the cascor and each leg is stopped or guarded … run the reaper only with `--dry-run`".
- h1025:154: "**Nothing may reap until the trio's cascor and each leg is stopped or guarded.**"
- The parent's O13 (:508-509) and PR draft:19 say the same.
- Item 35 then owes "cascor training … on a cascor of its own … through a wrapper that refuses its defaults (the parent's § Context A1…)" (ledger:14719-14721, h1025:187-188).

**Evidence.**
- A1's example is the A1 wrapper (parent:224-225). It hard-sets `SCRATCH="/tmp/claude-1000/…/317c1df2-…/scratchpad"` (`:42`) and `JUNIPER_E2E_RUN_DIR="${SCRATCH}/a-n2-run"` (`:49`). It never writes under the experiment root (grep for `juniper-experiments|EXP_RUN_ROOT` finds nothing).
- The stack writes the cascor's pid file only in that run directory (`:115`, `:411-412`).
- The reaper scans only `:88`, the experiment root, and `:89`, `${JUNIPER_E2E_RUN_DIR:-${TMPDIR:-/tmp}/juniper-e2e}`. A cascor started this way is `JuniperCascor1`'s uvicorn under `systemd --user`. That makes it a `:161` candidate and an orphan (`:207-214`), with neither protection key.
- This is the trio cascor's case exactly. My probe `p02` shows that cascor (pid 2857489) as `candidate_161=True`, ppid 13362 = `systemd --user`.
- The rule's end condition has been met since 19:26:55Z. From then on a reaper run, or a service-smoke teardown, during item 35's training drive kills its cascor.
- Legs item 35 starts on dash 4.4.1 or the wheel are not guarded by anything either, because the launcher's `:113` hard-codes `JuniperCanopy1`.
- The owner's rule also forbids the A1 example's `/tmp` run directory: parent `AGENTS.md:144` says state another process must find goes "at a fixed path under the owning repo's `tmp/` or `~/.local/state/`".

**Fix.**
- **ledger:14720-14721.** Replace "so start that cascor through a wrapper that refuses its defaults (the parent's § Context A1; round 4, Lane 16P-R4B)." with:
  > "so start that cascor through a wrapper that refuses its defaults (the parent's § Context A1; round 4, Lane 16P-R4B), with `JUNIPER_E2E_RUN_DIR` a fixed directory under the experiment root, `~/.local/state/juniper-experiments/<dir>`, where the pid files it writes (`util/isolated_stack.bash:380`, `:412`, `:522`) guard it from every reaper run (`util/reap_pytest_orphans.bash:88`). A1's example, `util/ad-hoc/2026-09-23_a_n2_stack.bash`, puts its run directory in a `/tmp` scratchpad (`:42`, `:49`), which the owner forbids since 2026-10-26 and neither directory the reaper scans reaches: a cascor started there is `JuniperCascor1`'s uvicorn under `systemd --user` with no protection key, as the trio's was (round 8, Lane 16P-R8A)."
- **h1025:187-188.** Append the same condition.
- **The rule (ledger item 29, h1025:154-165, O13).** Add:
  > "Every Juniper python item 35 starts (a cascor of its own, a leg on dash 4.4.1 or the 0.9.0 wheel, a leg re-pointed at another data service) is guarded the same way before any reaper run: its pid in a file under the experiment root, as the launcher writes one when `CANOPY_VERIFY_RUN_DIR` is set there (`:53`, `:114`)."
- **Item 35's data note (ledger:14748-14749, h1025:179-180).** Replace "or point the leg at a data service of its own" with:
  > "or restart the leg against a data service of its own, with `CANOPY_VERIFY_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10` so that its new pid file is its guard, and with that data service's venv and run directory outside `/tmp`"

### MAJOR 2 — Since the freeze: the guards meet the rule's end, which overtakes item 29's legs and trio bullets, h1025's rule, O13 and PR draft:19

**Claims.**
- ledger:14688-14689: "The legs' pid files have aged out … the reaper's pid-file key no longer protects them. Before item 35 uses them … write each listener's pid to a guard file…"
- ledger:14695-14699: the trio's cascor "matches the reaper's candidate filter with neither protection key … Until the cascor and each leg is stopped or guarded (the cascor's guard is the owner's, O13), run the reaper only with `--dry-run`".
- The same in h1025:137-142, :149-153 and :154-165, parent:501-510 and PR draft:19.

**Evidence.**
- **The guard files (`p03`).** All seven exist under `~/.local/state/juniper-experiments/`, each a single digits-only line, each modified at 2026-10-26T19:26:55Z. Each holds its listener's current pid (`p02`).
- **Who the reaper would take (`p02`).** The cascor and four legs are `P1_exp_root=True`. The data service and the trio's canopy are not `:161` candidates (both launched as bare `python`, stack `:379`, `:521`). So no listener is reapable by a default run today, though five were at the freeze.
- **The launcher reads the guards correctly.** Its `down` reads the file with `cat` (`:140`), so a guard holding more than the pid would break it. The guard script writes `f"{pid}\n"`.
- **The guard script is not on any ref.** `git rev-list --all -- util/ad-hoc/2026-10-26_guard_live_e2e_servers.py` prints nothing, so any replacement text should cite the guard files, not the script as landed.

**Fix.**
- **ledger:14687-14701.** Replace from "The legs' pid files have aged out of `/tmp`," through "16P-R7A and 16P-R7B);" with:
  > "The legs' pid files aged out of `/tmp`, so the launcher's default `down` cannot stop them. Since 2026-10-26 19:26:55Z each listener's pid is in a guard file under the experiment root, `~/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.pid`, written only after its working directory (`:8052` and `:8058` the merge's verify worktree's `src/`, `:8053` and `:8059` the parent's) and interpreter matched its launch; the trio's three listeners have theirs in `e2e-trio-2026-09-22/juniper-{data,cascor,canopy}.pid`. A file there never ages and every reaper run reads it while `JUNIPER_EXP_RUN_ROOT` is unset; one under `/tmp/juniper-e2e` aged out, was read only by a run whose run directory resolved there (the reaper's `:89`), and was deleted by the trio's own `down` (`util/isolated_stack.bash:608`). Stop a leg only by that pid, with the launcher's `down` and `CANOPY_VERIFY_RUN_DIR` set to that directory. The trio's data service's venv under `/tmp/juniper-e2e` still holds no file; its restart is O13's. Before item 35 uses a leg, before stopping one, and before any run of the reaper or of its callers (the service-smoke and ui-test-author skills' teardowns, `util/ad-hoc/2026-08-10_ea_finish_cells.bash`), check that each guard's first line is still the pid `ss -ltnpH` shows for its port and that the reaper's `--dry-run` prints PROTECT for the cascor and each leg; while the trio or a leg is up, run nothing that kills by pattern (`util/kill_all_pythons.bash`, `util/juniper_worker_kill.bash`) (rounds 4 to 8, Lanes 16P-R4B, 16P-R5A, 16P-R5B, 16P-R6A, 16P-R6B, 16P-R7A, 16P-R7B and 16P-R8A);"
- **h1025:137-142.** Replace "Before item 35 uses them, or before stopping them, write each listener's pid to a guard file under the experiment root, `…/canopy-<port>.pid`: take it from `ss -ltnpH 'sport = :<port>'`, and write it only if `readlink /proc/<pid>/cwd` is" with:
  > "Since 2026-10-26 19:26:55Z each listener's pid is in a guard file under the experiment root, `~/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.pid`, written only after `readlink /proc/<pid>/cwd` was"

  Then, after the worktree map, add:
  > "Before item 35 uses a leg, or before stopping it, check that the file's first line is still the pid `ss -ltnpH 'sport = :<port>'` shows."
- **h1025:153.** Append:
  > "Since 2026-10-26 19:26:55Z guard files hold its three listeners' pids (`~/.local/state/juniper-experiments/e2e-trio-2026-09-22/juniper-{data,cascor,canopy}.pid`), and the reaper's dry run protects the cascor."
- **h1025:154-165.**
  - Heading: replace with "**Nothing may reap unless each live server's guard holds its current pid.**"
  - :160: replace "Until then run the reaper only with `--dry-run`, and none of its callers:" with "Before any run of the reaper or of its callers, check each guard against `ss -ltnpH` and that `--dry-run` prints PROTECT for the cascor and each leg. Its callers are".
  - :164: replace "The cascor's guard is the owner's (O13)" with "Guard every process item 35 starts the same way first; the trio's restart is the owner's (O13)".
- **parent:501-502.** Replace "and what to do about its files under `/tmp/juniper-e2e`, which `/tmp`'s 10-day age keeps removing. Its pid files are gone, so its cascor is reapable, like the four 2026-10-10 legs." with:
  > "and where it restarts: no file may be written under `/tmp` (the owner, 2026-10-26). Its pid files under `/tmp/juniper-e2e` aged out, which left its cascor reapable like the four 2026-10-10 legs until 2026-10-26 19:26:55Z, when guard pid files under the experiment root were written for all seven listeners."
- **parent:503-509.** Replace "only restarting the data service refills it. A guard pid file … Until the cascor and each leg is stopped or so guarded, run the reaper only with `--dry-run`, and nothing that reaps;" with:
  > "only restarting the data service restores its dependencies. A guard protects from every reaper run that leaves `JUNIPER_EXP_RUN_ROOT` unset (`util/reap_pytest_orphans.bash:88`), never ages, and holds only while its pid is the listener's: a restarted trio is guarded only if its run directory is a fixed one under the experiment root or its new pids are written there. Before any reaper run, check each guard against `ss -ltnpH`;"
- **PR draft:19.** Replace "Until the cascor and each leg is stopped or guarded by a pid file under the experiment root (the cascor's guard is the owner's, O13), the reaper runs only with `--dry-run`;" with:
  > "Since 2026-10-26 19:26:55Z a guard pid file under the experiment root, which every reaper run reads, holds each of the trio's and the legs' listeners; the reaper runs only after each guard is checked against its listener;"

### MAJOR 3 — Since the freeze: instructions still send writes to `/tmp`

**Claims.**
- **O13** (parent:506-508) offers "A file restored to `/tmp/juniper-e2e` … unless an `x /tmp/juniper-e2e` line … excludes the directory". MAJOR 2's O13 text removes both.
- **The next-round recipe.** h1025:66-72 runs each next round "as `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`'s steps 1 to 3 describe". Those steps put the lanes' scratch in the session scratchpad (r6h:28-30). They regenerate the blob listings "in your scratchpad" (r6h:39). And they run the CodeQL fixer, which stages its check in `mktemp -d` (`util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py:278`, under `$TMPDIR` or `/tmp`).
- **This worktree's removal.** h1025:127-133 removes this worktree after the merge with `git worktree remove` alone.

**Evidence.**
- This session's own scratchpad still starts with `/tmp/claude-1000/`, so "your scratchpad" can still be `/tmp`.
- Round 8's briefs already moved every lane to this worktree's gitignored `tmp/`. `git worktree remove` deletes ignored files with the worktree, which will include the round scratch.

**Fix.**
- **h1025:69.** After "written from the previous round's.", insert:
  > "Put each lane's scratch, the blob listings and the archive wrapper's `--scratch` under this worktree's gitignored `tmp/` (`tmp/phase16-round<N>/`), as round 8's briefs do, never in a session scratchpad under `/tmp` (the owner, 2026-10-26), and run the CodeQL fixer with `TMPDIR` set to that `tmp/`: it stages its check in `mktemp -d` (`:278`)."
- **h1025:127.** After "after the merge", add:
  > "and after the last round's probes are archived (its gitignored `tmp/` holds the lanes' scratch from round 8 on, and `git worktree remove` deletes it)"

### MINOR 1 — Since the freeze: the archiver's header will be false for round 8's probes

- **Claim.** The archiver (`util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py:77`) writes "Its own probe, copied from the lane's tmpfs scratch path '{rel}'".
- **Evidence.** Round 8's lanes write under this worktree's `tmp/`, which is on `/home`. `/proc/mounts` shows `/dev/sdc3 /home ext4`, not tmpfs.
- **Fix.** From round 8 on, replace "copied from the lane's tmpfs scratch path" with "copied from the lane's scratch path". Record the header change in round 8's entry in `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`, since rebuild checks reproduce that header.

### MINOR 2 — Since the freeze: "the stack's next `up` on its default run directory deletes the venv" no longer names `/tmp/juniper-e2e`

- **Claim.** h1025:171-172.
- **Evidence.** The new SessionStart hook in `~/.claude/settings.json` exports `TMPDIR` as `<repo primary>/tmp`. The stack's default run directory (`:115`) therefore no longer resolves to `/tmp/juniper-e2e` in a hooked session.
- **Fix.** Replace the sentence with:
  > "An `up` whose run directory is `/tmp/juniper-e2e` deletes the venv (`:361-363`); since 2026-10-26 a session's `TMPDIR` is its repo's `tmp/`, so the stack's default run directory (`:115`) is no longer `/tmp/juniper-e2e`."

### NITs

1. **The tag's position is given two ways.** ledger:14581 says "A6's paragraph of turing's holders and the tag above it", but :14591 says "the tag after it". In parent:310-316 the tag follows the paragraph. Write "the tag after it" at :14581.
2. **The `Q` has two sources, not one.** ledger:14586-14587 attributes the `Q` both lanes quoted to "the stack's comment's (`:356`)". Round 7's Lane B also cited the ledger's own Phase 7, `:7700` ("systemd-tmpfiles runs `Q /tmp 1777 root root 10d`"). `stat` gives the file Birth/Change 2026-09-07 17:06:50 -0500, so both quotes were wrong when written. Append: "and the ledger's Phase 7 (`:7700`): the file has read `q` since its install on 2026-09-07".
3. **The Changed lists miss the rewritten tag.** Round 7 rewrote the parent's `[VERIFIED …]` tag, but h1025:262-266 and PR draft:35 do not name it; it now sits inside hunk 8 of the parent's 17 hunks against `f694a450` (18 at `9c285e55`). Add "the `[VERIFIED]` tag after its table," before "and its `gc` note".
4. **"Every reaper run reads it" has a condition.** ledger:14566 and :14693, h1025:142 and :158 and O13 hold this only while `JUNIPER_EXP_RUN_ROOT` is unset (reaper `:88`). The only setter in the tree sets the default (`util/systemd/juniper-soak-probe.service:61`). Add "while `JUNIPER_EXP_RUN_ROOT` is unset".

## What I checked and found correct

- **The pass.**
  - I extracted `9c285e55`'s 10 files and ran the pass from the tree's root.
  - `--check` reports 29 substitutions in order (7 / 10 / 3 / 1 / 1 / 1 / 3 / 1 / 1 / 1) and leaves the blobs unchanged.
  - The real run matches all 10 of `33d3605e`'s blobs, and a second run refuses with exit 1.
  - The "Not part of this pass" list covers all 29 other paths in `git diff --name-only`.
  - Every comment names its lane, except the two record substitutions (6 and 28), which no lane raised.
- **The reaper and the seven listeners.**
  - Reaper `:88-89` (defaults), `-maxdepth 3` at `:103`, the `head -n 1` and digits test at `:100-101`, `:161`, and the orphan test at `:207-214` are as cited.
  - All seven listeners are up with the recorded pids, under `systemd --user` (13362).
  - Their working directories match the map: the trio's canopy runs from `juniper-canopy/src`.
  - Legs `:8052` and `:8053` read `:8101` with demo flag 0; `:8058` and `:8059` read `:9` with demo flag 1.
  - `kill_all_pythons.bash:4` matches all seven. `juniper_worker_kill.bash:4` (lowercase `juniper`) matches only the data service.
  - `soak_run_probe.py:329-342` is as cited. Nothing ages `~/.local/state`: `home.conf` has `Q /home 0755 - - -` with no age, and no user tmpfiles exist. `list_runs.py --prune` cannot match the guard directories.
- **The cited lines.**
  - The callers: both skills' lines and `disable-model-invocation: true`, and `ea_finish_cells.bash:52`.
  - The stack's `:86`, `:116`, `:355-363`, `:368`, `:380`, `:412`, `:522` and `:608`, and the launcher's `:53`, `:113` and `:133-155`.
  - The cleanup procedure's Step 3 (`:75`) and Phase 7 (`:308-322`).
- **The `/tmp` side.**
  - `/tmp` is mounted `rw,nosuid,nodev,…` with no `relatime` or `noatime`, so every read refreshes atime.
  - The man page says `x` excludes a directory and its contents, and that age is the newest of atime, mtime and ctime.
  - The venv holds 0 files in 4 directories, with no `bin/` and no `pyvenv.cfg`, and the data log is absent.
- **Canopy and GitHub.**
  - Canopy holds 2,307 loose objects and 16 packs, below `gc.auto`'s 6,700 and `gc.autoPackLimit`'s 50, so a fetch would start `gc --auto` but it would not collect today. Canopy has no `gc.*` or `maintenance.*` config.
  - No branch contains any of the five reflog-only commits.
  - The primary is `c25ca20c [main]`, and the verify worktrees are detached at `4f69524b` and `25c5c887`.
  - #2263's head was `docs/canopy-e2e-phase12` at `e6a463ac`, with commits `7d94577e` and `e6a463ac`. GitHub returns 422 "No commit found" for `c626e847` and `190c896c`.
- **The turing record.** The transcript has all five named entries from or to `bridge:session_011j1znxy4Jepp12tWeSU5VT` (from-name `canopy`). The 06:41:08.435Z send opens "Phase 16 status (Linux host, 2026-10-26 ~06:55Z)", and r6h:98 repeats that time.
- **Round 7's record.**
  - The tallies are 1/7/6 and 2/5/8, and all 29 findings are accounted for.
  - The archive's 16,258 and 24,916 characters equal the stripped bodies.
  - The bytes ruling holds: `q /tmp …`, line 11 of `tmp.conf`.
- **The probes.**
  - All 258 compile, and the prescreen reports 0 on round 7's 20 and on rounds 1 to 6's 238.
  - All 20 rebuild: 14 directly and 6 through the fixer's `fix_file`. Those 6 carry 9 alerts (8 `open-not-closed`, 1 `unused-import`), and each header names exactly its edits.
  - No new file holds a whole private-key marker.
  - The email/secret scan of all 39 changed paths finds no email and one secret shape. It is r6h:91's bare `` `AGE-SECRET-KEY-` `` prefix, a pre-existing known false positive with nothing after it.
- **The helpers.**
  - The cell counter's logic is the scratch form's.
  - The scanner's EMAIL, HEXISH and SECRET patterns are identical to the scratch form's after the split.
  - The by-content checker gives 254 / 2 on my fresh dry run (20 / 0 / 256, 18 listings). The two are `rebuild_prefix/…r6_a_p06…` and `…p12…`, which differ from the frozen probes only by the fixer's edits.
  - The wrapper builds the same argv as round 7's `r7_archive.py` (69 elements dry, 68 real) and the same output path, checked with all side effects stubbed.
  - Every one of the 276 `.py` files in round 7's two lane directories is archived (13 + 7) or matches a recorded exclude (250 + 6).
- **Shape.** I counted 101 tables and 599 rows in the 10 files, using both GitHub's rule and the backtick rule. The only mismatch is the pre-existing ledger:3584. The longest line the pass added is 415 characters.
- **Notes for the orchestrator.**
  - The working tree holds an untracked `HANDOFF_2026-10-26_canopy-phase16-round8-next.md`. Per h1025's own recipe, round 8 therefore owes its banner and Supersedes edits.
  - 42 of the 258 archived probes, and the pass, hold `/tmp` strings. That matters only if the in-flight G-TMP gate lands before this PR.

## Housekeeping

- **Scripts I wrote**, all in `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round8/lane16PR8A/`:
  - `p01_blob_compare.py`, `p02_listener_view.py`, `p03_guards_and_venv.py`, `p04_turing_named_msgs.py`, `p04b_turing_named_msgs_narrow.py`;
  - `p05_pr2263.py`, `p06_report_chars.py`, `p07_archive_dryrun.py`, `p08_r7_lane_census.py`, `p09_probe_ids.py`, `p10_split_batch.py`;
  - `p11_compile_prescreen.py`, `p12_rebuild_r7.py`, `p13_scanner_and_markers.py`, `p14_listing_39.py`, `p15_age_prefix_context.py`;
  - `p16_shape.py`, `p17_hunk_summary.py`, `p18_settings_two_keys.py`, `p19_wrapper_argv.py`, `p20_rebuild_prefix_vs_frozen.py`.
- **Breach of the brief: `p04` over-printed.** It printed, in this session's tool output only, the openings of unrelated transcript entries that fell in the named seconds, one of which holds an email address. The harness saved that output at `/home/pcalnon/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/ed80dc09-fc97-4932-be11-a4369b2c58e2/tool-results/bc49sjfav.txt`; it should be deleted. I repeated nothing, and `p04b` replaced it. Leave `p04` out of the archive: re-run, it prints the same.
- **Leave out of any archive** (each under `…/lane16PR8A/`):
  - `replay/`, `after/` and `before/`: copies;
  - `ext_f694/` and `ext_33d/`: extractions, including the archiver, fixer, prescreen, helpers, `list_runs.py` and the A1 wrapper;
  - `frozen_probes/` (258) and `frozen_r7/` (2): copies of archived probes;
  - `rebuild_stage/`: 6 reconstructions, which no listing recognises;
  - `triage/`;
  - the root-level `pass_r7.py`, and every root-level `*.txt`, `*.json`, `*.md` and `*.out` file.
- **Read beyond the listed sources:**
  - Round 7's `r7_archive.py` and `rederive/`, which item 4 needed. I did not read round 7's run outputs; I re-derived them by a fresh dry run.
  - `tmpfiles.d` directories, the man page, `stat`, `dpkg -S` and `dpkg.log` for `tmp.conf`.
  - `/proc/<pid>/status` and `cwd`, a `systemd --user` pattern match, and the four legs' two environment variables, printed as booleans only.
  - In canopy: `count-objects -v`, `config --get-regexp`, `branch -a --contains` and `worktree list`.
  - In juniper-ml: `git cat-file --batch`, `ls-tree`, `grep` and `rev-list --all -- <path>`.
- **Side effects.**
  - `TMPDIR` was set for every Python run, but not for the plain git, gh, ss, man, stat, find and ls commands.
  - Nothing was written under `/tmp`.
  - My walks of `/tmp/juniper-e2e` and `.venv-data` refreshed their directories' atimes, which can delay their aging by up to ten days.
- **Could not check:**
  - turing's refs and worktrees, and the name `ListAgents` shows;
  - which processes the orchestrator's dry run kept as "live parent";
  - whether a data request to `:8101` answers (no service contact);
  - the verify worktrees' HEAD reflogs;
  - user cron or systemd units that might run the reaper.
- **Refused by the shell guard:**
  - a `python3` call with a `$S` path, re-run with literal paths;
  - an awk program with `|` in a regex, replaced by `p17`.

  A `ugrep` regex error was not a guard refusal.

---

## Lane 16P-R8B — adversarial on round 7's changes: the guard rule, O13, the canopy removal and the landing

*agent `a0a2fe082b5b697e1` · round 1 · last-assistant-text (not resumed) · 28083 chars*

VERDICT: SOUND-WITH-FIXES

Round 7's pass replays byte for byte. All 29 of round 7's findings are accounted for, and the "Not taken" reason on the tmpfiles line is right. The canopy removal by `git worktree remove` alone is safe, and `main` shares no path with this branch.

The two MAJORs are not errors at the freeze. They come from facts that arrived after it:
- **The guards.** They were written at 19:26:55Z and meet the reaper rule's end condition. Four documents still say the guard step is owed.
- **The `/tmp` directive.** It withdraws two of O13's options and three instructions that would write under `/tmp`. The trio and the legs also still write there.

I also found five MINORs and seven NITs. Three of them are new errors that round 7's corrections introduced: MINORs 1, 2 and 4.

**Names used below** (line numbers at `33d3605e`):
- **ledger**: `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
- **parent**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md`
- **h1025**: `…/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
- **r6h**: `…/HANDOFF_2026-10-25_canopy-phase16-round6-next.md`
- **PR draft**: `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`
- **reaper**: `util/reap_pytest_orphans.bash`
- **stack**: `util/isolated_stack.bash`
- **launcher**: `util/ad-hoc/2026-09-04_canopy_verify_instance.bash`
- **round-7 archive**: `reports/e2e-canopy-2026-09-02/consensus/2026-10-26_validator_reports_phase16_port_round7.md`

## Findings

### MAJOR 1 — The guards written after the freeze meet the rule's end, but four documents still say the guard step is owed

**The claims**
- h1025:137-139: "Before item 35 uses them, or before stopping them, write each listener's pid to a guard file under the experiment root…".
- h1025:153: "so a run of the reaper would kill it".
- h1025:160: "Until then run the reaper only with `--dry-run`".
- h1025:164: "The cascor's guard is the owner's (O13)".
- ledger:14689-14692 (the same step) and ledger:14697-14698 ("the cascor's guard is the owner's, O13").
- parent:504-509, O13, which offers the guard as an option.
- PR draft:19.

**The evidence**
- All seven guard files exist. Probe p08 compared each first line with `ss -ltnpH` and found `guard_matches=True` for all seven:
  - the trio: 2856834, 2857489 and 2858037;
  - the legs: 2902773, 2913427, 2913613 and 2913899.
  - The legs' working directories are the documented `src/` directories.
- The guard script wrote each file only after the listener's cwd and exe matched its launch (`…/wondrous-sauteeing-horizon/util/ad-hoc/2026-10-26_guard_live_e2e_servers.py:75-97`).
- The brief's dry run then printed PROTECT for the cascor and the four legs.
- So the rule's own end condition, "stopped or guarded", is met for all five.
- What still limits a reaper run is in no document:
  - a run whose `JUNIPER_EXP_RUN_ROOT` names another root (MINOR 1);
  - a listener restarted since, whose new pid no guard names;
  - the pattern and port killers (MINOR 2).

**The fix**
- **h1025:137-139.** Replace "Before item 35 uses them, or before stopping them, write each listener's pid to a guard file under the experiment root, `~/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.pid`: take it from `ss -ltnpH 'sport = :<port>'`, and write it only if `readlink /proc/<pid>/cwd` is the leg's verify worktree's `src/`" with:
  > "On 2026-10-26 at 19:26:55Z, after Phase 16's freeze, each leg's pid was written to a guard file under the experiment root, `~/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.pid` (`:8052` 2902773, `:8053` 2913427, `:8058` 2913613, `:8059` 2913899), each only after its working directory and interpreter matched its launch. Before item 35 uses a leg, and again before stopping it, check that `ss -ltnpH 'sport = :<port>'` still shows the file's pid and that `readlink /proc/<pid>/cwd` is still the leg's verify worktree's `src/`"

  The parenthesis that names the worktrees stays as it is.
- **h1025:153.** Replace "and holds neither protection key, so a run of the reaper would kill it" with:
  > "and held neither protection key, so a run of the reaper would have killed it until its guard was written on 2026-10-26"
- **h1025:164-165.** Replace "The cascor's guard is the owner's (O13) (rounds 5 to 7, …)" with:
  > "On 2026-10-26 at 19:26:55Z, after Phase 16's freeze, guards were written for the trio too (`~/.local/state/juniper-experiments/e2e-trio-2026-09-22/juniper-{data,cascor,canopy}.pid`), and the reaper's dry run then protected the cascor and the four legs and would reap none. So the rule's end is met: run the reaper, or a caller, only once its `--dry-run` shows those five PROTECT lines, since a listener restarted since has a pid no guard names. The trio's stop or restart stays the owner's (O13) (rounds 5 to 8, …)."
- **ledger:14689-14692.** Make the same change in the ledger's words.
- **ledger:14697-14699.** Replace "Until the cascor and each leg is stopped or guarded (the cascor's guard is the owner's, O13), run the reaper only with `--dry-run`, and none of its callers" with:
  > "Until the cascor and each leg was stopped or guarded, the rule was to run the reaper only with `--dry-run`, and none of its callers; since 2026-10-26 at 19:26:55Z each is guarded (the trio under `…/e2e-trio-2026-09-22/`), so run the reaper, or a caller, only once its `--dry-run` shows the cascor and the four legs PROTECTED"
- **PR draft:19.** Replace everything from "Until the cascor and each leg" to the end of the bullet with:
  > "Since 2026-10-26 the cascor and each leg has a guard pid file under the experiment root; the reaper runs only once its `--dry-run` shows all five protected, nothing that kills by pattern or by port runs while the trio or a leg is up, and the trio's stop or restart is the owner's (O13). The trio and the legs still write their logs under `/tmp`, which the owner's directive of 2026-10-26 forbids."
- **h1025's verification block.** Add:

  ```
  head -qn1 ~/.local/state/juniper-experiments/e2e-trio-2026-09-22/*.pid ~/.local/state/juniper-experiments/e2e-legs-2026-10-10/*.pid   # 7 pids, each its port's listener
  ```
- **O13.** Rewrite it as in MAJOR 2.
- **The guard script.** Cite it by path only if it lands with this PR. It is not in this branch and not on `main`. It prescreens clean and holds no home-directory literal.

### MAJOR 2 — The directive withdraws O13's two `/tmp` options and three instructions that write under `/tmp`; the trio and the legs still write there

**The claims**
- **O13** (parent:506-508): "A file restored to `/tmp/juniper-e2e` protects only a run whose run directory resolves there (`:89`), and ages out … unless an `x /tmp/juniper-e2e` line … excludes the directory."
- **The next-round recipe.** h1025:67-69 sends each later round to r6h's steps 1 to 3. Those put the lanes' files and the blob listings in "your scratchpad" (r6h:28-30, :39), which r6h:129 calls tmpfs.
- **Item 35's cascor.** ledger:14720-14721 and h1025:187-188 say "start that cascor through a wrapper that refuses its defaults (the parent's § Context A1…)". A1's example is `util/ad-hoc/2026-09-23_a_n2_stack.bash` (parent:224-225).
- **Item 35's new legs and venvs** (ledger:14745-14749; h1025:176-180): no run directory is named for them.

**The evidence**
- **A1's example wrapper writes under `/tmp`.** It sets `SCRATCH="/tmp/claude-1000/…/scratchpad"` (`:42`) and `JUNIPER_E2E_RUN_DIR="${SCRATCH}/a-n2-run"` (`:49`). Its venv, logs and pid files therefore go under `/tmp`, outside both of the reaper's roots.
- **The defaults point at `/tmp`.** The launcher (`:53`) and the stack (`:115`) default their run directory to `${TMPDIR:-/tmp}/juniper-e2e`.
- **The trio and the legs still write there.** Measured on 2026-10-26, about 20:07Z:
  - `/tmp/juniper-e2e/logs/juniper-cascor.log` is 505,103,275 bytes and `juniper-canopy.log` is 10,303,284. Both were modified at 15:06-15:07 CDT (stack `:117`, `:411`, `:521`).
  - The legs' logs `canopy-8052.log` and `canopy-8053.log` (16.4 MB each) changed in the same minutes. `canopy-8058.log` changed at 14:32 and `canopy-8059.log` at 14:17 (launcher `:64`, `:113`).
  - The data service's cwd is `/tmp/juniper-e2e` (p08).
- **No option in O13 ends those writes.** A guard, an `x` line or a restored file leaves the logs growing. Only a stop, or a restart with the run directory outside `/tmp`, ends them.
- **No new session's reaper reads `/tmp/juniper-e2e`.** Since 2026-10-26 the SessionStart hook sets each session's `TMPDIR` to its repository's primary `tmp/` (p07). Restoring a file there would protect nothing, besides being forbidden.

**The fix**
- **parent:500-510.** Replace O13 from "O13 who may stop the trio" through "(rounds 5 to 7 of Phase 16's review)." with:
  > "O13 who may stop or restart the trio, and who pulls primaries under the freeze. Its files under `/tmp/juniper-e2e` aged out at `/tmp`'s 10 days: its pid files, and its data service's venv, which holds no file, so a third-party module the service has not yet imported cannot load, nor can anything that re-runs its interpreter, and only a restart gives it a venv again. It still writes there (its data service runs in that directory, and its cascor's and canopy's logs grow in `logs/`, the cascor's to 505 MB by 2026-10-26), as the four legs do (`canopy-<port>.log`), and the owner's directive of 2026-10-26 forbids any file under `/tmp`, so neither restoring a pid file there nor an `x /tmp/juniper-e2e` line is an option. Since 2026-10-26 at 19:26:55Z (after Phase 16's freeze) guard pid files under the experiment root, `~/.local/state/juniper-experiments/e2e-trio-2026-09-22/juniper-{data,cascor,canopy}.pid`, protect the cascor from every reaper run whose `JUNIPER_EXP_RUN_ROOT` is unset or names that root (`util/reap_pytest_orphans.bash:88`); the four legs have theirs under `…/e2e-legs-2026-10-10/`. A trio restarted with its run directory outside `/tmp` is guarded by that reaper only if the directory is under the experiment root or a guard is written there. Run the reaper only once its `--dry-run` shows the cascor and the four legs protected; while the trio or a leg is up, run nothing that kills by pattern or by port (`util/kill_all_pythons.bash`, `util/juniper_worker_kill.bash`, `util/isolated_stack.bash --down` on its default ports, `util/ad-hoc/e2e_f037_ab_premerge_leg.bash down`) (rounds 5 to 8 of Phase 16's review)."
- **ledger:14720-14721 and h1025:187-188.** Replace "start that cascor through a wrapper that refuses its defaults (the parent's § Context A1; round 4, Lane 16P-R4B)" with:
  > "start that cascor through a wrapper that refuses the stack's default ports and sets `JUNIPER_E2E_RUN_DIR` under the experiment root, never under `/tmp` (the parent's § Context A1, whose example `util/ad-hoc/2026-09-23_a_n2_stack.bash` sets it under a `/tmp` scratchpad, `:42`, `:49`, so not as it stands; rounds 4 and 8, Lanes 16P-R4B and 16P-R8B)"
- **h1025's Legs bullet (after "check `ss -ltnH`") and ledger item 29's legs sentence.** Append:
  > "Since the owner's directive of 2026-10-26 the legs' writes under `/tmp` (their logs, `/tmp/juniper-e2e/canopy-<port>.log`, the launcher's `:64`, `:113`) owe an end too: restart a leg from its worktree with `CANOPY_VERIFY_RUN_DIR` under the experiment root before item 35 uses it, or stop it once its drives are done (round 8, Lane 16P-R8B)."
- **The recipe and item 35's Environments.** The replacement texts are in MINOR 5 and MINOR 4.

### MINOR 1 — "Every reaper run reads it" is false when `JUNIPER_EXP_RUN_ROOT` points elsewhere

**The claims**
- h1025:158: "every reaper run reads it, whatever `TMPDIR` is".
- ledger:14693: "every reaper run reads it".
- parent:505: "protects the cascor from every reaper run".
- ledger:14566, round 7's record: "which every reaper run reads".

**The evidence**
- reaper `:88` sets `EXP_RUN_ROOT="${JUNIPER_EXP_RUN_ROOT:-${HOME:-}/.local/state/juniper-experiments}"`, and `:95` scans only that root and `E2E_RUN_DIR`.
- The variable is meant to be overridden: `util/experiment_stack.bash:192`, `util/experiments/run_suite.py:93`, `docs/REFERENCE.md:1088`.
- The guard script writes under it when it is set (`:71`), and so does `util/soak_run_probe.py:814`.
- A reaper run with it set to another root, or with `HOME` unset, reads no guard.
- It is not set in the settings' `env` today (p07).

**The fix**
- h1025:158 and ledger:14693: replace "every reaper run reads it" with "every reaper run whose `JUNIPER_EXP_RUN_ROOT` is unset or names that root reads it".
- parent:505: replace "from every reaper run" with the same qualification (it is already in MAJOR 2's O13).
- Note round 7's record phrase in round 8's record rather than editing it.

### MINOR 2 — "Which no guard stops" names two pattern killers and no port killer

**The claims**
- h1025:162-164: "run nothing that kills by pattern, which no guard stops: `util/kill_all_pythons.bash` … and `util/juniper_worker_kill.bash`".
- ledger:14699-14701.

**The evidence**
- **The stack's `--down`.** It stops processes by port: `stop_port` (`:531-542`) is called at `:599-602` with the defaults 8051, 8211, 8202 and 8101. It then removes `${RUN_DIR}/*.pid` (`:608`).
- **The f037 leg script's `down`.** It runs `fuser -k "${PORT}/tcp"` (`:84`), with `PORT` defaulting to 8052 (`:27`). That is the merge's service leg, pid 2902773.
- **Neither reads a pid file, so no guard stops either.** A1 warns of the first, but only for the trio.

**The fix.** In h1025:162-164 and ledger:14699-14701, write:
> "run nothing that kills by pattern or by port, which no guard stops: `util/kill_all_pythons.bash` (the two skills' last resort), `util/juniper_worker_kill.bash`, `util/isolated_stack.bash --down` on its default ports (`:599-602`) and `util/ad-hoc/e2e_f037_ab_premerge_leg.bash down` (`fuser -k` on `:8052` by default, `:27`, `:84`)"

### MINOR 3 — A9 still sends canopy removals through canopy's cleanup procedure, which fetches in canopy (Lane 16P-R7B's MAJOR 2, outside item 29)

**The claim**
- parent:353-354: "Each repo's `notes/WORKTREE_CLEANUP_PROCEDURE_V2.md` … Eligible now: canopy `…control--main--20260923-1423--3a6dea95` (detached)."
- O2 (parent:494-495) says the holds are "urgent before any cleanup or `gc`".

**The evidence.** Canopy's `notes/WORKTREE_CLEANUP_PROCEDURE_V2.md` at `afed03f0`:
- Step 2 runs `git push origin "$OLD_BRANCH"` (`:58`).
- Step 3 runs `git fetch origin` (`:70`).
- Step 4 runs `git worktree add … -b "$NEW_BRANCH" origin/main` (`:78`).
- Step 8b checks out and pulls a non-`main` parent in the canopy primary (`:131-133`).
- Step 10 deletes the branch (`:186-195`).

A fetch spawns `git maintenance run --auto --quiet --detach` (p01's trace).

This is less severe than Lane 16P-R7B's MAJOR 2:
- canopy's procedure has no Phase 7;
- a fetch today would not start a gc, since canopy holds 2,307 loose objects and 16 packs (`count-objects -v`);
- the held worktrees wait on O2 anyway.

**The fix.** Replace parent:353-354 with:
> "**A9 (cleanup, gated on A6).** juniper-ml worktrees per `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`; canopy worktrees by `git -C /home/pcalnon/Development/python/Juniper/juniper-canopy worktree remove <path>` alone, never through canopy's `notes/WORKTREE_CLEANUP_PROCEDURE_V2.md`, whose Step 2 pushes the branch, Step 3 fetches (a fetch can start `git gc --auto` while canopy's five reflog-only commits have no hold, O2), Step 4 adds a canopy worktree and branch, and Step 8b pulls a non-`main` parent into the canopy primary, the trio canopy's source (O13) (round 8 of Phase 16's review). Eligible now: canopy `…control--main--20260923-1423--3a6dea95` (detached; its HEAD reflog is one entry, `3a6dea95`, on canopy `main`)."

### MINOR 4 — Item 35's check before a drive proves too little and can write to the trio (introduced by round 7)

**The claim** (ledger:14746-14749; h1025:178-180): "check that a dataset request answers, or point the leg at a data service of its own".

**The evidence**
- **One answer proves only what it loaded.** What can still load is decided module by module (h1025:169-171), so a request that answers proves only the modules it imported.
- **A dataset request can write to the trio.** One that creates a dataset is written into the trio's store under `/tmp/juniper-e2e/data`:
  - the service's cwd is `/tmp/juniper-e2e` (stack `:378`);
  - its `--down` removes `${RUN_DIR}/data` as that run's data (`:604`, `:607`; `docs/REFERENCE.md:1644`);
  - the parent's A4 forbids a leg that write (parent:274-275: "must not write them").
- **"Point the leg" means a new leg.** A running leg's data URL is fixed at launch (launcher `:78`), so none of the four can be re-pointed.

**The fix.** Replace the sentence in both places with:
> "Start every new leg or service with its run directory under the experiment root (`CANOPY_VERIFY_RUN_DIR`, `JUNIPER_E2E_RUN_DIR`), never under `/tmp` (the owner's directive, 2026-10-26). The service-mode legs `:8052` and `:8053` read the trio's data service, whose venv has aged out (item 29): fix before each run whether the drive needs juniper-data. If it does, run it on legs started for it from the same worktrees against a data service of their own (a running leg's data URL is fixed at launch, `util/ad-hoc/2026-09-04_canopy_verify_instance.bash:78`). On `:8052` or `:8053`, first make each request the drive will make, and none that creates a dataset: a request that answers proves only the modules it loaded, and a created dataset is written into the trio's store under `/tmp/juniper-e2e/data` (`util/isolated_stack.bash:378`, `:604-607`), a write the parent's § Context A4 forbids a leg (rounds 7 and 8, Lanes 16P-R7B and 16P-R8B)."

### MINOR 5 — Lane 16P-R7B's MINOR 5 was taken in part

**What it asked.** The finding asked for the helpers to be named "in h1025's Remaining step 1".

**What round 7 did**
- It archived four helpers and named them only in h1025:281-282 and PR draft:44.
- r6h:129-134, which the recipe sends readers to, still says "re-create the helpers".
- Two of the four, `…_excluded_by_content.py` and `…_probe_archive_wrapper.py`, were rewritten to take their paths as arguments. Their own docstrings say so, but ledger:14579 does not, so the archived files are not the copies rounds 5 to 7 ran.

**The fix**
- **h1025:68-69.** Replace "with that round's number, the latest freeze and new `lane16PR<N>*` briefs written from the previous round's." with:
  > "with that round's number, the latest freeze and new `lane16PR<N>*` briefs written from the previous round's; every scratch file (the lanes', the blob listings, the archive runs') under this worktree's gitignored `tmp/phase16-round<N>/`, never `/tmp` (the owner's directive, 2026-10-26); and the gates run with the archived `util/ad-hoc/2026-10-26_phase16_orchestrator_{table_cells,email_secret_scan,excluded_by_content,probe_archive_wrapper}.py`, not re-created helpers (that file's Key context predates them)."
- **ledger:14579.** Replace "(Lane 16P-R7B's MINOR 5)" with:
  > "(two of them, `…_excluded_by_content.py` and `…_probe_archive_wrapper.py`, rewritten to take their paths as arguments, so not the copies rounds 5 to 7 ran; Lane 16P-R7B's MINOR 5)"

### NITs

1. **Round 6's record still lists the h1021 edit as not taken** (ledger:14542-14543). Round 7 made that edit. Append "(made in round 7, Lane 16P-R7B's MINOR 3)".
2. **One "Not taken" reason fits only part of its finding.** Round 7 declined Lane 16P-R7A's NIT 6 "since round 6's pass is a record" (ledger:14588-14590).
   - That reason fits the finding's two comments in the pass.
   - It does not fit the third part, which is about the ledger's round-6 record (:14528). Round 7 edited that record twice elsewhere (:14507, :14536).
   - Fix: at :14528 write "(Lane 16P-R6B's MINOR 4 and NIT 4, and its NIT 7 in Lane 16P-R6A's NIT 2's form; Lane 16P-R6A's NITs 1 and 2)", and drop that clause from round 7's Not taken.
3. **r6h still asks the old owner question.** r6h:119-120 asks "Restore the trio's pid files in `/tmp/juniper-e2e/` … Until then, run the reaper only with `--dry-run`."
   - It is the one place left where the rule ends on a ruling, and the option it offers is now forbidden.
   - Fix: add to its banner "Its owner questions are overtaken: the parent's O2 and O13 ask them, and the guards were written on 2026-10-26."
4. **Item 29's canopy removal has two loose ends.**
   - Neither h1025:115-117 nor ledger:14684 says to stop the legs before removing their worktrees. Add "and their legs are stopped".
   - ledger:14685-14686 says "the cleanup procedure, whose fetch and Phase 7 pull" without naming a file, and only juniper-ml's procedure has a Phase 7. Name `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`, and canopy's own procedure, whose Step 3 also fetches.
5. **`agile-napping-popcorn` has no "from where" or "by whom"** (h1025:122-123). Add "from the main checkout by a session started there, or by the owner". Its branch tip `0174c3dd` is an ancestor of `f694a450`, so deleting the branch loses no commit.
6. **A round-8 handoff exists.** This lane's starting status lists an untracked `HANDOFF_2026-10-26_canopy-phase16-round8-next.md`, which I did not read. By h1025:69-70's own rule, if it lands it needs:
   - a SUPERSEDED banner;
   - an entry in h1025's Supersedes line;
   - a mention in the step-1 parenthesis;
   - entries in h1025:257-258 and PR draft:32.
7. **A2's ledger size is out of date.** parent:230 says "ledger ~791 KB". The ledger is 1,264,371 bytes at `33d3605e`. The landing is unaffected: the contents API returns the sha of a 1,126,985-byte ledger (`f963be31`).

## Round 7, finding by finding (round-7 archive)

**Lane 16P-R7A**
- **MAJOR 1:** taken.
- **MINORs:**
  - **1:** taken, in the protection form, the same way in h1025, the ledger, O13 and the PR draft.
  - **2:** taken.
  - **3:** left, rightly. `/usr/lib/tmpfiles.d/tmp.conf` line 11 reads `q /tmp 1777 root root 10d`, lowercase, by its bytes (`od -c`), and line 12 reads `q /var/tmp …`. The lane misquoted it.
  - **4 and 5:** taken. The README table has 0 mismatched rows.
  - **6:** taken. Rounds 6 and 7 both used session `1bb096b9`.
  - **7:** taken. `#2263`'s head is `e6a463ac`, with commits `7d94577e` and `e6a463ac`.
- **NITs:**
  - **1 to 4:** taken.
  - **5:** taken. The 06:41:08.435Z SendMessage opens "Phase 16 status (Linux host, 2026-10-26 ~06:55Z)", to `bridge:session_011j1znxy4Jepp12tWeSU5VT`.
  - **6:** left, with a reason that is partly wrong (NIT 2).

**Lane 16P-R7B**
- **MAJORs:**
  - **1:** taken. Its "every reaper run" is new and wrong (MINOR 1), and since the freeze it has been overtaken (MAJORs 1 and 2).
  - **2:** taken, and safe. A9 is left (MINOR 3).
- **MINORs:**
  - **1:** taken. Port killers are missing (MINOR 2).
  - **2:** taken. Its item-35 half is the new error in MINOR 4.
  - **3:** taken. Round 6's record was left stale (NIT 1).
  - **4:** taken.
  - **5:** taken in part (MINOR 5).
- **NITs:**
  - **1 and 2:** taken.
  - **3:** left, rightly.
  - **4:** taken in another form. The scoped tag is sound.
  - **5 to 7:** taken.
  - **8:** taken. Incoming messages carry `from-name="canopy"`.

## What I checked and found correct

- **The pass.** `--check` matches all 29 substitutions. A real run on the ten files at `9c285e55` equals `33d3605e`'s bytes for all ten.
- **The canopy removal.**
  - p01's control, with gc.auto=1, shows that `git worktree remove` (git 2.53.0) spawns only `git status --porcelain --ignore-submodules=none`. Positive controls show that `commit` and `fetch` each spawn `git maintenance run --auto`.
  - Each verify worktree's HEAD reflog has one entry, `25c5c887` and `4f69524b`, and canopy `main` contains both.
  - Canopy has no `gc.*`, `maintenance.*` or `fetch.*` configuration.
- **The guards.** Nothing cleans them:
  - `list_runs.py --prune` takes only directories matching `^\d{8}T\d{6}Z-[0-9a-f]{4}$`;
  - no repo tool deletes in the root beyond each run's own files;
  - no tmpfiles rule ages `~/.local/state` (`home.conf`: `Q /home 0755 - - -`; there are no user-tmpfiles directories);
  - the reaper's only callers are the two skills and `ea_finish_cells.bash:52`.
- **The data venv.** It holds 0 files in 4 directories. It was built by `python3.14 -m venv` without system site-packages (`:365`), and juniper-data is installed editable (`:86`, `:368`).
- **Changed lists.**
  - The branch changes 606 paths: 598 added and 8 modified.
  - h1025's and the PR draft's counts re-derive. The 258 archived probes split by round as 55, 51, 40, 46, 21, 25 and 20.
  - The ledger's 9 hunks and the parent's 17 match the lists.
- **The triage** at the freeze prints 86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2. The handoff chain, the INDEX and the turing record agree on Phase 17, the landing order, item 38, F-CANOPY-074, O18 and the triage line.
- **Landing tools.** Every command and tool in the landing recipe exists at `f694a450`, and their arguments and the API calls are valid.
  - No Phase 16 PR and no remote branch exist yet.
  - Canopy `main` is still `da08414f`.
- **Main since `f694a450`.**
  - It is at `a829804b`, 38 commits and 135 files ahead, sharing no path with this branch. No cited tool moved.
  - `.gitleaks.toml` last changed in `2f96a051`. Gitleaks with `main`'s configuration finds 0 in all 606 paths, and a control fires once, so the scan is not vacuous.
  - The prescreen predicts 0 alerts on the four helpers and the pass, and there are no home-directory literals in the 2026-10-26 Phase 16 util files.

## Housekeeping

- **Scripts**, all in `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round8/lane16PR8B/`:
  - `p01_worktree_remove_gc_control.bash`
  - `p02_exproot_deleters.py`
  - `p03_turing_named_messages.py`
  - `p04_branch_paths_census.py` (I fixed its final sort once and re-ran it)
  - `p05_main_overlap.py`
  - `p06_stage_and_gitleaks.py`
  - `p07_settings_two_keys.py`
  - `p08_listeners_vs_guards.py`
  - `p09_replay_compare.py`
- **Leave out of any archive** (each under `…/lane16PR8B/`):
  - `control_gctest/`: a deliberate control, a throwaway git repository with dummy identities, and its traces;
  - `ext33/` and `ext9c/`: extractions;
  - `ext_tar/`: git archives;
  - `replay/`: a reconstruction;
  - `gl/`: `main`'s gitleaks configuration and ignore file, two redacted reports, and `main`'s backup unit and scripts;
  - every root-level `*.md`, `*.diff`, `*.txt`, `*.tsv` and `*.yaml`, and the copied `*.bash` and `*.py` tools (`launcher.bash`, `isolated_stack.bash`, `reaper_f694.bash`, `push_tool.py`, `safe_merge.py`, `codeql_prescreen.py` and the others).
  - Already deleted: `gl/stage/` (copies of the 606 paths) and `gl/control/` (a fabricated value built by concatenation).
- **Read beyond the listed sources, read-only:**
  - `/usr/lib/tmpfiles.d/*.conf`, `/proc/mounts` and `df`;
  - the listing of `~/.config/systemd/user/`, and only the executable named in two units' `ExecStart`;
  - the pre-commit cache's gitleaks binary;
  - `/proc/<pid>/exe`, as a "deleted" boolean only;
  - `git archive`, `git grep` and `git ls-tree` in juniper-ml.
  - p07 printed `env`'s key names, the one `TMPDIR`-named key's value (a path) and the hook's command, and nothing else.
  - My `ls`, `stat` and `find` refreshed atimes under `/tmp/juniper-e2e`.
- **Could not check:**
  - juniper-data's default storage path (not a permitted source), so MINOR 4 rests on the stack's teardown;
  - whether this host's PreToolUse hooks refuse `gh api -X POST` or `-X PUT` (only `env` and `hooks.SessionStart` are permitted reads);
  - turing's refs;
  - the round-8 handoff's text;
  - pre-commit on the 29 new files, because running it writes `~/.cache`;
  - the host's crontab and the yamaguchi watchdog's script.
- **Refused by the shell guard:** one loop running `gh api` over four unit files. I re-ran it as single commands.

---
