# Handoff: LMU follow-ups -- juniper-ml 0.11.6 is on PyPI and verified; the post-release documents landed; nothing in the arc is open to take unasked

**Written**: 2026-12-12 ~01:40Z (`date -u`; 2026-12-11 evening on the host's clock) by the session in worktree
`rustling-wondering-treasure` (Claude Code session `016H76ApDReiYBadzQthXovP`).
- **Worktree**: juniper-ml `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/rustling-wondering-treasure`.
- **Durable copy** (it survives `git worktree remove`): the primary's
  `tmp/lmu-followups-20261204/s-rustling-wondering-treasure/`. It holds the verifier and control logs (`verify/`), the
  upgrade-claims reports (`claims/`, `claims_run.log`), the parent `AGENTS.md` backup, diff and sha256
  (`parent-agents/`), the PR's commit message, body, sequence-safety log and blob read-back (`pr/`), and codespell
  2.4.1's dictionary (`codespell-2.4.1/`).
- **Merge approval** was granted by the Overtoad for this arc. **Every PyPI gate is the Overtoad's: never approve one.**
- **Predecessor**: `HANDOFF_2026-12-11_lmu-followups-juniper-ml-0-11-6-at-pypi-gate-verify-next.md` (ml#2938). Its items
  1 to 5 are closed (below). Its item 6 carries forward unchanged.

## Goal

None is pending in this arc. The 0.11.6 phase is complete. What remains is either the Overtoad's call (the smokes owed
at the next bring-up) or another owner's (the carried list below). A session started on this handoff should confirm
the state below, then ask the Overtoad before taking anything.

## How the predecessor's items closed

1. **The gate**: the Overtoad approved publish run 48831088708's `pypi` gate (approval about 00:31Z, then the 5-minute
   wait timer). `Publish to PyPI` succeeded at 2026-12-12 00:36:32Z. PyPI serves juniper-ml 0.11.6: the wheel
   `a0142e9f…` and the sdist `336e229b…`.
2. **Verified**, with `util/ad-hoc/2026-12-11_verify_juniper_ml_0_11_6_published.py`: 34 of 34 checks pass.
   - Both floors are in `requires_dist` and in the wheel's `METADATA`.
   - PyPI's two files carry TestPyPI's sha256.
   - The sdist's 273 source files are blob-identical to tag `v0.11.6` (`bd15d75e`). The wheel's license file and
     description are that tag's `LICENSE` and `README.md`, and its `Requires-Dist` is what the tag's `pyproject.toml`
     declares.
   - `[recurrence]` (33 packages) and `[all]` (97) resolve recurrence 0.9.0 with model 0.8.0 on Python 3.12, 3.13 and
     3.14. The cut's pre-flight said 32 and 96 because it leaves juniper-ml itself out of the count.
   - The control, `--version 0.11.5`, exits 1. It fails exactly the 16 floor checks and passes the other 18.

   The notes' upgrade claims were measured with `util/ad-hoc/2026-12-11_measure_juniper_ml_0_11_6_upgrade_claims.py`
   in two throwaway venvs (pip 26.2.1; 35 of 35 expectations hold):
   - under 0.11.6, `-U "juniper-ml[recurrence]"` and `[all]` move app 0.8.1 → 0.9.0, model 0.6.0 → 0.8.0 and
     service-core 0.7.1 → 0.7.2;
   - `-U juniper-ml` alone moves none of them;
   - under 0.11.5, an environment that holds app 0.9.0 moves back to 0.8.1 / 0.6.0, and `pip check` passes there.
3. **`docs/QUICK_START.md`**: the sample `pip list` shows what 0.11.6 resolved to on 2026-12-12 (0.3.47).
4. **The parent `Juniper/AGENTS.md`** (finding B-09) was edited on 2026-12-12 by
   `util/ad-hoc/2026-12-11_parent_agents_released_paragraph_0_11_6.py`:
   - the meta-package bullet names 0.11.6;
   - its `[recurrence]` sub-bullet names 0.11.6's pins;
   - `**Last Updated**` is 2026-12-12;
   - **the paragraph's "re-probed against PyPI on 2026-11-15" date did NOT move.** The re-probe
     (`util/ad-hoc/2026-11-07_parent_agents_released_paragraph_reprobe.py`, exit 0) shows observability 0.4.3 and 0.4.4,
     model 0.7.0 and 0.8.0, data 0.18.0 and recurrence 0.9.0 released since and not written up. A parenthesis under
     the date names them.

   The backup's sha256 is `3009c3f4…` and the edited file's `0529f013…`.
