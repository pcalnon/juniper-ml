# juniper-recurrence env-over-YAML precedence: caller census

- **Project**: Juniper ecosystem (juniper-recurrence's settings; the note lives in juniper-ml)
- **Author**: Paul Calnon
- **Date**: 2026-12-26
- **Status**: Complete. The code change is [juniper-recurrence#282](https://github.com/pcalnon/juniper-recurrence/pull/282); a release (0.10.0) waits on the Overtoad.
- **Measured at**: `origin/main` of juniper-ml `d1582814`, juniper-recurrence `62fc62b1`, juniper-harcot `5e80daad`, juniper-deploy `1574ba4d`, juniper-canopy `eb92c25b`, and the run directories under `~/.local/state/juniper-experiments` on yamaguchi.
- **Related**: the work order `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-26_juniper-recurrence-env-over-yaml-precedence.md` (below: HANDOFF); [`JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md`](JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md) LR-31 and ruling C1 (below: REQ); §5.1 of [`JUNIPER_2026-07-29_JUNIPER-ECOSYSTEM_CASCOR-RECURRENCE-CLI-TEST-VALIDATION-EXPERIMENTATION-PLAN.md`](JUNIPER_2026-07-29_JUNIPER-ECOSYSTEM_CASCOR-RECURRENCE-CLI-TEST-VALIDATION-EXPERIMENTATION-PLAN.md) (below: CLI-PLAN), amended in the same PR as this note.
- **Evidence**: [`util/ad-hoc/2026-12-26_recurrence_env_over_yaml_census.py`](../util/ad-hoc/2026-12-26_recurrence_env_over_yaml_census.py), which reads and writes nothing else.

**No tracked experiment config and no recorded launch changes its effective settings when juniper-recurrence's environment variables move above the experiment YAML's `service:` block.** Every launch that passes a YAML also sets `JUNIPER_RECURRENCE_METRICS_ENABLED` and `JUNIPER_RECURRENCE_RATE_LIMIT_ENABLED`, and every YAML that sets those keys sets the same values. The flip changes a run only when an operator's shell exports a `JUNIPER_RECURRENCE_*` variable that the YAML also sets, which the old order silently ignored.

The Overtoad ruled on 2026-12-26 that environment variables outrank the YAML for every juniper-recurrence setting (HANDOFF; REQ C1). This note answers HANDOFF's first step: which callers set a `JUNIPER_RECURRENCE_*` variable and pass an experiment YAML in the same launch, and whether each one's settings change.

## One launcher passes a YAML, and its forced variables match every YAML

| Caller | Passes a YAML? | Variables it sets beside the YAML | Settings change? |
|---|---|---|---|
| juniper-ml `util/experiment_stack.bash` `recurrence_up` (driven by `util/experiments/run_suite.py`, and so by juniper-harcot) | Yes, `JUNIPER_RECURRENCE_CONFIG_FILE` when `--config` is given | Always `METRICS_ENABLED=true`, `RATE_LIMIT_ENABLED=false`, `SNAPSHOTS_DIR=$RUN_DIR/snapshots`, `JUNIPER_DATA_URL`. When its own environment sets them: `LOG_LEVEL`, `LOG_FORMAT`, `JUNIPER_DATA_TIMEOUT_SECONDS` (`run_suite.py` sets the last to each cell's dataset budget). Anything else exported in the operator's shell is inherited (no `env -i`). | No. The YAMLs set `metrics_enabled: true` and `rate_limit_enabled: false`. None sets `snapshots_dir` or `juniper_data_timeout_seconds`, and `juniper_data_url` is refused in a YAML. |
| juniper-ml `util/experiments/run_experiment.py`, the `save_model` re-fit | No: runs `juniper-recurrence train` with hyperparameters as CLI flags and the driver's environment | Inherited | No |
| juniper-ml `util/isolated_stack.bash` | No | `METRICS_ENABLED`, `RATE_LIMIT_ENABLED`, `SNAPSHOTS_DIR` | No (no YAML layer) |
| juniper-harcot | Only through juniper-ml's runner, above | None of its own; it launches no service | No |
| juniper-deploy compose | No YAML path to recurrence | Many | No (no YAML layer) |
| juniper-canopy | Starts no recurrence process | n/a | No |
| juniper-recurrence `serve --config` / `train --config` by hand | Yes | Whatever the shell exports | Only if the shell exports a key the YAML sets; see the last section |

## Every recurrence YAML agrees with the launcher

Thirteen tracked experiment YAMLs carry a recurrence `service:` block, plus the 78 staged cell configs in juniper-harcot's two recorded sweeps. All of them set `log_level: INFO`, `metrics_enabled: true` and `rate_limit_enabled: false`; most also set `log_format: text`, `default_d: 16`, `default_theta: null` and `default_ridge: gcv`.

- juniper-recurrence: `conf/experiments/irregular-sine-rff.yaml`, `irregular-sine-smoke.yaml`, `delay-product-rff.yaml`.
- juniper-harcot: `conf/base/recurrence-equities.yaml` and the six archived `base.yaml` files under `reports/`.
- juniper-ml: the three `util/ad-hoc/2026-12-01_lmu_equities_base_*.yaml`.

The cascor experiment YAMLs (`auto_start`, `auto_start_data_service`) are cascor configs; juniper-recurrence would refuse their keys, so none of them reaches it.

## Every recorded launch resolves the same way under both orders

The census script compared each recorded run's `env/launch.env` with its staged `config/experiment.yaml`, key by key:

- **218 recurrence launches with a YAML** on yamaguchi. Each sets both `metrics_enabled` and `rate_limit_enabled` in env and YAML, always to equal values. No other key appears in both. Differing values: **0**.
- 4 recurrence launches without a YAML, which the flip does not touch.
- juniper-harcot's 78 committed `launch.env` files carry the same five variables (`CONFIG_FILE`, `JUNIPER_DATA_TIMEOUT_SECONDS=600`, `METRICS_ENABLED=true`, `RATE_LIMIT_ENABLED=false`, `SNAPSHOTS_DIR`) beside a YAML with the values above. **harcot's results do not change.**

The flip also reaches no running experiment yet: the launcher's `JuniperCascor1` holds juniper-recurrence 0.8.1 from PyPI, so a run picks the new order up only after a 0.10.0 release and an upgrade of that environment.

## What still changes, and what does not

- **A shell export now wins.** An operator who exports, say, `JUNIPER_RECURRENCE_LOG_LEVEL=DEBUG` and launches a YAML that says `INFO` now gets `DEBUG`. Under the old order the export was ignored, which the launcher's own comments warned about. The same holds for `default_d`, `default_theta` and `default_ridge`, which `util/experiments/stats_summary.py`'s θ label reads from the YAML: a run with `JUNIPER_RECURRENCE_DEFAULT_THETA` exported would now be labelled with the YAML's θ while fitting the environment's. No recorded launch exports it.
- **Secrets outrank the YAML.** juniper-recurrence#282 also keeps `JUNIPER_RECURRENCE_API_KEYS[_FILE]` and `JUNIPER_DATA_API_KEY[_FILE]` above an `api_keys` / `juniper_data_api_key` key in the YAML. No YAML sets either.
- **The `train:` block is unchanged.** It seeds `juniper-recurrence train`'s flags (an explicit flag still wins), and none of its keys has an environment variable, so the ruling, which ranks environment variables against configuration files, has nothing to reorder there. A `train.d` still beats `JUNIPER_RECURRENCE_DEFAULT_D`, because `default_d` is the fallback for a run that names no `d`, not a competing source for the same value.
- **juniper-cascor keeps YAML over env** for now. This arc covers juniper-recurrence only; REQ's C1 applies to cascor too, through its own logging adoption.

## Next steps

- No caller needs a change; the launcher's comments that stated the old order are corrected in the same PR as this note.
- The juniper-recurrence 0.10.0 release waits on the Overtoad's approval. juniper-ml's `[recurrence]` extra caps `juniper-recurrence<0.10.0`, so a juniper-ml release must raise the cap to deliver it, and juniper-deploy's pin moves after.
