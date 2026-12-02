# Suite report — lmu-equities-c1-confirmation-2015-2022

LMU x equities: confirmation of the frozen selection on C1 and C2 (2015-2022) through the service

Cells: 12 total, 2 succeeded, 3 degraded, 7 failed/other, 0 not run.

| cell | outcome | step_count | mean step (ms) | wall (s) | dataset.params.lookback | dataset.params.symbols | train | cv_r2 | cv_r2_std | n_windows | train_r2 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| c000-c393e8bd | failed |  |  | 18.556 | 32 | ['KO', 'HD', 'UNH', 'NEE', 'ORCL'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 100000.0, 'rff_features': 256, 'rff_gamma': 'median'} |  |  |  |  |
| c001-17c0de4c | degraded |  |  | 18.671 | 32 | ['KO', 'HD', 'UNH', 'NEE', 'ORCL'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 1.0, 'rff_features': 256, 'rff_gamma': 'median'} |  |  | 6890 | 0.0845057112684966 |
| c002-1871f275 | degraded |  |  | 17.809 | 32 | ['KO', 'HD', 'UNH', 'NEE', 'ORCL'] | {'d': 16, 'theta': None, 'readout': 'linear', 'ridge': 'gcv'} |  |  | 6890 | 0.11731501851265924 |
| c003-39d66a97 | failed |  |  | 18.782 | 64 | ['KO', 'HD', 'UNH', 'NEE', 'ORCL'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 100000.0, 'rff_features': 256, 'rff_gamma': 'median'} |  |  |  |  |
| c004-120cfaa7 | torn_down_early |  |  | 19.318 | 64 | ['KO', 'HD', 'UNH', 'NEE', 'ORCL'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 1.0, 'rff_features': 256, 'rff_gamma': 'median'} |  |  |  |  |
| c005-d953c3f0 | failed |  |  | 18.26 | 64 | ['KO', 'HD', 'UNH', 'NEE', 'ORCL'] | {'d': 16, 'theta': None, 'readout': 'linear', 'ridge': 'gcv'} |  |  |  |  |
| c006-54f96dd2 | succeeded |  |  | 44.785 | 32 | ['WMT', 'CSCO', 'MRK', 'HON', 'PEP'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 100000.0, 'rff_features': 256, 'rff_gamma': 'median'} | -0.0037472911719250933 | 0.005737175656342563 | 6890 | 9.13696212201387e-06 |
| c007-0c0c59c4 | succeeded |  |  | 44.56 | 32 | ['WMT', 'CSCO', 'MRK', 'HON', 'PEP'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 1.0, 'rff_features': 256, 'rff_gamma': 'median'} | -0.05854171247329574 | 0.040870092551103125 | 6890 | 0.06314871543014211 |
| c008-8ff09e9c | degraded |  |  | 17.62 | 32 | ['WMT', 'CSCO', 'MRK', 'HON', 'PEP'] | {'d': 16, 'theta': None, 'readout': 'linear', 'ridge': 'gcv'} |  |  | 6890 | 0.08255020028670612 |
| c009-789ff286 | failed |  |  | 18.133 | 64 | ['WMT', 'CSCO', 'MRK', 'HON', 'PEP'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 100000.0, 'rff_features': 256, 'rff_gamma': 'median'} |  |  |  |  |
| c010-5e19004b | torn_down_early |  |  | 19.091 | 64 | ['WMT', 'CSCO', 'MRK', 'HON', 'PEP'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 1.0, 'rff_features': 256, 'rff_gamma': 'median'} |  |  |  |  |
| c011-a6602bcd | failed |  |  | 19.015 | 64 | ['WMT', 'CSCO', 'MRK', 'HON', 'PEP'] | {'d': 16, 'theta': None, 'readout': 'linear', 'ridge': 'gcv'} |  |  |  |  |

## Degraded cells

These cells trained, but a phase their config enabled did not complete. They are not counted as succeeded, and the suite exits non-zero.

- c001-17c0de4c: crossval failed: POST http://127.0.0.1:8261/v1/crossval: <urlopen error [Errno 111] Connection refused>; predict failed: POST http://127.0.0.1:8261/v1/predict: <urlopen error [Errno 111] Connection refused>; save_model failed: POST http://127.0.0.1:8261/v1/model/snapshots: <urlopen error [Errno 111] Connection refused>
- c002-1871f275: crossval failed: POST http://127.0.0.1:8260/v1/crossval: <urlopen error [Errno 111] Connection refused>; predict failed: POST http://127.0.0.1:8260/v1/predict: <urlopen error [Errno 111] Connection refused>; save_model failed: POST http://127.0.0.1:8260/v1/model/snapshots: <urlopen error [Errno 111] Connection refused>
- c008-8ff09e9c: crossval failed: POST http://127.0.0.1:8260/v1/crossval: <urlopen error [Errno 111] Connection refused>; predict failed: POST http://127.0.0.1:8260/v1/predict: <urlopen error [Errno 111] Connection refused>; save_model failed: POST http://127.0.0.1:8260/v1/model/snapshots: <urlopen error [Errno 111] Connection refused>

## Gate inputs

**`wall_seconds` is DE-RATIFIED** — it absorbs plot rendering and stack bring-up, and enabling the
Grafana bridge alone moves it ~5%. It is kept for continuity only. The gated quantity is
**`step_count`** (work, compared exactly); **mean step duration** is reported and never gated,
because this host's own drift floor is 13–20.5%.

- **work invariant**: not countable — kind ['cascor', 'recurrence'] has no work counter
- **single workload**: NO — fingerprint ['048c882a77b5...', '2f0baa5440f6...', '351edf955c96...', '36755935e1cc...', '3d7825f4a17e...', '5c1755f3ca6f...', '8b784b121e21...', 'b1fa572505d5...', 'cd15a351c82d...', 'd22767899088...', 'ecee60ed0229...', 'ff2a97fae38d...']
- **reported instead**: n_epochs ['1'], stopped_reason ['converged'], n_windows ['6890'] — these are INPUT size and readout type, not work done, so they are reported and never gated.
