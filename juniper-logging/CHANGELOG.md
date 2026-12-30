<!-- markdownlint-disable -->

# Changelog

All notable changes to `juniper-logging` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.1] - 2026-12-30

A security patch to the text format of 12-factor mode. The API is unchanged.

### Security

- **A one-line record stays one line whatever line break its message carries** (security audit finding SEC-F35).
  `TextFormatter(one_line=True)`, the text format of 12-factor mode, escaped a line feed and wrote every other line
  break raw: a carriage return, U+2028 and U+2029, a vertical tab, a form feed, U+001C to U+001E and U+0085. A
  terminal or a log viewer that breaks a line at one of them showed a second record, and a service that logs a
  request string with `%s` let its caller choose that record's text. All ten are now escaped (`\r`, `\u2028`, ...),
  the set `str.splitlines` ends a line at. Custom mode is unchanged: it writes a message as it is, so a multi-line
  message and a traceback keep their lines (LR-03). JSON already escaped all of them.

## [0.2.0] - 2026-12-30

### Changed

- **`default_mode()` reads "under systemd" from the process's own stdout and stderr, no longer from `INVOCATION_ID` or
  a `JOURNAL_STREAM` that is merely set** (ruling C3 as the Overtoad narrowed it on 2026-12-30; §1.2 of
  `notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`). It returns `12factor` when
  `JOURNAL_STREAM` (`<device>:<inode>`) names descriptor 1 or 2, which is the test systemd.exec(5) documents, and, as
  before, under Kubernetes (`KUBERNETES_SERVICE_HOST`) or in a container (`/.dockerenv`). `INVOCATION_ID` no longer
  counts.
  - **Why**: everything a systemd unit starts inherits both variables. A shell in an IDE's integrated terminal, and an
    agent session, carried them, so a run started there defaulted to `12factor` and wrote no log file, and the
    directory it was given was ignored. Measured on yamaguchi on 2026-12-29: GNOME Terminal shells had neither
    variable, while a flatpak IDE's terminals, Cursor's terminals and an Amp session had both, with a `JOURNAL_STREAM`
    that named none of their streams.
  - **What moves**: a process that inherited the variables, or whose output a launcher redirected to a file, now
    defaults to `custom`. A unit whose output systemd sends to the journal still defaults to `12factor`, when either
    stream is the journal.
  - **BREAKING for one case**: a unit that sends both streams elsewhere (`StandardOutput=append:<file>` with
    `StandardError` following it, a socket, `null`) now defaults to `custom`, where 0.1.x gave `12factor`. Set
    `JUNIPER_<APP>_LOG_MODE=12factor` (or `JUNIPER_LOG_MODE`) in such a unit.
  - `default_mode` takes a keyword-only `fds` (default `(1, 2)`), the descriptors compared with `JOURNAL_STREAM`.
    Every setting route that names a mode still outranks this default (LR-31).

## [0.1.2] - 2026-12-29

A packaging patch. The API, the behavior and the wheel's code are unchanged.

### Fixed

- **The sdist carries the test suite's fixtures.** setuptools puts `tests/test*.py` in an sdist by default and nothing
  else from `tests/`, and the package had no `MANIFEST.in`. 0.1.1's sdist therefore shipped four test modules without
  `tests/conftest.py` (the `wheel_guard` fixture and the session's wheel check) and `tests/__init__.py`: run from the
  unpacked sdist, 4 of the suite's 109 tests errored with `fixture 'wheel_guard' not found`. `MANIFEST.in` now includes
  every Python file under `tests/`, and the package's CI build job fails when the sdist lacks a tracked file under
  `tests/`. juniper-ci-tools 0.11.1 fixed the same gap in its own sdist (juniper-ml#3168).

## [0.1.1] - 2026-12-27

The first release on PyPI. The package's code is 0.1.0's; only its publish workflow changed.

### Fixed

- `publish-logging.yml`'s TestPyPI install check imported the package after a `--no-deps` install, so the import of
  its one dependency, juniper-config-tools, failed and 0.1.0 never reached PyPI (TestPyPI holds it). The check now
  reads the installed version from metadata and finds the package with `importlib.util.find_spec`, as ci-tools' and
  observability's do.

## [0.1.0] - 2026-12-26

0.1.0 is on TestPyPI only: its install check failed (see 0.1.1), so it never reached PyPI.

### Added

- The two modes and their sinks (PR 1.4; LR-01 to LR-03, LR-05 to LR-07, LR-14, LR-40 to LR-43, LR-45, LR-46,
  LR-51, LR-53, LR-90's channel, LR-C5). `configure(app)` resolves mode (`custom`, `12factor`), format (`text`,
  `json`), level, console, directory and file name through the resolver and installs the sinks. 12-factor writes
  every record, one line each, to stdout and opens no file. Custom writes the process's own file
  (`<app>.{pid}.log`, ruling C5) and, unless console is off, the console, colouring the level only on a TTY. Both
  modes emit the same records. The default mode is 12-factor under k8s, systemd or a container and custom elsewhere
  (ruling C3); the default directory is `$XDG_STATE_HOME/juniper/<app>/logs`, or `~/Library/Logs/Juniper/<app>`
  on macOS, and a directory inside the interpreter's prefix, site-packages, `/tmp` or `/var/tmp` is refused. The
  first record names mode, format, level, directory and file. An unknown value raises `ValueError` naming its
  source.
- `TextFormatter`: cascor's field order with the ruled timestamp,
  `[trainer.py: fit:212] (2026-09-01T10:35:59.045Z) [STATUS] message`, an optional prefix such as cascor's `+`,
  and newlines escaped in 12-factor. `JsonFormatter`: `level`, `level_no`, OpenTelemetry `severity_number` and
  `severity_text`, `syslog_severity`, the call site, and `channel` for a dedicated channel.
- `BestEffortFileHandler`: opens its per-process file at the first record and again in a forked child, creates a
  missing directory, flushes each record, and never raises: an unwritable file is reported once on stderr and its
  records go to stderr unless the console already carries them. `StdoutHandler` writes to the current `sys.stdout`.
- The audit channel, `juniper.audit.<app>`: it does not propagate and its threshold is TRACE, so the application
  level cannot filter it. 12-factor writes it to stdout with an `[audit]` marker (`"channel": "audit"` in JSON);
  custom writes its own file, `<app>.audit.{pid}.log`. Retention (ruling C11) is not part of this change.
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
