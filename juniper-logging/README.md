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

It depends on the standard library only (decision D1 of the plan below). The
CasCor worker and the accelerator boards import juniper-cascor-model, which
must import the level table and the resolver, so the foundation cannot pull in
pydantic or a web stack. juniper-observability will depend on juniper-logging
and re-export it.

## Status

**Scaffold, no API yet.** Version 0.1.0 exports `__version__` and nothing else,
and `python -m juniper_logging --version` prints it. The level table, the
resolver and the sinks arrive in the next pull requests of Phase 1. 0.1.0 is
published to PyPI only when Phase 1 is complete.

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
