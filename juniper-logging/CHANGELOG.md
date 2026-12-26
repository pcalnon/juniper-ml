<!-- markdownlint-disable -->

# Changelog

All notable changes to `juniper-logging` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- `juniper_logging.resolve`, the precedence resolver (PR 1.3; LR-30 to LR-32, LR-34): `resolve(param, app=...)`
  decides a logging parameter through LR-31's eight layers, highest first: the object setting, the class setting,
  `JUNIPER_<APP>_LOG_<PARAM>`, `JUNIPER_LOG_<PARAM>`, the application config mapping, the project config mapping,
  the application constant and the project constant. It reads the environment each time it is called, never at
  import, and returns a `Resolution` naming the value, the layer and the source to change. An empty variable counts
  as unset. Legacy names (`legacy_env=("CASCOR_LOG_LEVEL",)`) are read through juniper-config-tools'
  `env_with_legacy_alias` with a `DeprecationWarning`, only while the canonical name is unset. `parse=level_number`
  converts the winner, and a bad value's `ValueError` names its source. The package reads no files: callers pass
  each file's parsed logging mapping. Adds the package's first dependency, `juniper-config-tools>=0.1.0,<0.2.0`,
  which is stdlib-only.
- `juniper_logging.testing.precedence_cases()`, the LR-33 table every logger implementation runs through its own
  routes and emit path: each adjacent pair of layers with the values both ways round, all eight layers at once,
  each layer alone, and cascor#814 as `issue-814` (the level variable before import, the class setter after it).
- `juniper_logging.levels`, the one level table every Juniper logger shares (PR 1.2; LR-10 to LR-13, LR-15,
  LR-91): TRACE 1, VERBOSE 5, DEBUG 10, INFO 20, STATUS 22, AUDIT 25, WARNING 30, ERROR 40, CRITICAL 50 and
  FATAL 60. Importing the package registers every name with `logging.addLevelName`, so `setLevel("FATAL")` means
  60 and a FATAL record prints `FATAL`, while `logging.CRITICAL` and the constant `logging.FATAL` stay 50.
  `level_number()` takes a table name (any case) or number and raises `ValueError` for anything else, `"WARN"`
  included, listing the table. `otel_severity()` and `syslog_severity()` map a record's number to OpenTelemetry's
  `SeverityNumber` and RFC 5424 (STATUS is INFO2 and NOTICE; FATAL is FATAL4, apart from CRITICAL's FATAL). The
  table names and `level_number` / `level_name` are re-exported from `juniper_logging`.
- The package scaffold (PR 1.1 of
  [the logging implementation plan](https://github.com/pcalnon/juniper-ml/blob/main/notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md)):
  a stdlib-only package with no runtime dependencies that exports
  `juniper_logging.__version__`, the `python -m juniper_logging --version`
  module-form invocation, the PEP 561 `py.typed` marker, an MIT license, and
  the CI (`ci-logging.yml`) and OIDC trusted-publishing (`publish-logging.yml`)
  workflows. The CI tests run against the built wheel, not the source tree
  (LR-73).
