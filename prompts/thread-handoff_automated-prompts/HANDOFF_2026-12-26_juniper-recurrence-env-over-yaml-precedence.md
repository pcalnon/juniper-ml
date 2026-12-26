# HANDOFF 2026-12-26 — juniper-recurrence: environment variables outrank the experiment YAML

- **From**: thread T-01a2b195-ba56-775a-9e9f-6229beba6507 (the Juniper logging implementation arc)
- **Ruling**: the Overtoad, 2026-12-26, answering decision D3 of `notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md` (below: PLAN): the logging fields flip in PLAN's PR 3.3 as recommended, **and** a separate work arc flips the order for every juniper-recurrence setting. This handoff is that arc.
- **Requirement**: `notes/JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md` (below: REQ) LR-31 and ruling C1 (REQ §5.1): environment variables outrank configuration files in every repo.
- **The decision it reverses**: juniper-ml `notes/JUNIPER_2026-07-29_JUNIPER-ECOSYSTEM_CASCOR-RECURRENCE-CLI-TEST-VALIDATION-EXPERIMENTATION-PLAN.md` (below: CLI-PLAN) §5.1 ratified `CLI/init > YAML > env > defaults`, shipped in juniper-recurrence 0.4.0 (Wave 3.3).

---

## Goal statement (paste as the new thread's first prompt)

> Flip juniper-recurrence's settings precedence so environment variables outrank the experiment YAML's `service:` block for every setting, as the Overtoad ruled on 2026-12-26.
> Work order: `juniper-ml/prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-26_juniper-recurrence-env-over-yaml-precedence.md`. Read its §3 (traps) before touching a repo.
>
> 1. Census first: every caller that sets a `JUNIPER_RECURRENCE_*` variable **and** passes an experiment YAML (`--config` or `JUNIPER_RECURRENCE_CONFIG_FILE`) in the same launch, across juniper-ml, juniper-harcot, juniper-deploy, juniper-canopy and juniper-recurrence. For each, say whether its effective settings change under the new order. Record it in a juniper-ml note.
> 2. Then the code change in juniper-recurrence, with the tests and docs §2 lists, a signed PR, CI green, merged (merge approval granted for this arc).
> 3. Then CLI-PLAN §5.1's amendment in juniper-ml, and any caller the census shows would change behavior, each its own PR.
> 4. Ask the Overtoad before cutting the juniper-recurrence release (§2, "Release").
>
> Do the work yourself; do not create other threads unless the Overtoad asks.

---

## 1. Where the order lives today

- `juniper-recurrence/juniper_recurrence/settings.py:139-151`, `Settings.settings_customise_sources`: returns `init_settings`, then `ExperimentYamlSettingsSource` (only when `JUNIPER_RECURRENCE_CONFIG_FILE` is set), then `env_settings`, `dotenv_settings`, `file_secret_settings`. Pydantic gives earlier sources priority, so the YAML beats env. Its docstring says `CLI/init > YAML service: block > env > defaults (SS5.1; Wave 3.3)`.
- `ExperimentYamlSettingsSource` (`settings.py:67` on) projects only the YAML's `service:` block, validates it fail-loud (unknown top-level blocks, `schema_version`, unknown `service:` keys, and rejects the launcher-owned `host`, `port`, `juniper_data_url`). That validation stays.
- `juniper_recurrence/main.py:67` and `:95`: the `--config` help text says the YAML's `service:` block "overrides env"; `:271` threads `--config` into `JUNIPER_RECURRENCE_CONFIG_FILE`; `:120-127` reads it back.
- `juniper-recurrence/conf/experiments/irregular-sine-rff.yaml:5` (and its siblings) comment `(YAML > env, §5.1)`.
- Tests that pin the old order: `juniper-recurrence/tests/test_experiment_yaml_settings.py` (lines 55 to 157 set the variable), and `tests/test_alignment.py:282`.
- The `train:` block is a separate mechanism: `train`'s argparse defaults are seeded from it (W-11, CLI-PLAN §11), with an explicit CLI flag winning. It is not a `Settings` source. Decide, and record, whether "env outranks the YAML" applies to it; the ruling names env vars against YAML files, and `train:` keys have no env variables today, so the likely answer is that it does not change.

## 2. What to change

