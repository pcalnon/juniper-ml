# juniper-cascor-model v0.2.0 Release Notes

**Release Date:** 2026-12-27
**Version:** 0.2.0
**Release Type:** MINOR

---

## Overview

`juniper-cascor-model` v0.2.0 lets a caller choose which weights a trained candidate keeps: those of the epoch at which its correlation was highest, or those training left. A candidate's correlation can fall as well as rise between epochs, so the last weights are an arbitrary point of its path. The unit's own default stays the earlier behavior, so every caller that does not ask for the new rule gets the results it got from 0.1.1.

> **Status:** BETA – the import names and `train_detailed`'s signature and return are unchanged; `CandidateUnit` gains one keyword argument.

---

## Release Summary

- **Release type:** MINOR
- **Primary focus:** new feature (candidate weight selection), one logging fix
- **Breaking changes:** NO
- **Package:** `juniper-cascor-model` v0.2.0, tag `juniper-cascor-model-v0.2.0` on pcalnon/juniper-cascor

---

## What's New

### Added

- **`CandidateUnit__weight_selection`** (juniper-cascor#836). `"best"` returns the weights of the epoch at which the
  candidate's absolute correlation was highest; `"last"` returns the weights as training left them, bit for bit as in
  0.1.1. The correlation the unit reports is that of the weights it returns. Any other value raises `ValueError`.
  - **The unit's default is `"last"`** (juniper-cascor#837, decision W11, accepted by the Overtoad on 2026-12-26).
    juniper-cascor-worker 0.7.0 builds its units without the argument and accepts any juniper-cascor-model
    `>=0.1.1`, so a default of `"best"` would have changed that worker's results, under every server, without
    reporting it. juniper-cascor's network passes its own setting, whose default is `"best"`, explicitly.

### Fixed

- **A `LogConfig` logger's `.verbose()`, `.trace()` and `.fatal()` reach its handlers** (juniper-cascor#679). Every
  such call that its level admitted printed `--- Logging error ---` on stderr and lost the record. Each now emits
  through the `juniper` logger at its own level, naming the caller's line.

### Changed

- **The drift gate runs both ways**: it also fails when a module of an extracted directory exists in
  `juniper-cascor/src` alone, which would otherwise ship nowhere.

---

## Upgrade Notes

`pip install -U juniper-cascor-model` moves an environment to 0.2.0. A caller that does not pass
`CandidateUnit__weight_selection` trains exactly as under 0.1.1. A caller that wants the best epoch passes
`CandidateUnit__weight_selection="best"`.

juniper-cascor-worker 0.7.0 runs on 0.2.0 and keeps its candidates' last weights, as before; it cannot apply
`"best"`. juniper-cascor-worker 0.8.0 (next) reads the rule from the server, applies it through this argument, and
advertises the rules its installed model supports, so juniper-cascor sends a `"best"` pool only to workers that
apply it.

### Rollback Instructions

`pip install juniper-cascor-model==0.1.1`. A caller that passes `CandidateUnit__weight_selection` then fails with
`TypeError`; juniper-cascor-worker 0.8.0 checks the constructor and advertises `"last"` only.

---

## Known Issues

- **The unit's default (`"last"`) and the cascor setting's default (`"best"`) differ on purpose** (W11). A direct
  caller of `CandidateUnit` gets `"last"` unless it names the rule.

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-cascor/blob/juniper-cascor-model-v0.2.0/juniper-cascor-model/CHANGELOG.md)
- [GitHub Release](https://github.com/pcalnon/juniper-cascor/releases/tag/juniper-cascor-model-v0.2.0)
- [PyPI](https://pypi.org/project/juniper-cascor-model/0.2.0/)
- Pull requests: [juniper-cascor#836](https://github.com/pcalnon/juniper-cascor/pull/836), [juniper-cascor#837](https://github.com/pcalnon/juniper-cascor/pull/837), [juniper-cascor#841](https://github.com/pcalnon/juniper-cascor/pull/841) (version bump)
- Design: juniper-cascor `notes/JUNIPER_2026-12-24_JUNIPER-CASCOR_CANDIDATE-OBJECTIVE-AND-OPTIMIZER-METAPARAMETERS-DESIGN.md` §11 and §11.6
- Archive target: `notes/releases/RELEASE_NOTES_juniper-cascor-model_v0.2.0.md`
