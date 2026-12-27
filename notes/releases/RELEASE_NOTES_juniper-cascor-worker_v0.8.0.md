# juniper-cascor-worker v0.8.0 Release Notes

**Release Date:** 2026-12-27
**Version:** 0.8.0
**Release Type:** MINOR

---

## Overview

`juniper-cascor-worker` v0.8.0 trains each remote candidate the way juniper-cascor's network asks. It applies the server's `candidate_weight_selection` (keep the weights of the candidate's best-correlation epoch, or those training left) and its candidate patience and convergence threshold. It reports each value it applied and advertises what it can apply, so the server sends a pool only to workers that will train it as asked, and refuses a result trained any other way. Before 0.8.0 every remote candidate kept its last weights and used juniper-cascor-model's default controls, whatever the network was set to.

> **Status:** BETA – the wire protocol is unchanged; `task_assign`, `task_result` and `register` gain optional keys that an older server ignores.

---

## Release Summary

- **Release type:** MINOR
- **Primary focus:** new features (candidate weight selection, candidate controls)
- **Breaking changes:** NO
- **Package:** `juniper-cascor-worker` v0.8.0, tag `v0.8.0` on pcalnon/juniper-cascor-worker

---

## What's New

### Added

- **The worker applies juniper-cascor's `candidate_weight_selection` and says so** (juniper-cascor-worker#261).
  - A `task_assign`'s `training_params` may carry `candidate_weight_selection`, `"best"` or `"last"`. **A task without
    it is trained as `"last"`**, which a server that does not send it expects. The value is passed to `CandidateUnit`
    explicitly, so the installed juniper-cascor-model's own default never decides it.
  - The `task_result` reports the value applied. A value the installed juniper-cascor-model cannot apply fails the task,
    and the server retrains the candidate locally.
  - `register` capabilities gain `candidate_weight_selection`, the values this worker applies: `("last", "best")` with
    juniper-cascor-model 0.2.0, `("last",)` with 0.1.1. juniper-cascor sends a pool to remote workers only when every
    registered worker lists the pool's value.
- **The worker applies juniper-cascor's candidate patience and convergence threshold** (juniper-cascor-worker#263).
  - `training_params` may carry `candidate_patience` and `candidate_convergence_threshold`, passed to `CandidateUnit`
    as `CandidateUnit__patience` and `CandidateUnit__convergence_threshold`. **A task without them is trained with the
    unit's defaults** (50 and 0.001).
  - The `task_result` reports each value applied. `register` capabilities gain `candidate_controls`, the keys this
    worker applies.

### Changed

- **Both locks pin juniper-cascor-model 0.2.0**, was 0.1.1, so the worker image applies `"best"`. 0.2.0's
  `requires_dist` equals 0.1.1's, so no other pin moves. The `>=0.1.1` floor in `pyproject.toml` is unchanged.

---

## Upgrade Notes

`pip install -U juniper-cascor-worker` moves an environment to 0.8.0. It does **not** move juniper-cascor-model off
0.1.1, because the floor stays `>=0.1.1`: such a worker advertises and applies `"last"` only, and its results equal
0.7.0's. To apply `"best"`, also run `pip install -U juniper-cascor-model` (0.2.0). The worker image ships 0.2.0.

The server side is juniper-cascor's `main` since juniper-cascor#837 (weight selection) and juniper-cascor#844
(controls); the next juniper-cascor release carries both. Against a released juniper-cascor (0.16.1 or earlier), which
sends neither key, a 0.8.0 worker trains as 0.7.0 did.

### Rollback Instructions

`pip install juniper-cascor-worker==0.7.0`. A juniper-cascor server that gates on capabilities then sends that worker
only pools set to `"last"` with the default controls, and trains the rest locally.

---

## Known Issues

- **A server pool set to `"best"` or to non-default controls trains locally while any connected worker is older than
  0.8.0**, or runs juniper-cascor-model 0.1.1 (for `"best"`). This is the gate working as designed.

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-cascor-worker/blob/v0.8.0/CHANGELOG.md)
- [GitHub Release](https://github.com/pcalnon/juniper-cascor-worker/releases/tag/v0.8.0)
- [PyPI](https://pypi.org/project/juniper-cascor-worker/0.8.0/)
- Pull requests: [juniper-cascor-worker#261](https://github.com/pcalnon/juniper-cascor-worker/pull/261), [juniper-cascor-worker#263](https://github.com/pcalnon/juniper-cascor-worker/pull/263), [juniper-cascor-worker#264](https://github.com/pcalnon/juniper-cascor-worker/pull/264) (version bump)
- Design: juniper-cascor `notes/JUNIPER_2026-12-24_JUNIPER-CASCOR_CANDIDATE-OBJECTIVE-AND-OPTIMIZER-METAPARAMETERS-DESIGN.md` §11.6 and §11.7
- Archive target: `notes/releases/RELEASE_NOTES_juniper-cascor-worker_v0.8.0.md`
