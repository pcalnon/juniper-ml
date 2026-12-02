# Suite report — lmu-equities-c1-confirmation-2015-2022

LMU x equities: confirmation of the frozen selection on C1 and C2 (2015-2022) through the service

Cells: 12 total, 12 succeeded, 0 degraded, 0 failed/other, 0 not run.

| cell | outcome | step_count | mean step (ms) | wall (s) | dataset.params.lookback | dataset.params.symbols | train | cv_r2 | cv_r2_std | n_windows | train_r2 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| c000-c393e8bd | succeeded |  |  | 40.209 | 32 | ['KO', 'HD', 'UNH', 'NEE', 'ORCL'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 100000.0, 'rff_features': 256, 'rff_gamma': 'median'} | -0.0016465584084099482 | 0.0015415135962956854 | 6890 | 2.1642730642312813e-05 |
| c001-17c0de4c | succeeded |  |  | 39.706 | 32 | ['KO', 'HD', 'UNH', 'NEE', 'ORCL'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 1.0, 'rff_features': 256, 'rff_gamma': 'median'} | -0.05973692060032585 | 0.028776278037606684 | 6890 | 0.0845057112684966 |
| c002-1871f275 | succeeded |  |  | 43.611 | 32 | ['KO', 'HD', 'UNH', 'NEE', 'ORCL'] | {'d': 16, 'theta': None, 'readout': 'linear', 'ridge': 'gcv'} | -0.04659075723088331 | 0.04741641219150617 | 6890 | 0.11731501851265924 |
| c003-39d66a97 | succeeded |  |  | 66.986 | 64 | ['KO', 'HD', 'UNH', 'NEE', 'ORCL'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 100000.0, 'rff_features': 256, 'rff_gamma': 'median'} | -0.0009328540038639587 | 0.0008119406614000914 | 6730 | 3.6772622371006314e-05 |
| c004-120cfaa7 | succeeded |  |  | 67.369 | 64 | ['KO', 'HD', 'UNH', 'NEE', 'ORCL'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 1.0, 'rff_features': 256, 'rff_gamma': 'median'} | -0.050922086360531485 | 0.02467370189080501 | 6730 | 0.0673629440115493 |
| c005-d953c3f0 | succeeded |  |  | 71.541 | 64 | ['KO', 'HD', 'UNH', 'NEE', 'ORCL'] | {'d': 16, 'theta': None, 'readout': 'linear', 'ridge': 'gcv'} | -0.044223788558225195 | 0.035783466976104114 | 6730 | 0.09581554624204192 |
| c006-54f96dd2 | succeeded |  |  | 40.08 | 32 | ['WMT', 'CSCO', 'MRK', 'HON', 'PEP'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 100000.0, 'rff_features': 256, 'rff_gamma': 'median'} | -0.0037472911719250933 | 0.005737175656342563 | 6890 | 9.13696212201387e-06 |
| c007-0c0c59c4 | succeeded |  |  | 40.453 | 32 | ['WMT', 'CSCO', 'MRK', 'HON', 'PEP'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 1.0, 'rff_features': 256, 'rff_gamma': 'median'} | -0.05854171247329574 | 0.040870092551103014 | 6890 | 0.06314871543014211 |
| c008-8ff09e9c | succeeded |  |  | 46.823 | 32 | ['WMT', 'CSCO', 'MRK', 'HON', 'PEP'] | {'d': 16, 'theta': None, 'readout': 'linear', 'ridge': 'gcv'} | -0.11155048088442307 | 0.16295829326542685 | 6890 | 0.08255020028670612 |
| c009-789ff286 | succeeded |  |  | 67.676 | 64 | ['WMT', 'CSCO', 'MRK', 'HON', 'PEP'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 100000.0, 'rff_features': 256, 'rff_gamma': 'median'} | -0.001840523197282984 | 0.002392811992547094 | 6730 | 1.856790228393912e-05 |
| c010-5e19004b | succeeded |  |  | 68.156 | 64 | ['WMT', 'CSCO', 'MRK', 'HON', 'PEP'] | {'d': 16, 'theta': None, 'readout': 'rff', 'ridge': 1.0, 'rff_features': 256, 'rff_gamma': 'median'} | -0.057761761108694465 | 0.04859656050000146 | 6730 | 0.05323438315524576 |
| c011-a6602bcd | succeeded |  |  | 70.583 | 64 | ['WMT', 'CSCO', 'MRK', 'HON', 'PEP'] | {'d': 16, 'theta': None, 'readout': 'linear', 'ridge': 'gcv'} | -0.12018478888290751 | 0.1831081300082128 | 6730 | 0.06917031016325781 |

## Gate inputs

**`wall_seconds` is DE-RATIFIED** — it absorbs plot rendering and stack bring-up, and enabling the
Grafana bridge alone moves it ~5%. It is kept for continuity only. The gated quantity is
**`step_count`** (work, compared exactly); **mean step duration** is reported and never gated,
because this host's own drift floor is 13–20.5%.

- **work invariant**: not countable — kind ['recurrence'] has no work counter
- **single workload**: NO — fingerprint ['048c882a77b5...', '2f0baa5440f6...', '351edf955c96...', '36755935e1cc...', '3d7825f4a17e...', '5c1755f3ca6f...', '8b784b121e21...', 'b1fa572505d5...', 'cd15a351c82d...', 'd22767899088...', 'ecee60ed0229...', 'ff2a97fae38d...']
- **reported instead**: n_epochs ['1'], stopped_reason ['converged'], n_windows ['6730', '6890'] — these are INPUT size and readout type, not work done, so they are reported and never gated.
