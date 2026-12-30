<!-- markdownlint-disable -->

# Changelog

All notable changes to `juniper-config-tools` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.2] -- 2026-12-29

A packaging patch. The API, the behavior and the wheel's code are unchanged.

### Fixed

- **The sdist carries the test suite's fixtures.** setuptools puts `tests/test*.py` in an sdist by default and
  nothing else from `tests/`, and the package had no `MANIFEST.in`. 0.1.1's sdist therefore shipped
  `tests/test_env_with_legacy_alias.py` without `tests/conftest.py` (its `clean_env` fixture) and `tests/__init__.py`:
  run from the unpacked sdist, 12 of the suite's 17 tests errored with `fixture 'clean_env' not found`. `MANIFEST.in`
  now includes every Python file under `tests/`, and the package's CI build job fails when the sdist lacks a tracked
  file under `tests/`. juniper-ci-tools 0.11.1 fixed the same gap in its own sdist (juniper-ml#3168).

## [0.1.1] -- 2026-11-04

A packaging patch. The API and behavior are unchanged.

### Fixed

- **The wheel now ships `py.typed`** (juniper-ml#1237, `APD-SVCCORE-008` /
  `APD-OBS-002`). The published 0.1.0 wheel carries no `py.typed` marker
  (its file list is `__init__.py`, `__main__.py`, `_env_aliases.py`,
  `_version.py` and the dist-info, checked against PyPI on 2026-11-04).
  Under PEP 561 a type checker therefore treats `juniper_config_tools` as
  untyped, and `env_with_legacy_alias` reads as `Any` in every consumer
  even though its source is fully annotated. The marker is now package
  data, and the classifiers include `Typing :: Typed`.

### Changed

- The repository-internal test and lint configuration only; no shipped
  code changed. pytest now runs with `--strict-markers` and
  `--strict-config` and refuses to autoload the `dash` and `playwright`
  plugins (juniper-ml#490), and Ruff governs the package (juniper-ml#508).
  The notes links in the README and the docstrings follow the 2026-07-04
  notes naming convention.

## [0.1.0] -- 2026-05-22

Initial release — Wave 0 of the
[juniper-config-tools PyPI migration plan](https://github.com/pcalnon/juniper-ml/blob/main/notes/JUNIPER_2026-05-22_JUNIPER-ML_CONFIG-TOOLS-PYPI-MIGRATION-PLAN.md).

### Added

- `juniper_config_tools.env_with_legacy_alias(new_name, legacy_name=None, default=None) -> str | None` —
  stdlib-only helper that reads an env var's canonical name first and
  falls back to a legacy alias while emitting one `DeprecationWarning`
  whose message names both env vars. Single public function in 0.1.0;
  multi-hop / variadic legacy aliases are deferred to a future minor.
- `python -m juniper_config_tools --version` module-form invocation
  (parity with sibling `juniper-ci-tools` / `juniper-doc-tools`
  packages). No other CLI in 0.1.0.
- 14 regression tests covering the four env-state branches × empty-
  string edge cases × `legacy_name=None` mode × public-import sanity
  × `stacklevel=2` filename attribution.
- MIT license, PyPI metadata, OIDC trusted-publishing release pipeline.

### Design notes

- **Stdlib-only by policy.** Runtime deps: none. Test deps: `pytest`,
  `pytest-cov`. This is a hard constraint: the package exists because
  `juniper-cascor-worker` cannot adopt `juniper-observability`
  (which requires pydantic) without breaking its
  `tests/test_no_pydantic_at_runtime.py` invariant.
- **Once-per-location warnings.** Uses Python's default warning filter
  (once per file:line) — callers in loops don't spam.
- **`stacklevel=2`** so warnings report the caller's filename, not
  the helper's internal location.
- **Narrow API on purpose.** Resist over-design on a single helper;
  add functions only when a real second consumer needs them.
