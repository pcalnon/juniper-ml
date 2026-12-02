# Suite report — lmu-equities-c3-confirmation-2019-2026

LMU x equities: confirmation of the frozen selection on C3 (megacap5, sector5, 2019-2026) through the service

Cells: 12 total, 12 succeeded, 0 degraded, 0 failed/other, 0 not run.

| cell | outcome | step_count | mean step (ms) | wall (s) | dataset.params.lookback | dataset.params.symbols | train | cv_r2 | cv_r2_std | n_windows | train_r2 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| c000-9909e092 | succeeded |  |  | 48.749 | 32 | ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 100000.0, 'rff_features': 256, 'rff_gamma': 'median'} | -0.0022643006497400364 | 0.001642891688218009 | 6875 | 2.056439229269902e-05 |
| c001-4aaec7fd | succeeded |  |  | 49.625 | 32 | ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 1.0, 'rff_features': 256, 'rff_gamma': 'median'} | -0.07061423067439465 | 0.02959061933088918 | 6875 | 0.04144089214856339 |
| c002-3d0918c7 | succeeded |  |  | 49.648 | 32 | ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA'] | {'d': 16, 'theta': None, 'readout': 'linear', 'ridge': 'gcv'} | -0.06495590814753979 | 0.038340519367853626 | 6875 | 0.02492547899543307 |
| c003-57347371 | succeeded |  |  | 81.712 | 64 | ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 100000.0, 'rff_features': 256, 'rff_gamma': 'median'} | -0.003843600831546512 | 0.002147924179457782 | 6715 | 1.3051457195656369e-05 |
| c004-1b613295 | succeeded |  |  | 81.209 | 64 | ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 1.0, 'rff_features': 256, 'rff_gamma': 'median'} | -0.07464246805667951 | 0.02131231016697141 | 6715 | 0.03234432429295231 |
| c005-327cd75f | succeeded |  |  | 81.586 | 64 | ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA'] | {'d': 16, 'theta': None, 'readout': 'linear', 'ridge': 'gcv'} | -0.08357306547662154 | 0.04375136010034545 | 6715 | 0.024282792267314002 |
| c006-d9b812c5 | succeeded |  |  | 48.903 | 32 | ['JPM', 'XOM', 'JNJ', 'PG', 'CAT'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 100000.0, 'rff_features': 256, 'rff_gamma': 'median'} | -0.0006922504801150309 | 0.0007466453766559875 | 6875 | 1.797345625731417e-05 |
| c007-7b160d7a | succeeded |  |  | 48.88 | 32 | ['JPM', 'XOM', 'JNJ', 'PG', 'CAT'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 1.0, 'rff_features': 256, 'rff_gamma': 'median'} | -0.10159839407206808 | 0.061515547460090116 | 6875 | 0.04718874278485152 |
| c008-c5692dc0 | succeeded |  |  | 49.216 | 32 | ['JPM', 'XOM', 'JNJ', 'PG', 'CAT'] | {'d': 16, 'theta': None, 'readout': 'linear', 'ridge': 'gcv'} | -0.25055956923470013 | 0.2898776665904808 | 6875 | 0.024598072243386393 |
| c009-b5570643 | succeeded |  |  | 78.77 | 64 | ['JPM', 'XOM', 'JNJ', 'PG', 'CAT'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 100000.0, 'rff_features': 256, 'rff_gamma': 'median'} | -0.0008833073257884294 | 0.0010474494802822452 | 6715 | 2.9473443905692065e-05 |
| c010-72f71125 | succeeded |  |  | 79.442 | 64 | ['JPM', 'XOM', 'JNJ', 'PG', 'CAT'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 1.0, 'rff_features': 256, 'rff_gamma': 'median'} | -0.10775551678690314 | 0.06115330258937988 | 6715 | 0.05368019006879454 |
| c011-22e905af | succeeded |  |  | 79.864 | 64 | ['JPM', 'XOM', 'JNJ', 'PG', 'CAT'] | {'d': 16, 'theta': None, 'readout': 'linear', 'ridge': 'gcv'} | -0.3148238543068477 | 0.4267698336166032 | 6715 | 0.02866710309737741 |

## Gate inputs

**`wall_seconds` is DE-RATIFIED** — it absorbs plot rendering and stack bring-up, and enabling the
Grafana bridge alone moves it ~5%. It is kept for continuity only. The gated quantity is
**`step_count`** (work, compared exactly); **mean step duration** is reported and never gated,
because this host's own drift floor is 13–20.5%.

- **work invariant**: not countable — kind ['recurrence'] has no work counter
- **single workload**: NO — fingerprint ['15f285ff5e3d...', '2538d425dd8f...', '51afd9784ef9...', '5b5e2b7aaae9...', '61857f1dc8e5...', '702743e72546...', '746276ca1580...', '78b7f121c753...', '936f81f4fc3b...', 'ad4ebfb267d6...', 'd3c137cd6aa1...', 'e88662484939...']
- **reported instead**: n_epochs ['1'], stopped_reason ['converged'], n_windows ['6715', '6875'] — these are INPUT size and readout type, not work done, so they are reported and never gated.
