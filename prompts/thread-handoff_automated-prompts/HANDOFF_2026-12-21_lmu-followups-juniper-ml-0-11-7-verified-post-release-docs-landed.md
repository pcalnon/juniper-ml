# LMU follow-ups: juniper-ml 0.11.7 is verified on PyPI, and its post-release docs are landed

PyPI serves juniper-ml 0.11.7 (2026-12-21 07:04Z, publish run 50733051882, the Overtoad's gate). It equals TestPyPI and
tag `v0.11.7` (`fd18f3d0`), and a new `[recurrence]` or `[all]` install resolves juniper-recurrence-client 0.4.0. Only
the Overtoad's decisions remain in this arc. **Merge approval** for this work arc was granted by the Overtoad. Cut no
release and approve no gate without the Overtoad's word.

**Written**: 2026-12-21 by Amp thread `T-01a2954b-667c-71ea-9b3a-ce30cfd95cd8`
(<https://ampcode.com/threads/T-01a2954b-667c-71ea-9b3a-ce30cfd95cd8>). It continued
`HANDOFF_2026-12-21_lmu-followups-rec-releases-verified-juniper-ml-0-11-7-at-pypi-gate.md` ("the predecessor"), whose
remaining-work items 2 and 3 this closes. Every `HANDOFF_*` file named here is in `prompts/thread-handoff_automated-prompts/`.

- **Durable copy**: the primary's `tmp/lmu-followups-20261204/s-amp-T-01a2954b/ml0117/`: `verify/` (the 0.11.7 verifier's
  real and control logs), `quickstart/` (the `[all]==0.11.7` dry-run reports on Python 3.12, 3.13 and 3.14) and
  `parent-agents/AGENTS.md.before-0117` (the parent `Juniper/AGENTS.md` before this edit).

## Status

| Item | Where | State |
|---|---|---|
| juniper-ml 0.11.7 on PyPI | `util/ad-hoc/2026-12-21_verify_juniper_ml_0_11_7_published.py` | 27 checks pass with `--resolve recurrence --resolve all`; the `--version 0.11.6` control fails exactly the 2 pin checks |
| `docs/QUICK_START.md` sample | this handoff's PR | 0.3.48: juniper-ml 0.11.7, juniper-recurrence-client 0.4.x; the three Pythons agree |
| Parent `Juniper/AGENTS.md` | `util/ad-hoc/2026-12-21_parent_agents_released_paragraph_0_11_7.py` | applied 2026-12-21; `--check` says every edit is at target |

## Remaining work (the Overtoad's decisions)

1. Upgrade `JuniperData` to juniper-data 0.18.0+.
2. The juniper-deploy image pin for juniper-recurrence 0.9.1.
3. ml#2831, ml#2945 and rec#248, left alone under R-Q1.
4. The worktree removals the predecessor lists.
5. Repoint row 1 of `prompts/latest-handoff-prompts/handoff_2026-12-12_latest-handoff-prompts-list-1.md` at this file.
6. The parent `Juniper/AGENTS.md` paragraph's "re-probed" date stays 2026-11-15 until the nine releases its
   parenthesis names are written up.

## Changed

- juniper-ml (this handoff's PR): this file, `CHANGELOG.md`, `docs/QUICK_START.md`,
  `util/ad-hoc/2026-12-21_verify_juniper_ml_0_11_7_published.py`,
  `util/ad-hoc/2026-12-21_parent_agents_released_paragraph_0_11_7.py`.
- Unversioned: the parent `Juniper/AGENTS.md` (`**Last Updated**`, the RELEASED paragraph's parenthesis, the
  meta-package bullet and its `[recurrence]` sub-bullet).

## Verify the state

```bash
curl -s https://pypi.org/pypi/juniper-ml/json | python3 -c 'import json,sys; print(json.load(sys.stdin)["info"]["version"])'   # 0.11.7
python3 -I util/ad-hoc/2026-12-21_verify_juniper_ml_0_11_7_published.py --version 0.11.7                                    # exit 0
python3 util/ad-hoc/2026-12-21_parent_agents_released_paragraph_0_11_7.py --check                                           # exit 0
```
