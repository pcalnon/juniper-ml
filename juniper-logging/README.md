<!-- markdownlint-disable -->

# juniper-logging

The shared, stdlib-only logging foundation for the [Juniper ML platform](https://github.com/pcalnon/juniper-ml).

## What it is

Every Juniper application logs, and until now each one defined its own level
numbers, its own way of choosing a log level, directory, file and format, and
its own handlers. juniper-logging is to be the one home for what they must
agree on:

- the level table (the standard levels plus Juniper's extended ones), defined once;
- the resolver that decides each logging setting from the process environment
  and the parsed configuration a caller passes in (it reads no config files
  itself);
- the sinks.

It depends on the standard library and juniper-config-tools, which is
stdlib-only too and supplies the legacy env-name read (decision D1 of the plan
below). The CasCor worker and the accelerator boards import juniper-cascor-model, which
must import the level table and the resolver, so the foundation cannot pull in
pydantic or a web stack. juniper-observability will depend on juniper-logging
and re-export it.

## Status

**0.1.1, the first release on PyPI** (0.1.0 reached TestPyPI only). It carries the level table
(`juniper_logging.levels`), the resolver (`juniper_logging.resolve`), the LR-33
precedence table (`juniper_logging.testing.precedence_cases`) and the two modes
with their sinks (`juniper_logging.configure`). juniper-observability and
juniper-service-core build on it; each Juniper application adopts it in turn.

`resolve("level", app="cascor", class_value=..., app_config=..., legacy_env=("CASCOR_LOG_LEVEL",))`
checks, highest first: the object setting, the class setting,
`JUNIPER_CASCOR_LOG_LEVEL`, `JUNIPER_LOG_LEVEL`, the application config
mapping, the project config mapping, the application constant and the project
constant. Call it each time the value is used, so nothing read at import can
outrank a later setter (LR-32).

`configure("cascor")` resolves the mode, format, level, console, directory and
file the same way and installs the sinks: in 12-factor mode one line per record
on stdout and no file; in custom mode the process's own file
(`cascor.<pid>.log`) plus the console. Each setting has the variables
`JUNIPER_CASCOR_LOG_<PARAM>` and `JUNIPER_LOG_<PARAM>` (`MODE`, `FORMAT`,
`LEVEL`, `CONSOLE`, `DIR`, `FILE`). Audit records go to `juniper.audit.cascor`,
which the application level cannot filter.

With no mode set anywhere, `default_mode()` picks `12factor` under Kubernetes, in
a container, or when systemd connected the process's stdout or stderr to the
journal (`JOURNAL_STREAM` names descriptor 1 or 2), and `custom` everywhere
else. `INVOCATION_ID`, or a `JOURNAL_STREAM` inherited from another unit, does
not count: a shell in an IDE's terminal carries both. A unit that sends its
output to a file sets `JUNIPER_<APP>_LOG_MODE` itself.

## Install

```bash
pip install juniper-logging
```

Requires Python 3.11 or newer.

## Design

The design and rollout plan is
[`notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`](https://github.com/pcalnon/juniper-ml/blob/main/notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md)
in the juniper-ml repo (Phase 1).

## Development

The CI tests run against the built wheel, not the source tree (LR-73). To do
the same locally:

```bash
cd juniper-logging
python -m build --wheel
pip install --no-index --no-deps --find-links dist juniper-logging
pip install --find-links dist "juniper-logging[test]"
JUNIPER_LOGGING_REQUIRE_WHEEL=1 pytest --import-mode=importlib --cov=juniper_logging
```

With `JUNIPER_LOGGING_REQUIRE_WHEEL` set, the session stops before any test
runs if `juniper_logging` imports from the source tree.

## License

MIT. See [LICENSE](LICENSE).