5. **`docs/REFERENCE.md`** (finding B-06): the stem now says that the `0.6.x` row states 0.7.x's floors, since 0.7.0
   raised `juniper-cascor-client` from `>=0.4.0` to `>=0.5.0`. It also says that 0.7.1 (0.7.0 never reached PyPI)
   published the first `recurrence` pins. The sentence avoids "sets them to" and "declares the following pins", which
   `propose.py` and `ReferenceCompatibilityMatrixTest` anchor on.

All of 2 to 5 landed as **juniper-ml#2941**, with `[Unreleased]` entries in `CHANGELOG.md`. Its signed commit is
`bef0e58f`, and it MERGED as `f51d1e04` at 2026-12-12 01:22:24Z (the auto-merge net armed by `safe_merge.py`, once the
required checks were green). Both commits are GitHub-verified, and the six files on `main` equal the local ones by blob sha.

## Remaining work: none to take unasked

1. **Smokes owed at the next bring-up** (restarting the stack is the Overtoad's call):
   - recurrence: `scripts/test_recurrence_snapshots.sh` and `scripts/test_canopy_recurrence_smoke.sh`;
   - the data and canopy smokes, because the data image's runtime packages moved (juniper-deploy#291).
2. **Carried, not this arc's to take unasked**:
   - juniper-recurrence#267 (the client cannot send `alignment`) and #248 (UNOWNED);
   - P3-03 and P3-09; harcot#31; juniper-ml#2831;
   - R19's row in `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`;
   - `propose.py` does not carry the app README's `**Version**` line;
   - `docs/REFERENCE.md`'s stale `default_ridge` rows (flagged in ml#2917).
3. **Found this session, left for their owners**:
   - `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md` (~line 719) still says that the
     parent file "names juniper-ml 0.11.5 as the latest on PyPI". That plan is versioned, and other arcs record into
     it.
   - The parent paragraph is stale by four packages (item 4 above). Moving its date means writing each of them up,
     then running the re-probe with `--expect` for all of them.

## Key context

- A whole-file upload (`util/open_signed_pr.py`) reverts whatever `main` changed in an uploaded file after the
  worktree's base. #2941 was uploaded with `origin/main` equal to the worktree's base (`cea85bc71`). That was checked
  immediately before the upload and read back by blob sha after it.
- The 1.47 MB `docs/REFERENCE.md` upload took 10 s, with no HTTP 499 this time.
- `util/ad-hoc/2026-10-24_sequence_safety_on_paths.py` runs both CI screens on working-tree files with the intended
  commit message, and needs no probe commit (and no `--no-gpg-sign`).
- The British-spelling draft check needs codespell 2.4.1's dictionary. One extracted from the wheel is in the durable
  copy. A copy from 2.4.3 is in `s-gentle-pondering-dragon/codespell-dl/`.
- Never write under `/tmp`; never print an environ. `MEMORY.md` is over its 20 KB target, and this session only
  shortened the arc's line.

## Verify the starting state

```bash
gh pr view 2941 --repo pcalnon/juniper-ml --json state,mergeCommit --jq '"\(.state) \(.mergeCommit.oid)"'   # MERGED
python3 -I util/ad-hoc/2026-12-11_verify_juniper_ml_0_11_6_published.py --version 0.11.6   # exit 0, 16 checks without --resolve
curl -s https://pypi.org/pypi/juniper-ml/json | python3 -c 'import json,sys; print(json.load(sys.stdin)["info"]["version"])'   # 0.11.6, or a later release
python3 util/ad-hoc/2026-12-11_parent_agents_released_paragraph_0_11_6.py --check   # exit 0: every edit at target
command grep -c 'juniper-ml 0.11.6' /home/pcalnon/Development/python/Juniper/AGENTS.md   # >= 1
```
