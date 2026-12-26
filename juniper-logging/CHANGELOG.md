<!-- markdownlint-disable -->

# Changelog

All notable changes to `juniper-logging` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- The package scaffold (PR 1.1 of
  [the logging implementation plan](https://github.com/pcalnon/juniper-ml/blob/main/notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md)):
  a stdlib-only package with no runtime dependencies that exports
  `juniper_logging.__version__`, the `python -m juniper_logging --version`
  module-form invocation, the PEP 561 `py.typed` marker, an MIT license, and
  the CI (`ci-logging.yml`) and OIDC trusted-publishing (`publish-logging.yml`)
  workflows. The CI tests run against the built wheel, not the source tree
  (LR-73).
