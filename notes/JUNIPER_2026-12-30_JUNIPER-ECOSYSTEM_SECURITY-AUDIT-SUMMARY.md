# Juniper Ecosystem Security Audit: Public Summary

**Project**: Juniper (ecosystem-wide)
**Repository**: pcalnon/juniper-ml
**Author**: Paul Calnon (audit performed via Amp)
**License**: MIT License
**Date**: 2026-12-30
**Status**: Summary of a completed audit. The full report is private.
**Full report**: `notes/JUNIPER_2026-12-30_JUNIPER-ECOSYSTEM_SECURITY-AUDIT.md` in the private repository `pcalnon/juniper-k8s`

---

## 1. What this is

On 2026-12-30 the Juniper project ran a defensive security audit of all of its active repositories. This document says what was audited, how, and what the outcome was in outline. It does not describe any open weakness. The full report, which does, is kept in a private repository until the fixes ship (owner ruling of 2026-12-30).

The audit was read-only. It changed no code, configuration or setting, wrote no exploit or proof-of-concept code, and sent no request to a running service.

## 2. Scope and method

The audit covered 14 repositories at the head of their default branch: the ten public ones (juniper-cascor, juniper-data, juniper-data-client, juniper-cascor-client, juniper-cascor-worker, juniper-ml, juniper-canopy, juniper-deploy, juniper-recurrence, juniper-orchestrator) and four private ones. It also covered each repository's GitHub security settings and the project-specific configuration of the development host.

It built on the July audit plan, [`JUNIPER_2026-07-02_JUNIPER-ECOSYSTEM_STACK-SECURITY-AUDIT-PLAN.md`](JUNIPER_2026-07-02_JUNIPER-ECOSYSTEM_STACK-SECURITY-AUDIT-PLAN.md), which covered the containerized stack. This audit re-measured that plan's 22 findings and widened the scope to CI/CD and the supply chain, GitHub settings, Kubernetes, the repositories added since July, and development tooling.

Evidence came from four sources:

- Static measurement of each repository's default branch, by a script that prints one observed value per check.
- Reads of the GitHub API: security settings, rulesets, environments and open alerts.
- Scanner runs: bandit over shipped code, osv-scanner over the service lockfiles, and a credential-pattern scan over each repository's tracked files and full git history.
- Read-only observation of the development host.

Because nothing was exercised against a running service, every finding is read from code and configuration. That is the audit's main limit.

## 3. Outcome

| Measure | Result |
| --- | --- |
| July findings re-measured | 22 |
| Fixed since July | 4 (SEC-F04, SEC-F08, SEC-F10, SEC-F17) |
| Partly fixed | 5 |
| Still open | 10 |
| Strengths that still hold | 2 (SEC-F05, SEC-F09) |
| Not re-verified | 1 |
| New findings | 14: 3 High, 7 Medium, 3 Low, 1 informational |
| Critical findings | None |
| Live credentials in tracked files or git history | None found |

The new findings fall into these areas: deployment defaults, dependency freshness, development-tooling permissions, repository security settings, credential scope, supply-chain pinning, and uneven scanner coverage across the newer repositories. The service code itself produced the fewest findings.

## 4. Strengths verified

These are facts about public code and settings, and the hardening work keeps them.

- Shipped code in all 14 repositories contains no `shell=True`, `os.system`, `eval`, `exec`, `pickle.load`, `verify=False` or `allow_pickle=True`. Model snapshots are unpickled through allow-lists that fail closed, and every `torch.load` sets `weights_only=True`.
- API keys and CSRF tokens are compared in constant time.
- Every GitHub Action reference, 814 in all, is pinned to a full commit SHA. No workflow uses `pull_request_target` or `workflow_run`, and the default workflow token is read-only.
- Every repository's default branch requires signed commits, required status checks and a pull request, and blocks force pushes.
- Packages are published to PyPI by trusted publishing, with no stored token, behind an environment that requires a reviewer.
- Secrets at rest are encrypted with SOPS and age.
- Service images are built in multiple stages, run as a non-root user, and install from a lockfile. The compose stack publishes ports on loopback by default and refuses to start a service whose API key is missing.
- The orchestrator runs model-written code in a sandbox with no network, a cleared environment and no ability to push.

## 5. What happens next

The full report orders the hardening work in five waves, from settings changes that take minutes to design changes. Each fix lands as an ordinary pull request in the repository it concerns and cites its finding ID (SEC-F01 to SEC-F36). A finding's detail becomes public with its fix.

## 6. Reporting a vulnerability

Until each repository carries a `SECURITY.md`, report a suspected vulnerability privately to the repository owner through GitHub's private vulnerability reporting where it is enabled, and do not open a public issue for it.