- **Order**: `init_settings`, `env_settings`, `dotenv_settings` (none by design; see the module docstring), `file_secret_settings`, then the YAML source, then defaults. Keep the YAML source inert when the variable is unset.
- **Secrets**: check where `_FILE`-suffix secrets (`JUNIPER_RECURRENCE_API_KEY_FILE` and similar) resolve and keep them above the YAML. The YAML must never become a way to override a secret an operator set.
- **Tests**: one table-driven test over each adjacent pair (init over env, env over YAML, YAML over default) through `Settings()`, with values that differ, plus the existing fail-loud cases unchanged. The test must fail on the old order; show that it does.
- **Docs**: the docstring, both `--config` help strings, the YAML comments, `juniper-recurrence/README.md` and the docs wherever they state the order (`git grep -n -i 'yaml > env\|YAML service: block > env\|overrides env'`), and juniper-ml `docs/REFERENCE.md` if it states it.
- **CHANGELOG**: a `### Changed` entry marked **BREAKING**: a launch that sets both a `JUNIPER_RECURRENCE_*` variable and the same key in the YAML now gets the env value.
- **Release**: a minor (0.10.0; the package is 0.9.2 on PyPI), through juniper-ml's release train, only when the Overtoad approves. juniper-ml's `[recurrence]` extra caps `<0.10.0`, so a juniper-ml release must raise the cap to deliver it; juniper-deploy's pin moves after.
- **CLI-PLAN §5.1**: amend it in juniper-ml with the new order, the date, and a pointer to this ruling and REQ C1.
- **Coordinate with PLAN PR 3.3**: PLAN's PR 3.3 flips the logging fields as part of juniper-recurrence's logging adoption. If this arc merges first, PR 3.3 only adopts juniper-logging. Tell thread T-01a2b195-ba56-775a-9e9f-6229beba6507 with `send_thread_message` when your juniper-recurrence PR merges, so PLAN can record it.

## 3. Traps

- **Signing.** Every repo requires signed commits. Commit on yamaguchi, which signs, or land through `juniper-ml/util/open_signed_pr.py --repo juniper-recurrence ...`. Never `--no-gpg-sign`; on a signing failure, stop and ask the Overtoad.
- **No `/tmp`.** Scratch and temp files go under the repo's `tmp/`.
- **Worktrees.** Work in `/home/pcalnon/Development/python/Juniper/worktrees/`, named `<repo>--<branch>--<YYYYMMDD-HHMM>--<short-hash>`.
- **No conda env.** juniper-recurrence has none (`juniper-recurrence/AGENTS.md`); it is a multi-package repo (`juniper-recurrence/`, `juniper-recurrence-model/`, `juniper-recurrence-client/`, `bench/`). Read its `AGENTS.md` first.
- **juniper-harcot is private** and drives juniper-ml's experiment runner, which launches juniper-recurrence; its experiment YAMLs are the likeliest callers whose effective settings change. Census them; do not change harcot's results without telling the Overtoad.
- **Releases** go through `gh workflow run release-train.yml -R pcalnon/juniper-ml -f mode=propose -f packages=juniper-recurrence`, then `-f mode=ceremony`; the ceremony halts if the latest `ci.yml` run on the target's `main` was cancelled.
- **Seven or eight sessions run at once.** Name every document a summary references or changes (root `AGENTS.md`).

## 4. Verify your starting state

```bash
cd /home/pcalnon/Development/python/Juniper
for r in juniper-recurrence juniper-ml juniper-harcot juniper-deploy; do git -C $r fetch -q origin && echo "$r $(git -C $r rev-parse --short=8 origin/main)"; done
git -C juniper-recurrence show origin/main:juniper-recurrence/juniper_recurrence/settings.py | sed -n 139,151p
curl -s https://pypi.org/pypi/juniper-recurrence/json | python3 -c "import json,sys;print(json.load(sys.stdin)['info']['version'])"
gh pr list -R pcalnon/juniper-recurrence --state open
```

Expected at handoff: juniper-recurrence `62fc62b1` with the YAML source before `env_settings`; PyPI juniper-recurrence 0.9.2; no open juniper-recurrence PRs.

## 5. Git state at handoff (2026-12-26)

`origin/main`: juniper-recurrence `62fc62b1`, juniper-ml `d1582814`, juniper-harcot `5e80daad`. This handoff lands in juniper-ml#3133 together with PLAN's approval record. No uncommitted work for this arc.
