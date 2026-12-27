# juniper-logging v0.1.1 Release Notes

**Release Date:** 2026-12-27
**Version:** 0.1.1
**Release Type:** PATCH (first release on PyPI)

---

## Overview

`juniper-logging` v0.1.1 is the package's first release on PyPI. Its code is 0.1.0's: the shared level table, the eight-layer precedence resolver, and `configure(app)` with its 12-factor and custom sinks, text and JSON formatters, and audit channel. 0.1.0 reached TestPyPI only, because its publish workflow's install check was wrong; this release fixes that check. What the package adds is listed in `RELEASE_NOTES_juniper-logging_v0.1.0.md`.

> **Status:** ALPHA – no Juniper service uses it yet. juniper-observability 0.5.0 and juniper-service-core 0.9.0, the next releases, are its first consumers.

---

## Release Summary

- **Release type:** PATCH
- **Primary focus:** release pipeline fix (no package code change)
- **Breaking changes:** NO
- **Package:** `juniper-logging` v0.1.1
- **Python:** `>=3.11`
- **Dependencies:** `juniper-config-tools>=0.1.0,<0.2.0` (stdlib-only)

---

## What's New

### Fixed

- **The TestPyPI install check no longer imports the package.** It installs with `--no-deps`, so juniper-config-tools, the package's one dependency since PR 1.3, is absent, and 0.1.0's `import juniper_logging` failed in publish run 52041572011. The check now reads the installed version from metadata and finds the package with `importlib.util.find_spec`, which runs none of its code, as ci-tools' and observability's checks do. The package's CI tests still import and test the built wheel (LR-73).

---

## Known Issues

- **Audit-file retention (ruling C11) is not implemented.** Custom mode's audit files grow until removed by hand.
- **TestPyPI also holds 0.1.0**, which PyPI does not. Install 0.1.1.

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-ml/blob/juniper-logging-v0.1.1/juniper-logging/CHANGELOG.md)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-logging_v0.1.1.md`
