# Suite report — lmu-equities-c0-confirmation-mint

LMU x equities: mint the confirmation datasets C1-C3 (no crossval, no predict)

Cells: 9 total, 9 succeeded, 0 degraded, 0 failed/other, 0 not run.

| cell | outcome | step_count | mean step (ms) | wall (s) | crossval.enabled | dataset.params.lookback | dataset.params.symbols | outputs.save_model | predict.enabled | cv_r2 | cv_r2_std | n_windows | train_r2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c000-7850b548 | succeeded |  |  | 63.171 |  |  |  |  |  | -0.11049596534390668 | 0.04142671229957924 | 1346 | 0.11632826498677573 |
| c001-9d825201 | succeeded |  |  | 69.694 | False | 32 | ['KO', 'HD', 'UNH', 'NEE', 'ORCL'] | False | False |  |  | 6890 | 0.0845057112684966 |
| c002-5119022c | succeeded |  |  | 77.369 | False | 64 | ['KO', 'HD', 'UNH', 'NEE', 'ORCL'] | False | False |  |  | 6730 | 0.06736294401154919 |
| c003-b0415d58 | succeeded |  |  | 63.594 | False | 32 | ['WMT', 'CSCO', 'MRK', 'HON', 'PEP'] | False | False |  |  | 6890 | 0.06314871543014211 |
| c004-232e6cc8 | succeeded |  |  | 82.237 | False | 64 | ['WMT', 'CSCO', 'MRK', 'HON', 'PEP'] | False | False |  |  | 6730 | 0.05323438315524587 |
| c005-003a754d | succeeded |  |  | 67.257 | False | 32 | ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA'] | False | False |  |  | 6875 | 0.04144089214856339 |
| c006-577b91ee | succeeded |  |  | 68.38 | False | 64 | ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA'] | False | False |  |  | 6715 | 0.03234432429295209 |
| c007-5c9a4de6 | succeeded |  |  | 57.187 | False | 32 | ['JPM', 'XOM', 'JNJ', 'PG', 'CAT'] | False | False |  |  | 6875 | 0.04718874278485152 |
| c008-6cc7a564 | succeeded |  |  | 71.118 | False | 64 | ['JPM', 'XOM', 'JNJ', 'PG', 'CAT'] | False | False |  |  | 6715 | 0.05368019006879454 |

## Gate inputs

**`wall_seconds` is DE-RATIFIED** — it absorbs plot rendering and stack bring-up, and enabling the
Grafana bridge alone moves it ~5%. It is kept for continuity only. The gated quantity is
**`step_count`** (work, compared exactly); **mean step duration** is reported and never gated,
because this host's own drift floor is 13–20.5%.

- **work invariant**: not countable — kind ['recurrence'] has no work counter
- **single workload**: NO — fingerprint ['03b01732088c...', '205e71ca508f...', '2797b8f08afc...', '2deda8c78530...', '453e2ed07aeb...', '6769bffed4c3...', 'd0f2193ecd5c...', 'e417497fb5ec...', 'e8931fbda420...']
- **reported instead**: n_epochs ['1'], stopped_reason ['converged'], n_windows ['1346', '6715', '6730', '6875', '6890'] — these are INPUT size and readout type, not work done, so they are reported and never gated.
