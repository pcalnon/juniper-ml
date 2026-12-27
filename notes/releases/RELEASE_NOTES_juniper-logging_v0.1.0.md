# juniper-logging v0.1.0 Release Notes

**Release Date:** 2026-12-27
**Version:** 0.1.0
**Release Type:** MINOR (first release)

> **0.1.0 never reached PyPI.** Release `juniper-logging-v0.1.0` was cut, and TestPyPI took its files, but its install check (publish run 52041572011) imported the package after a `--no-deps` install, which leaves out juniper-config-tools, so the import failed and the PyPI job did not run. The same code ships as **0.1.1** (`RELEASE_NOTES_juniper-logging_v0.1.1.md`) with the check fixed. What this file lists is what 0.1.1 delivers.

---

## Overview

`juniper-logging` v0.1.0 is the first release of the shared logging package every Juniper service is to adopt. It carries one level table, an eight-layer precedence resolver for every logging parameter, and `configure(app)`, which installs the 12-factor (stdout) or custom (per-process file plus console) sinks with text or JSON output and a dedicated audit channel. It implements phase 1 of the logging implementation plan (`notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`) against the logging requirements (`notes/JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md`, v0.3.1).

> **Status:** ALPHA – no Juniper service uses it yet. juniper-observability 0.5.0 and juniper-service-core 0.9.0, the next releases, are its first consumers.

---

## Release Summary

- **Release type:** MINOR (first publish)
- **Primary focus:** new features
- **Breaking changes:** NO (new package)
- **Package:** `juniper-logging` v0.1.0
- **Python:** `>=3.11`
- **Dependencies:** `juniper-config-tools>=0.1.0,<0.2.0` (stdlib-only)

---

## What's New

### Added

- **`juniper_logging.levels`** (LR-10 to LR-13, LR-15, LR-91): TRACE 1, VERBOSE 5, DEBUG 10, INFO 20, STATUS 22, AUDIT 25, WARNING 30, ERROR 40, CRITICAL 50 and FATAL 60, registered with `logging.addLevelName` on import. `level_number()` accepts a table name in any case, or a number, and raises `ValueError` for anything else, `"WARN"` included. `otel_severity()` and `syslog_severity()` map a level to OpenTelemetry's `SeverityNumber` and to RFC 5424.
- **`juniper_logging.resolve`** (LR-30 to LR-32, LR-34): decides a logging parameter through eight layers, highest first: the object setting, the class setting, `JUNIPER_<APP>_LOG_<PARAM>`, `JUNIPER_LOG_<PARAM>`, the application config, the project config, the application constant and the project constant. It reads the environment at each call, never at import, and returns a `Resolution` that names the winning layer and the source to change. Legacy variable names are read with a `DeprecationWarning`, only while the canonical name is unset.
- **`juniper_logging.testing.precedence_cases()`** (LR-33): the table of precedence cases every logger implementation runs through its own routes, including cascor#814 as `issue-814`.
- **`configure(app)`** and the two modes (LR-01 to LR-03, LR-05 to LR-07, LR-14, LR-40 to LR-46, LR-51, LR-53, LR-C5):
  - 12-factor writes every record to stdout, one line each, and opens no file.
  - Custom writes `<app>.{pid}.log` and, unless the console is off, the console.
  - The default mode is 12-factor under k8s, systemd or a container, and custom elsewhere.
  - The default directory is `$XDG_STATE_HOME/juniper/<app>/logs`, or `~/Library/Logs/Juniper/<app>` on macOS. A directory inside the interpreter's prefix, site-packages, `/tmp` or `/var/tmp` is refused.
- **`TextFormatter` and `JsonFormatter`**: cascor's text field order with the ruled timestamp, and JSON with `level`, `level_no`, OpenTelemetry severity, syslog severity, the call site, and `channel`.
- **`BestEffortFileHandler`**: opens its per-process file at the first record and again in a forked child, and never raises. An unwritable file is reported once on stderr, and its records then go to stderr.
- **The audit channel**, `juniper.audit.<app>`: it does not propagate, and the application level cannot filter it. 12-factor marks it `[audit]` on stdout; custom writes `<app>.audit.{pid}.log`.
- The CI tests the built wheel rather than the source tree (LR-73), and the package publishes by OIDC trusted publishing.

---

## Known Issues

- **Audit-file retention (ruling C11) is not implemented.** Custom mode's audit files grow until removed by hand.
- **No published consumer depends on it yet.** juniper-observability 0.4.x and juniper-service-core 0.8.x do not import it; their next releases (0.5.0 and 0.9.0) do.

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-ml/blob/juniper-logging-v0.1.0/juniper-logging/CHANGELOG.md)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-logging_v0.1.0.md`
