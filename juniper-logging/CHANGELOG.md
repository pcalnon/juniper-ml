<!-- markdownlint-disable -->

# Changelog

All notable changes to `juniper-logging` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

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
