# Changelog

All notable changes to `juniper-service-core` are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.9.1] - 2026-12-30

### Changed

- **`start_service` writes a subprocess's output under the context's log directory by default, no longer under
  `$PWD/logs`** (LR-40; PR 3.6 of `notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`). With
  `JUNIPER_SERVICE_LOG_DIR` unset, `subprocess_<name>.log` goes to juniper-logging's default directory for
  `juniper-service-core`: `$XDG_STATE_HOME/juniper/juniper-service-core/logs` (`~/.local/state/...` when the variable
  is unset), or `~/Library/Logs/Juniper/juniper-service-core` on macOS. A host that started services from a checkout
  no longer gets a `logs/` directory there. `JUNIPER_SERVICE_LOG_DIR` still wins when set.
- **The juniper-logging dependency admits 0.2.x** (`juniper-logging>=0.1.1,<0.3.0`, was `<0.2.0`). The package uses
  juniper-logging's `AUDIT` level and its default log directory, and neither changes in 0.2.0, whose one change is
  `default_mode()`'s reading of "under systemd" (§1.2 of
  `notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`). The wider cap lets a service install
  juniper-service-core beside juniper-logging 0.2.x.

### Fixed

- **A log directory that cannot be created no longer stops `start_service`.** `mkdir` ran outside the handler that
  already covered a failed `open`, so an unwritable parent raised `OSError` out of `start_service`. The service now
  starts with its output discarded, and the launcher logs a warning, as it does when the file cannot be opened.

## [0.9.0] - 2026-12-27

### Changed

- **`workers.AUDIT_LEVEL` is juniper-logging's `AUDIT`** (LR-91; PR 1.5 of
  `notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`): the same value (25) and the same
  public name, now defined once for the ecosystem. juniper-service-core gains a dependency on juniper-logging
  (`>=0.1.1,<0.2.0`, stdlib-only; 0.1.0 reached TestPyPI only), imported only by the lazily loaded `workers` package, so the dependency-free
  top-level import still holds.

## [0.8.2] - 2026-12-26

### Fixed

- **`ConnectionRateLimiter` admits a new source `burst` times, not one fewer** (juniper-ml#3125). `allow` read `now`
  before it built a new source's `_TokenBucket`, whose dataclass default stamped `last_refill` with a later clock
  reading, so the first `consume(now)` saw a negative elapsed time and slightly fewer than `burst` tokens. At
  `burst_size=1` the first connection from every new source was refused (an immediate retry was admitted). The bucket
  is now stamped with the same `now`. juniper-cascor's own copy had the same bug (pcalnon/juniper-cascor#827).

## [0.8.1] - 2026-12-24

### Fixed

- **A worker that disconnects is logged as a disconnect, not as an unexpected error** (juniper-ml#3072). The
  `/ws/workers` message loop and its attachment-frame loop read with Starlette's raw `receive()`, which returns the
  peer's `websocket.disconnect` message instead of raising; the loop then called `receive()` again, and Starlette's
  `RuntimeError` reached the session's `except Exception`. So every disconnect was logged at `ERROR` (`Unexpected error
  in worker stream for <id>`, with a traceback), and one that came mid-result, where an attachment frame was due, was
  first logged as `Expected binary frame for <name>, got text`. Both loops now read through `_receive`, which raises
  `WebSocketDisconnect` on that message, so the session logs INFO `Worker <id> disconnected`. The cleanup is unchanged:
  it already ran in `finally`, requeuing the worker's tasks and deregistering it. Found by the stage 4 soak of
  `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md`, which logged 42 such `ERROR`s per
  run. `tests/test_worker_disconnect_is_not_an_error.py` drives both cases through Starlette's `TestClient`, since the
  scripted sockets of the other stream tests raise `WebSocketDisconnect` themselves.

## [0.8.0] - 2026-12-21

### Added

- **Four settings juniper-cascor needs before it can run on the shared worker pool** (stage 2 of the cascor
  worker-pool migration, `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md` rows 3, 12,
  14 and 19; the Overtoad's rulings Q5, Q9 and Q10 of 2026-12-20). New public API, so it ships in the 0.8.0 minor.
  - **`attach_worker_pool(admission=...)` (row 14).** An object with `async admit(websocket) -> bool` and
    `async release(websocket)`. The handler calls `admit` after the pool check and before `accept`; on a refusal it
    returns, and the hook has closed the socket. After an admit, `release` runs exactly once when the session ends, on
    every path. cascor caps its worker connections this way (SEC-F19 D4). The handler's session body moved into
    `_run_worker_session` so the reservation wraps all of it.
  - **`attach_worker_pool(endpoint=...)` (row 19).** The connection bucket the `ws_manager` counts the socket under,
    and the `connection_established` frame's `channel`. Defaults to `WORKER_WS_ENDPOINT` (`"worker"`); cascor sets
    `"workers"`, which its dashboards read. An empty name raises `ValueError`.
  - **`attach_worker_pool(max_total_binary_size=...)` (row 12).** The total attachment budget per result, a positive
    int; anything else raises `ValueError`. `None`, the default, keeps `_MAX_TOTAL_BINARY_SIZE` (100 MiB), read at
    each result.
  - **`WorkerCoordinator.collect_round_results(timeout)` and `RoundResult` (row 3).** Waits as `collect_results` does
    and returns `RoundResult(round_id, task_id, result)` for each accepted result; `round_id` is the round of the task
    the coordinator dispatched, recorded at `submit_result` from the task, never a round the worker sends.
    `collect_results` now returns the same results' `result`s. `RoundResult` is exported from
    `juniper_service_core.workers` and the package root.
  - Tests: `tests/test_worker_pool_settings.py` (new; fourteen of its sixteen cases fail on the previous code, and
    two are controls for the defaults).

- **`WebSocketManager.promote_to_active` takes a keyword-only `replayed_through` and returns a
  `bool`.** This is new public API on an exported class (`WebSocketManager` is in
  `juniper_service_core.__all__`), so the release carrying it is a minor, 0.8.0, not a patch: the
  convention 0.7.0 followed for `release_worker_tasks` (SemVer's §7 is stated for 1.0.0 and later,
  and its §4 leaves 0.y.z free). `replayed_through` is the last seq the resuming client holds. The
  call sends every buffered frame above it, exactly as the live fan-out sent it, and repeats until
  none is left. It then activates the socket in the same hold of the manager's lock as that last
  check, with no `await` between them.
  - It returns `False` when continuity cannot be kept: a frame the client still needs was evicted
    from the replay buffer (or replay is disabled), a send failed, or the socket was disconnected
    or closed meanwhile. The socket is then not promoted. The caller closes it and, as for any
    pending socket, calls `disconnect()`, which releases its connection and per-IP slots.
  - A negative cursor is read as 0. Without `replayed_through` the promotion is unconditional, as
    before, and returns `True` (it returned `None`).
  - A service that composes its own resume flow on this manager should pass the cursor. The
    guarantee assumes every `broadcast()` runs on the manager's event loop (another thread must
    use `broadcast_from_thread`) and that each socket is promoted once.

- **`PendingTask.fast_reclaims` and `WorkerCoordinator.release_refused_result`** (R53-F1; the Overtoad's rulings
  S23-Q1 and S24-Q1). New public API on two exported classes, so it ships in the 0.8.0 minor with the rest.
  `fast_reclaims: int = 0` is a new last field, with that default, on the `PendingTask` dataclass: the times the
  task was freed and requeued after a refused result in its round. Every task a round submits starts at 0. A
  `PendingTask` constructed without it is unaffected, but `dataclasses.asdict` and `astuple`, positional matching
  (`__match_args__`) and equality now include it, so two otherwise equal tasks differ once one has been reclaimed.
  `release_refused_result(worker_id, task_id)` frees the worker and requeues its task after a refused result that
  names the task the worker holds, capped at `_MAX_FAST_RECLAIMS` (1) per task per round, and returns the number
  of tasks requeued (0 when the result names no task or another task, or the task's one reclaim this round is
  spent). The behavior is R53-F1's entry under Changed.

### Changed

- **The worker pool's releases take juniper-cascor's key and a shared cap** (stage 2 of the cascor worker-pool
  migration, `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md` rows 4, 8 and 18 and
  §4.3; the Overtoad's rulings Q3, Q4 and Q7 of 2026-12-20).
  - **`release_refused_result` is keyed on cascor's terms (row 18).** It requeues only the task the result names, and
    only while the coordinator has that task assigned to the worker and the worker's registry slot holds it or nothing.
    Before, it requeued every unfinished task the coordinator had assigned to the worker, whatever the slot held. The
    two agree while the coordinator and the registry do.
  - **The soft aborts go through it (row 4).** A text frame where an attachment belongs and an attachment over the
    per-frame cap now call `release_refused_result(worker_id, msg.get("task_id"))`: keyed and capped like R53-F1. A
    result that names no task, or a task the worker no longer holds, leaves the worker on its task until the sweep.
    Before, both aborts called `release_worker_tasks(worker_id, free_worker=True)` every time.
  - **A parse reject spends the same cap (juniper-cascor#792).** `submit_result` requeues a result `parse_result`
    rejects at once only while `PendingTask.fast_reclaims` is below `_MAX_FAST_RECLAIMS` (1), and spends it; past it
    the task stays with its busy worker until the sweep, a new round or `cancel_round()`. Before, every reject was
    requeued at once. juniper-cascor has the same cap since juniper-cascor#803.
  - **`WorkerCoordinator.handle_worker_disconnect(worker_id)` (row 8).** New public API, so it ships in the 0.8.0
    minor. It requeues every unfinished task the coordinator assigned to the worker and deregisters it in one hold of
    the coordinator lock, then drops its send callback, and returns the number requeued. The stream's `finally` calls
    it; before, it released under the lock and deregistered after.
  - `release_worker_tasks` keeps its signature; the stream no longer calls it.
  - Tests: `tests/test_worker_release_is_keyed_and_capped.py` (new; ten of its twelve cases fail on the previous code,
    and two are controls). `tests/test_refused_result_frees_the_worker.py`'s docstring.

- **Four of juniper-cascor's worker-pool behaviors come to the shared pool** (stage 2 of the cascor worker-pool
  migration, `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md` rows 9, 10, 11 and 20; the
  Overtoad's ruling Q2 of 2026-12-20). Each was cascor's, and each makes the shared pool keep a worker it used to lose
  or lose time on.
  - **A failed `task_assign` send is rolled back at once (row 9).** `_try_dispatch_task` catches an exception from
    `send_json` or `send_bytes` and calls the new `WorkerCoordinator.requeue_after_dispatch_failure(worker_id, task_id)`:
    the task goes to the tail of the queue, the worker is freed when its registry slot still holds that task, and the
    session goes on. A task that is gone, finished or no longer assigned to the worker is left alone, and the method
    returns the number of tasks requeued (1 or 0). It is new public API on an exported class, so it ships in the 0.8.0
    minor. Before, the exception ended the session, and the stream's `finally` requeued and deregistered.
  - **An orphaned queue id costs nothing (row 10).** `get_next_assignment` drops a queue id whose task is gone, logs a
    WARNING, and tries the next one, so the task behind it goes out in the same call. Before, the call returned `None`
    after dropping one id. The registry is still asked about the task it finds, so a busy worker is still refused.
  - **A message that is not a JSON object is answered and the session goes on (row 11).** The message loop sends
    `error` `Message must be a JSON object` and reads the next frame. Before, `msg.get` raised `AttributeError` and
    the session ended.
  - **A session's end drops the worker's anomaly history (row 20).** The stream's `finally` calls
    `clear_worker(worker_id)` on the coordinator's anomaly detector when it has one, so the history cannot grow
    across churn and a recycled id cannot inherit it. `AnomalyDetector.clear_worker` existed and nothing called it.
  - Tests: `tests/test_worker_stream_keeps_the_session.py` (new) and `tests/test_orphan_queue_id_is_dropped.py`, whose
    first case now asserts the same-call dispatch. Each fails on 0.7.2's code.

- **`create_app` switches FastAPI's native telemetry off.** FastAPI 0.142 added OpenTelemetry
  instrumentation (tracing, metrics, logs and operation spans), on by default, and the factory passed
  no `telemetry=`. On FastAPI 0.142 or later an app it built stayed dormant only until something
  registered an OpenTelemetry provider, or (`auto_configure`) an OTLP endpoint was set; from then it
  would instrument itself beside the service's own observability: Sentry, Prometheus and
  juniper-observability's logging. It now passes `telemetry=` with `tracing`, `metrics`, `logs`,
  `operation_spans` and `auto_configure` all `False`, as juniper-data (juniper-data#454),
  juniper-cascor and juniper-canopy do. Below 0.142 the keyword is not a parameter and FastAPI keeps
  it in `app.extra`, so nothing changes there.
  - **A consumer can no longer opt in.** `create_app` takes no parameter for it, and from 0.143 the
    explicit `auto_configure: False` also overrides an operator's `FASTAPI_OTEL_AUTO_CONFIGURE=true`,
    which only sets the default. The one consumer, juniper-recurrence, uses no OpenTelemetry; a
    service that needs FastAPI's telemetry would need a new parameter.
  - juniper-recurrence builds its app with `create_app`. Its lock pins FastAPI 0.141.1, but its
    floor, `fastapi>=0.110`, is uncapped, so the next regeneration of that lock would have crossed
    0.142 with every switch on.
  - `tests/test_app.py`'s new `test_fastapi_native_telemetry_is_off_on_every_fastapi` reads
    `app._telemetry` where FastAPI has it and `app.extra["telemetry"]` below 0.142. It sets
    `FASTAPI_OTEL_AUTO_CONFIGURE=true` first, because from 0.143 an omitted `auto_configure` takes
    its default from that variable. So it runs on every FastAPI the floor admits, and fails when any
    switch is dropped or turned on.

- **`training_stream_handler` needs a manager whose `promote_to_active` accepts `replayed_through`
  and returns `True` on success.** A resume answered `resume_ok` now promotes through it, and is
  closed 1011 when that returns a false value or raises. A `WebSocketManager` subclass that
  overrides `promote_to_active`, or a stand-in on `app.state.ws_manager`, must be updated. One that
  returns `None` aborts every resume that reaches `resume_ok` with 1011. One without the keyword
  raises `TypeError`, which also aborts it (see Fixed), and the WARNING names the `TypeError`.
  Neither answers `resume_failed`, so a client that reconnects and resumes is closed the same way
  each time, until its seq has left the buffer when it reconnects.

- **The manager now closes a socket registered with `connect()` when a broadcast send to it fails
  or times out** (the Fixed entry "A socket a broadcast drops is closed 1011"). Through 0.7.2 it
  only forgot such a socket. A service's own handler that serves one must expect the close: a
  `receive_text()` it starts afterwards raises Starlette's `RuntimeError`, not
  `WebSocketDisconnect` (one already in progress still completes with the peer's next frame).
  Such a handler must stop calling `receive_text()` once `application_state` is `DISCONNECTED` and
  read with `receive()` until `websocket.disconnect`, as `/ws/training`'s receive loop now does.
  None of the shipped handlers registers a socket with `connect()`.

- **A socket registered with `connect()` that a broadcast drops keeps its connection and per-IP slots
  until the service's handler calls `disconnect()`** (the Fixed entry "The three WebSocket gaps
  beside the broadcast drop-and-close are fixed"). Through 0.7.2 the drop released them
  itself. A service's own handler calls `disconnect()` when it ends, as the shipped handlers do in
  their `finally`; one that left that to the drop now holds a dropped socket's slots until it does.
  None of the shipped handlers registers a socket with `connect()`.

- **`/ws/training` answers a resume frame as juniper-cascor does: juniper-cascor#754's four cursor rules**
  (the Overtoad's rulings of 2026-11-12, "Match cascor's resume answers", and of 2026-11-13, "Four rules + shared
  table" and, for a negative cursor, "Read as 0"). Driven over a real WebSocket, the two copies answered 131 of
  240 (frame, state) cases differently; now none do.
  - A `data` that is not an object is `resume_failed` `malformed_resume`. It raised `AttributeError`, which the
    handshake's broad `except` turned into a fresh connect with no reply.
  - A `last_seq` that is not a plain integer (a float, `NaN`, `Infinity`, a boolean, a string, a list, an
    object) is `malformed_resume`, checked before `server_instance_id`. A float, a boolean, `NaN` or `Infinity`
    was answered by its numeric value (with seqs 1-5 buffered, `2.5` replayed from seq 3, and `NaN` and `Infinity`
    were `resume_ok` with nothing replayed), and the others, unless replay was disabled (then `out_of_range`),
    raised: a fresh connect with no reply.
  - A negative `last_seq` is read as `0`, as `promote_to_active`'s catch-up already read it. It was `resume_ok`
    on an empty buffer and `out_of_range` once anything was buffered, seq 1 included.
  - **`WebSocketManager.replay_since` raises `ReplayOutOfRange` for a `last_seq` above the last seq numbered**
    (`Requested seq N is above the last seq numbered, M`), where, with seqs buffered, it returned `[]`. A resume with such a cursor
    is `out_of_range` and a fresh snapshot instead of `resume_ok` with nothing replayed, after which a broadcast
    made before the socket went live with a seq at or below the claimed cursor was never sent to it.
    `promote_to_active(..., replayed_through=...)` with such a cursor returns `False` and leaves the socket
    pending; the handler never passes one, since its handshake has checked the cursor first.
  - **One table of frames and answers, tested on the wire in both repositories.**
    `tests/fixtures/ws_resume_answers.json` holds 60 resume frames and the reply frames a client reads in four
    server states. `tests/test_websocket_resume_answer_table.py` serves the package's app with uvicorn on a loopback port and
    drives all 240 cases with the `websockets` client; the `[test]` extra gains both. juniper-cascor holds the
    same bytes at `src/tests/fixtures/ws_resume_answers.json` and drives its own app against them, and
    juniper-ml's `tests/test_ws_resume_answer_table_drift.py` compares the two copies. A new `MANIFEST.in` puts
    `tests/fixtures/` in the sdist beside the test that reads it; the wheel still holds no tests.
  - **Tests**: `tests/test_websocket_resume_continuity.py` gains 23 cases (juniper-cascor's 20, two for the
    order of the checks, and one that pins `replay_since` itself still raising for a negative cursor, which only
    the handshake reads as `0`), and `test_replay_since_returns_exactly_the_tail_after_every_cut_point` now
    expects the two cursors past the newest seq to raise. Against the code before this change, that test, 20 of
    the 23 (the other three are controls) and 131 of the 240 table cases fail.

- **A worker result refused for its attachments frees its worker and requeues its task when it names that task,
  once per task per round** (R53-F1: the Overtoad's rulings S23-Q1, 2026-12-12, "Keyed + one retry", and S24-Q1,
  2026-12-13, "Wait, like an unknown id", on the first follow-up of ruling 53 in section 8 of
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`). Two refusals left the task with its
  worker until the reassignment sweep (`task_reassignment_timeout`, 120 s by default), so the dispatch after the
  refusal sent nothing (juniper-ml#2788 pinned that): more than `_MAX_ATTACHMENTS` names, and attachments over
  `_MAX_TOTAL_BINARY_SIZE`. Each now calls `release_refused_result`. When the result names the task the worker
  holds, the worker is freed (`tasks_failed` increments) and the task goes to the tail of the queue, so that
  dispatch hands the worker the next task.
  - **Keyed.** A refused result that names another task (a late copy of a task the round boundary dropped, a task the
    sweep took back, another worker's, a finished one) frees nothing. Freeing unconditionally, as the oversize-frame
    abort does, took back the worker's current task on such a late copy: the worker, which already had that
    `task_assign`, computed it twice, and with another task queued its genuine result was refused (measured through
    the `/ws/workers` handler).
    A refused result that names no task frees nothing either (ruling S24-Q1): it cannot be told from such a late
    copy, and freeing on it took back the current task the same way (measured after a round end and after a sweep).
  - **A missing or unknown `task_id` still waits.** `submit_result` does not call the release: a `task_result` with
    no `task_id` (absent or `null`), or with a `task_id` of no task, is rejected without freeing
    (`Result for unknown task`), as before, and juniper-ml#2788's pin of that stays as it was. Freeing on an unknown
    id fails seven existing tests (round-boundary, busy-refusal and unknown-id ones, and
    `tests/test_t2_worker_coordinator.py`'s unknown-and-duplicate test), for the same reason.
  - **Capped.** One such reclaim per task per round (`PendingTask.fast_reclaims`, `_MAX_FAST_RECLAIMS` = 1). A second
    refusal of the same task leaves it with its worker until the sweep, as before. Without the cap a result that is
    refused every time went back to the same worker after each refusal for as long as the round lasted (200
    re-dispatches in 200 refused results through the `/ws/workers` handler; the cap allows 1).
  - **Unchanged.** The per-frame oversize abort, the text-for-bytes abort and a `parse_result` of `None` keep their
    unconditional requeue, with no key and no cap: no ruling covers them, and a result refused there every time is
    re-dispatched after each refusal. A duplicate result never frees (`tests/test_duplicate_result_keeps_the_next_task.py`).
    No Juniper consumer imports the worker pool (juniper-cascor runs its own fork), so no consumer is affected.
  - **Tests**: `tests/test_refused_result_frees_the_worker.py` (4 cases) replaces two of #2788's three pins of the
    hold with their inverse (too many names and an over-budget sum, each naming the held task) and pins a next
    round's own reclaim and frames ignored after a refusal. `tests/test_refused_result_keeps_the_task.py` (30 cases,
    rewritten) keeps #2788's third pin as it was (no `task_id`, and an unknown one) and adds a result with no
    `task_id` refused twice and then swept, an attachment refusal that names no task, a falsy `task_id`, a refused
    result naming a late copy, a finished task and a garbled id, a second refusal waiting for the sweep, another
    worker's task, and the release called with no id, a falsy id or an unhashable one.
    `tests/test_release_holds_the_coordinator_lock.py` gains `test_a_refused_results_release_runs_inside_one_section`:
    the key check, the cap, the count and the release run in one section of the coordinator lock. One-line mutants
    of the key check, the cap, the count, its per-round reset, the lock and both stream calls are each killed by
    them. Carried with them: `tests/test_failed_result_frees_the_worker.py` (juniper-ml#2820) and
    `tests/test_numeric_success_is_a_result.py` (juniper-ml#2825), their docstrings corrected.

### Fixed

- **A `fit` that returns while the run is paused settles `COMPLETED` instead of wedging the
  lifecycle** (the "paused-fit wedge" in §4 of
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`; Overtoad ruling "Fix
  now", 2026-11-08). Pause is cooperative: `ServiceLifecycleManager`'s event sink waits at the
  model's next event. A pause that arrives after the model's last event, or during a `fit` that
  emits none, is never waited on, so `fit` returns while the machine is still `PAUSED`.
  `_train_thread_target` then called `mark_completed()`, which accepts only `STARTED`, ignored the
  refusal, and wrote `monitor.status` `completed`. The machine stayed `PAUSED` with no training
  thread behind it and `training_active` true, so every start was refused. A resume moved it to
  `STARTED`, still with no thread, and every start with data stayed refused (HTTP 409,
  `Training cannot be started: Training already in progress`; a start without data is a 400) until
  a stop or reset. Every release that ships the manager has it, 0.2.0 through 0.7.2.

  The thread now releases the pause with `RESUME`, the transition `resume_training` uses, then
  records the completion: status `COMPLETED`, phase `idle`, `paused_phase` cleared, the pause gate
  set. A resume afterwards is a 409, because nothing is paused, and a start runs a new `fit`, as
  after any completed run. A stop that races the completion still settles `STOPPED`, and a resume
  that lands before `fit` returns still completes the same run. A `fit` that raises while paused
  still settles `FAILED`, and now releases the pause gate too: left closed, it held a later direct
  `run()` on the same manager at its first event.

  **`LifecycleStateMachine` is unchanged.** `mark_completed` still refuses `PAUSED`, as cascor's
  machine does; only its docstring now says why that is safe. juniper-cascor's own manager follows
  the same pattern (its `_run_training` calls `mark_completed()` without releasing a pause), but it
  does not use this manager, so this change does not reach it.
- **The training thread settles only a run it still owns.** A stop is seen at `fit`'s next event,
  and a start sent before then clears it, so the stopped run's `fit` keeps running beside the new
  run. When that `fit` ended, its thread settled whatever run was current: its return marked a
  running new run `COMPLETED` while that run's `fit` was still training, after which a third start
  was accepted beside it; its exception marked the new run `FAILED`; and a thread that had seen
  the stop but was still unwinding when a start landed wrote `monitor.status` `stopped` over the new
  run's context. Every settle branch of `_train_thread_target` is now guarded by
  `self._thread is threading.current_thread()`. The run's result (`_last_result`, a private field
  nothing reads yet) is recorded under the same guard, so a stopped run's result is no longer
  recorded, unless a refused start has cleared its stop. Without the guard, the pause release above
  would also have let a stale return resume a newer paused run and complete it mid-`fit`.

  The overlap itself remains: the stopped run's `fit` still runs to its end, and its events still
  pass through the shared sink: a `phase_change` sets the new run's phase, and a `training_end` sets
  `monitor.status` `ended` while the new run trains. The pause gate is shared too, so the release
  on a paused completion or failure also wakes a stopped run's `fit` that is waiting at it, and a
  start is then accepted beside that `fit`; after a paused completion, 0.7.2's wedge had kept it
  waiting. The Overtoad has ruled that the stop-then-start race behind both gets
  its own fix, in its own PR (§8, ruling 11 of
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`).
- **Tests**: `tests/test_lifecycle_paused_fit_return.py` (11 tests) pins both entries. With
  `manager.py` reverted to 0.7.2's, 9 of them fail and the other 829 tests of the suite pass:
  nothing else covered these paths. Nine mutants of `manager.py` (juniper-ml's
  `util/ad-hoc/2026-11-08_paused_fit_wedge_mutation_check.py`: the fix reverted, each new step or
  guard removed or replaced, the result recorded outside the guard, and the existing stop guard
  removed) are each killed by this file and by no other test.
- **A start sent while a stopped run's `fit` is still running is refused, so that `fit` sees its
  stop** (the stop-then-start race; §8, ruling 11 of
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`, "Fix all four now").
  The ruling names the defect, not a mechanism; the refusal is this change's choice, and the
  Overtoad's ruling of 2026-11-12 accepts it (that record's next update adds it to its §8). A stop is
  seen at `fit`'s next event, and a `fit` that emits no events runs until it returns.
  `start_training` cleared the stop, so a start sent before then canceled it: the stopped run's
  `fit` ran on beside the new run, on the same model, and its events went through the shared sink
  into the new run (a `phase_change` set its phase, an `epoch_end` landed in its history, a
  `training_end` set `monitor.status` `ended`). The ownership guard of juniper-ml#2531 fenced only
  the settle, and that change's paused-completion and failure releases woke such a `fit` if it was
  waiting at the shared pause gate, after which a start was accepted beside it. Every release that
  ships the manager accepts that start, 0.2.0 through 0.7.2.

  `start_training` now raises `RuntimeError("The stopped run's fit is still running (a stop takes
  effect at its next event)")` while the previous training thread is alive with the stop pending,
  before it touches the dataset, the stop, the pause gate or the monitor. Over HTTP that is a 409,
  `Training cannot be started: The stopped run's fit is still running (a stop takes effect at its
  next event)`; the route has merged the request's `params` and `epochs` into the parameter store
  by then, as it does before every start. The stop stays set, so that `fit` unwinds at its next
  event and none of its later events lands; once its thread has ended, the start is accepted and
  runs alone. A reset holds a start back as a stop does, and so does `RESUME_READY`, `INVESTIGATING`
  or `REPLAYING` entered after the stop (a snapshot load in that window is itself refused now: the
  entry on a snapshot load or an attach after a stop, in this section). A run that settled itself
  (`COMPLETED` or `FAILED`) holds no start back while its thread exits, and a thread that ended
  without settling holds none back either. `LifecycleStateMachine` and the routes are unchanged,
  and the ownership guard of juniper-ml#2531 stays, as a second line of defense.

  **What it costs.** The refusal lasts as long as the stopped `fit` does. A `fit` that does not
  end at its next event (it emits none, it hangs, or the model catches the interrupt and carries
  on) holds every start back until it returns or raises. `reset` does not unblock it, `attach_model`
  is refused while it runs (the entry on a snapshot load or an attach after a stop, in this section),
  `get_status()` reads `STOPPED` with `training_active` false and has no field for it, and
  short of that `fit` ending only a restart of the process clears it. On 0.7.2 the same start was
  accepted and ran beside that `fit`. A wait could not have replaced the refusal: the stopped
  thread needs the manager lock to settle, so a wait has to release the lock and check again, and
  a `fit` with no events outlasts any bound.

  **Not covered, and not fixed here.** The check reads the thread `start_training` launched and a
  stop that is still pending. A `fit` driven by a direct `run()` on another thread is outside it,
  as it is outside `is_active()`: a start beside it is still accepted. Two more gaps were left by
  this change and are closed by the entry on a snapshot load or an attach after a stop, in this
  section (ruling 23): a run that a leftover replay session's `stop` reset without setting the
  stop was outside the check too, and after a stop, `load_snapshot`, `resume_from_snapshot`,
  `start_replay` and `restore_for_retrain` were still accepted while the stopped `fit` ran, so
  that `fit`'s thread settled over the loaded state when it ended.
- **Tests**: `tests/test_lifecycle_stop_then_start.py` (13 tests) pins it. With `manager.py`
  without the refusal, 11 of them fail at the start that should be refused (the three after-a-load
  tests, since they first assert the load's refusal, fail at the load, which that `manager.py`
  accepts); the other 2 are controls. Five tests of `tests/test_lifecycle_paused_fit_return.py` (the four
  `test_a_stopped_runs_*` tests and `test_only_the_run_that_completes_records_its_result`) started
  a newer run beside a stopped `fit`, which is now refused. They clear the stop first
  (`_start_beside_the_stopped_fit`), rebuilding that interleaving, and still pin the ownership
  guard. Twelve mutants of `manager.py` (juniper-ml's
  `util/ad-hoc/2026-11-09_flood4r2_n2_mutation_check.py`: the fix reverted, the refusal removed,
  each half of its condition dropped, the refusal limited to a `STOPPED` machine, the check moved
  before the lock is taken, after the dataset write or after the stop is cleared, and four mutants
  of the ownership guard and result recording of juniper-ml#2531) are each killed by the suite.

- **A snapshot load or an attach sent while a stopped run's `fit` is still running is refused, and
  a replay session now ends with the `REPLAYING` state it belongs to** (the "Lifecycle races beside
  N-2"; ruling 23 in §8 of `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`).
  Both keep the design of the stop-then-start refusal (ruling 19, "Accept the 409"); there is no new
  mechanism. 0.7.2 has both defects: its loads, `attach_model`, `start_replay`, `replay_control` and
  `stop_replay` are the same code.
  - **The stop-then-load race.** `load_snapshot`, `resume_from_snapshot`, `start_replay`,
    `restore_for_retrain` and `attach_model` required only an inactive machine, so after a stop or
    reset they were accepted while the stopped run's `fit` was still running. No second `fit` ran,
    but that `fit`'s thread still owned the run, and when the `fit` ended it settled over what was
    loaded: `monitor.status` `stopped` over `investigating`, `resume_ready` or `replaying`; `failed`,
    with the `fit`'s `error`, when it raised instead of unwinding; and an event already inside the
    sink when the stop landed was folded into the restored history (two rows where the snapshot held
    one). The four loads (through `_load_snapshot_model`) and `attach_model` now make the check
    `start_training` makes, through one private helper the three share
    (`_refuse_while_a_stopped_fit_runs`), after their `is_active()` check and before they touch
    anything: `RuntimeError("The stopped run's fit is still running (a stop takes effect at its next
    event)")`, which `POST /v1/snapshots/{id}/restore`, `/resume`, `/retrain` and `/replay` answer as
    a 409 with that text as the detail. Once that thread has ended, the same call is accepted and
    what it loads stands.
  - **A leftover replay session's `stop` reset a running run.** Only `reset`, `shutdown`, another
    `start_replay` and the replay's own stop ended a replay session, so it survived a `restore`,
    `resume` or `retrain` load. After a `retrain` or a `resume` a run could start while it was open,
    and its `stop` (`replay_control("stop")`; `POST /v1/snapshots/{id}/replay/control` with
    `"action": "stop"`) reset the machine to `STOPPED` without setting the stop while that run's
    `fit` was still running, so the next start was accepted beside it: two `fit` calls on one model.
    Its `seek` and `play` pushed replay frames into the live frame sink (the `/ws/training`
    fan-out) during the run, and after a `restore` its `stop` moved `INVESTIGATING` to `STOPPED`.
    Every load now ends any replay session once the snapshot has loaded (a load that fails before
    that, such as an unknown id, leaves it), so a session exists only while the machine reads
    `REPLAYING`, where no run can start; `replay_control` after a `restore`, `resume` or `retrain`
    raises `No replay session is active` (HTTP 409). `stop_replay()` also set `monitor.status` `stopped` whatever the machine read, relabeling
    a running run, an inspection or a finished run; it now resets the machine and relabels the
    monitor only from `REPLAYING`. `attach_model` keeps the session: it does not move the machine
    out of `REPLAYING`, where a start is refused.
  - **What it costs.** A stopped `fit` that does not end at its next event now holds back every
    snapshot load and `attach_model` as well as every start, until it returns or raises; `reset`
    does not unblock it.
  - **Unchanged.** `replay_control`'s code, the routes, `LifecycleStateMachine` and every status
    field. `/ws/control` has no load or replay command, and its `start` answers as `start_training`
    does; in the race's sequence its second `start` is now an error ack (`Training already in
    progress`) where it was a success.
- **Tests**: `tests/test_lifecycle_stop_then_load.py` (13 tests) and
  `tests/test_lifecycle_leftover_replay_session.py` (14 tests) pin both. Against a `manager.py`
  without this change 23 of them fail, at the call that should be refused, the session that should
  be gone or the relabel that should not happen; the other 4 are controls. The three after-a-load tests of
  `tests/test_lifecycle_stop_then_start.py` now assert the load's refusal, then enter
  `RESUME_READY`, `INVESTIGATING` or `REPLAYING` through the state machine, as a service
  subclass's own load can; once the stopped `fit` has ended, they load the snapshot. juniper-ml's
  `util/ad-hoc/2026-11-25_flood4_s14_r23l_mutation_check.py` runs twenty mutants of `manager.py`:
  this change reverted, each changed site restored or misplaced, and eleven of the twelve mutants
  juniper-ml#2557's check runs (all but its fix-reverted row) re-expressed on the shared helper;
  each is killed by the tests it names.

- **A `resume_ok` on `/ws/training` now means the client missed nothing up to the moment its socket
  goes live.** The defect is the juniper-service-core `resume_ok` row of the defect table in
  juniper-ml `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`, ruled "Fix
  now" by the Overtoad on 2026-11-08. A resumed client could be answered `resume_ok` and still have
  missed broadcasts, two ways:
  - **A broadcast with no socket active was never sequenced or buffered.**
    `WebSocketManager.broadcast` returned at once when no socket was active, including while a
    sole client was still pending its resume handshake, so the message got no seq and no replay
    slot, and a client resuming from its last seq had no gap to see. `broadcast` now sequences
    and buffers every message and fans out to whatever is active, possibly nothing.
  - **A broadcast that landed while the replay was being sent reached the resuming client by
    neither path.** It was buffered but fanned out only to the sockets already active, and the
    resuming socket was promoted only after `_handle_resume` had sent the replay. The record's
    validator reproduced it with a yielding send: buffered seqs 1-7, the client received 3, 4, 5,
    7. `_handle_resume` now promotes through `promote_to_active(..., replayed_through=...)`
    (Added), which sends those frames before the socket goes live.

  **What the client receives**: `resume_ok`, the snapshot, the catch-up, then the live stream.
  Every seq after its `last_seq` assigned before the activation arrives once, in seq order, before
  the first live frame; `replayed_count` counts the snapshot only. Live frames have no stronger
  ordering than for any other active socket: two broadcasts that overlap can interleave their
  sends. The activation waits for as long as new broadcasts keep landing during each catch-up pass,
  and nothing is lost meanwhile, but the socket is still pending: the handler runs no heartbeat and
  reads no frame, and `ws_resume_handshake_timeout_s` does not bound the wait. A client slower than
  the stream stays pending until it pauses, or is closed 1011 once the buffer evicts a seq it has
  not been sent. `replay_since` now copies only the tail after the cut, so each pass costs what it
  has left to send, not the whole buffer.

  **Continuity that cannot be kept now ends the connection instead of leaving a hole.** After
  `resume_ok`, the socket is closed **1011** `Resume replay incomplete` and never promoted when a
  replay or catch-up send fails, when the buffer evicts a seq before it is sent (a burst during the
  replay larger than the buffer absorbs), or when the manager raises. A failed replay send used to
  be skipped silently. An exception was taken for a handshake error, which made the resume a fresh
  connect and sent `initial_status` after `resume_ok`. The close is best effort: a transport that is
  already gone carries no close frame. The client reconnects, then resumes again or takes
  `out_of_range` and a fresh snapshot. A failed send ends the resume with an INFO line, not a
  WARNING: it is most often a client that went away or a shutdown closing the socket, and the
  manager still logs a send that timed out at WARNING. An eviction or an exception from the
  manager is a WARNING.

  **What moves when nobody is connected.** `current_seq` advances on every `broadcast` (a
  `broadcast_from_thread` before the first `/ws/training` connect is still a no-op, as before).
  `replay_buffer_size` fills to the buffer's capacity (default 1024) and holds there. That is up to
  1024 frames of up to `max_message_size_bytes` (60,000 bytes) of JSON each, about 60 MB of JSON at
  the defaults, the bound that already applied with a client connected. Held as Python objects they
  take more: 1.6 to 2.7 times that, measured for frames of floats or of per-epoch metric dicts. The
  chunk counters (`messages_chunked_total`, `chunks_emitted_total`) now count an oversized broadcast
  made then, since its chunks are buffered. Its split is logged at DEBUG; with a socket active it
  stays at INFO. The send counters (`messages_sent_total`, `bytes_sent_total`, the per-type maps,
  `send_failures`) do not move. With `max_replay_buffer_size <= 0` every broadcast is still
  numbered and none is kept. A broadcast made with nobody connected now costs the chunk-size
  `json.dumps` and a buffer append, as it already did with one client connected.

  **Pinned by** `tests/test_websocket_resume_continuity.py`: 70 tests (27 single tests, one more
  run for three hang-up points, and 40 seeded interleavings) driving the real manager and handler.
  Their send timeouts are out of reach, so no outcome depends on the wall clock; one test sets a
  short timeout to pin that path. Against the previous code all 30 that are not seeds fail, and 34
  of the 40 seeds do. Of the 30, 21 fail on the defect itself (a broadcast never sequenced, a seq
  never delivered, no close), eight on the missing `replayed_through` parameter, and one on
  `promote_to_active` returning `None`.
  - Three of them pin the rules the catch-up relies on: two that its last check and the activation
    are one hold of the manager's lock with no `await` between them, and one that a broadcast
    assigns its seq and copies the active set with none between them.
  - A client that hangs up mid-resume ends it at INFO; a send that times out keeps the manager's
    WARNING.
  - `tests/test_websocket_training_stream.py` has five new `_handle_resume` tests.
  - `tests/test_websocket_manager_extra.py`'s `test_broadcast_without_connections_is_noop` pinned
    the no-socket loss (`current_seq == 0`). It is now
    `test_broadcast_without_connections_is_sequenced_and_buffered_but_not_sent`.
  - juniper-ml's `util/ad-hoc/2026-11-08_service_core_resume_continuity_mutation_check.py` breaks
    25 pieces of the fix one at a time, in a scratch copy of the sub-package, and each fails every
    test it names (25/25 on Python 3.12, 3.13 and 3.14).
  - juniper-cascor carries its own copies of the manager and handler, with both defects. They are
    not changed here.

- **A socket a broadcast drops is closed 1011 instead of being left open on a dead stream** (Overtoad
  ruling 11 in §8 of `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`,
  "Fix all four now"). `WebSocketManager.broadcast` dropped a socket whose send raised or timed out
  with `disconnect()` alone, which forgets a socket but never closes it. The `/ws/training`
  handler's receive loop and heartbeat kept it open. The client went on answering pings on a stream
  nothing was broadcast to and was never told it was missing frames. `endpoint_counts()` still
  counted it, and the per-IP slot the drop released had a live socket behind it, so one client
  could hold more sockets than `max_connections_per_ip` for as long as it kept them. The close
  bounds both by its own length, and keeping the slots until the handler returns ends the second
  (the entry "The three WebSocket gaps beside the broadcast drop-and-close are fixed").
  juniper-cascor fixed its own copy (its F-CASCOR-004); this ports that fix where it fits.
  - `broadcast` now takes every failed socket out of the fan-out, then closes each **1011**
    `Broadcast send failed or timed out`: cascor's code and reason, and the code this handler's heartbeat and
    incomplete-resume closes use. The client reconnects, and a resume from its last seq replays the
    frame it missed while that is still buffered. The other sockets are untouched.
  - A socket that Starlette already marks closed is not closed again: a send that met a dead
    transport (`OSError`), a socket the heartbeat or `close_all` closed, or one whose peer's
    disconnect has been received. Two overlapping broadcasts that both drop a socket close it once.
  - The closes of one fan-out step run concurrently, and the broadcast waits for them at most one
    `send_timeout_seconds` in all (cascor waits once per socket). The bound limits the wait, not the
    close: `asyncio.wait` neither cancels nor shields it, and a close still in flight is held until
    it finishes, or until its peer has gone (the `disconnect()` item of this entry). A close that
    fails is logged at DEBUG. The drop is one INFO line
    (`Broadcast of seq N failed for K socket(s): ...`); a send that timed out still logs its own
    WARNING.
  - **After any close by the server, `/ws/training`'s receive loop drains until the disconnect.**
    It used to call `receive_text()` again, which Starlette refuses with `RuntimeError` once the
    app has closed, so a frame the peer had in flight ended the handler with an unhandled exception.
    0.7.2 could already reach that: a pong arriving just after a heartbeat-timeout close did it. The
    loop now starts no new `receive_text()` after a close. A receive already in progress when the
    server closed still completes, and its frame is dispatched as usual: a `subscribe_metrics` there
    reads the history, and its reply fails on the closed socket and counts in `send_failures`. Every
    later frame is discarded. The drain reads with `receive()` and returns only on
    `websocket.disconnect`, so the ASGI server is not left to drop the transport before the close
    frame is written.
  - `disconnect()` cancels a drop's close that is still pending once the socket's peer has gone.
    A transport that never takes the close frame would otherwise keep the close, and the socket,
    after the connection itself had gone: under uvicorn's `wsproto` implementation, the close of a
    client that had stopped reading was still pending 3 s after that client had left. While the
    peer is still there, the close is left alone.
  - Unchanged: a failed `send_personal_message` neither drops nor closes the socket (the caller
    decides; the resume path closes with its own 1011 `Resume replay incomplete`), and the resume
    catch-up leaves its close to the handler, as before.
  - **Known limit**, reported and not changed here: a close that the transport never takes stays
    held, with its socket, until the socket is disconnected after its peer has gone. `close_all()`
    neither awaits nor cancels it, and the handler's drain has no time bound of its own, so it waits
    as long. The three other limits this entry recorded (the slots released at the drop, an
    unserializable broadcast closing every socket, and `/ws/control`'s `receive_text()` after its
    heartbeat's close) are fixed in this release by the entry "The three WebSocket gaps beside the
    broadcast drop-and-close are fixed".
  - **Pinned by** `tests/test_websocket_broadcast_drop_close.py`: 20 tests driving the real manager
    and handler over a real Starlette `WebSocket` bound to an in-memory ASGI peer. Against the
    previous code 16 fail. The other four pin what must not change: no close attempt for a dead
    transport, an already-closed socket or a peer's disconnect, and a failed personal send that
    neither drops nor closes. The bound on the broadcast's wait is read off the one `asyncio.wait`
    call the drop makes, not timed. juniper-ml's
    `util/ad-hoc/2026-11-11_flood4r2_n4-r2_mutation_check.py` breaks 41 pieces of the fix one at a
    time, each in its own scratch copy of the sub-package, and 38 fail a test the arm names, on
    Python 3.12 and 3.13. The three that survive are recorded there with the reason: one is the
    alternative of holding the slot until the handler returns, which the slot test does not
    exclude on purpose, and two change nothing that a real socket can show.

- **The three WebSocket gaps beside the broadcast drop-and-close are fixed: an unsendable broadcast is
  refused before it takes a seq, `/ws/control` executes and sends nothing after the server's close, and
  a dropped socket keeps its connection and per-IP slots until its handler returns** ("WebSocket gaps
  beside N-4"; ruling 23 in §8 of `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`).
  The entry "A socket a broadcast drops is closed 1011" recorded all three as known limits.
  - **An unsendable broadcast.** A message the transport cannot serialize -- a `datetime` or another
    value `json` rejects (`TypeError`), a lone surrogate (`UnicodeEncodeError`, when the ASGI server
    encodes the text), a circular reference (`ValueError`) -- took a seq and a replay slot and then
    failed on every socket, so every active socket was dropped and closed **1011** `Broadcast send
    failed or timed out`, and every resume across it was answered `resume_ok` and then closed **1011**
    `Resume replay incomplete` until the buffer evicted it. 0.7.2 took the seq too, and dropped every
    socket without a close. `broadcast` now checks every frame it would send the way Starlette's
    `send_json` and the ASGI server encode it (`json.dumps(..., separators=(",", ":"),
    ensure_ascii=False)`, then UTF-8), before it assigns any seq. A message with a frame that fails is
    refused whole: it takes no seq, nothing is buffered or sent, no socket is dropped or closed, and
    the stream continues without a gap. It counts once in the new `transport_stats()` key
    `unserializable_messages_total`, not in `send_failures`, which counted it once per socket, and is
    logged at ERROR with the frame's `type` and the exception's class, never a value from the
    message. The check runs on the frames after chunking, so an oversized message holding the same
    value, which the chunker splits from `json.dumps(default=str)`, is still delivered as chunks, byte
    for byte as before.
  - **`/ws/control` after the server's close.** Once the heartbeat had closed the socket **1011**, a
    frame arriving before the peer's disconnect, even one completing the receive already in progress,
    ended `control_stream_handler` with Starlette's `RuntimeError` (`WebSocketDisconnected` from
    Starlette 1.x): a pong at the next `receive_text()` ('WebSocket is not connected. Need to call
    "accept" first.'), and a command after the executor had run it, at its acknowledgment ('Cannot
    call "send" once a close message has been sent.'). Under uvicorn each is one `Exception in ASGI
    application`. Measured on uvicorn 0.54.0 with its `websockets` implementation; its
    `websockets-sansio` (what 0.54.0's `ws="auto"` selects) and `wsproto` report the disconnect first
    unless they had already queued the frame; a command still executing when the heartbeat closed
    ended the handler the same way under all three, at its acknowledgment. 0.7.2's `control_stream.py`
    is the same file. The receive loop now checks `application_state` before each `receive_text()`,
    after each one returns and when the idle timeout fires. Once the server has closed it dispatches nothing more, so a late command is
    neither executed nor acknowledged, and it drains with `receive()` until the disconnect, as
    `/ws/training`'s loop does. No acknowledgment is sent once the server has closed: a command still
    running when the heartbeat closes completes, unacknowledged, with an INFO line. The loop's own
    closes (idle timeout **1000**, oversize **1009**, malformed or non-object JSON **1003**) still send
    their error ack, close and return, unless the heartbeat closed first; then no second close is
    attempted, which Starlette would refuse with the same `RuntimeError`. The handshake gates (kill
    switch, cooldown, API key, Origin) close before `accept()` and return, as before.
  - **The per-IP slot.** The drop released the socket's connection and per-IP slots at once, before
    the socket was gone, so while it closed a new socket from the same address was admitted past
    `max_connections_per_ip`, and any socket past `max_connections`; `endpoint_counts()` kept counting
    the dropped socket until its handler returned, against a `connection_count` that had let it go.
    0.7.2 released them at the drop too, and never closed the socket. Measured on uvicorn 0.54.0 with
    a cap of 1, the default 0.5 s send timeout and a client that stops reading after its handshake: it
    was dropped after 1.02 s, a second socket from its address was admitted (HTTP 101), and the
    dropped one's handler ran on for 29.5 s under the `websockets` implementation and for more than
    45 s under `websockets-sansio` and `wsproto`. The drop now only takes the socket out of the
    fan-out, into a dropped set that both caps count, and its handler's `disconnect()`, as it returns,
    releases both slots. Neither cap is exceeded: meanwhile a socket from the same address past
    `max_connections_per_ip` is refused **1013** `Per-IP connection limit reached`, and one past the
    global cap **1013** `Maximum connections reached` (uvicorn answers both with HTTP 403, before the handshake). `transport_stats()`
    gains `dropped_connections` (dropped and not yet disconnected; with `active_connections` and
    `pending_connections` it is what the cap counts), `connection_established`'s `connections` counts
    those sockets, and `endpoint_counts()` agrees with the slots.
  - **What it costs.** A reconnect from the address of a dropped socket that would exceed a cap (the
    per-IP cap counts the dropped socket) waits until that socket is gone, while one under both caps is
    admitted at once, as before. The old socket is gone at once with a client that takes the close; with
    one that has stopped reading it lasts as long as the ASGI server keeps the connection, since the
    handler's drain has no time bound of its own (the 29.5 s above; under `websockets-sansio` and
    `wsproto`, until the client's connection goes).
    Each frame a broadcast sends is serialized once more, for the check.
  - **Unchanged.** `send_personal_message` (it still returns `False` on such a message and counts a
    send failure; juniper-cascor's copy refuses it too), every close code and reason, and `training_stream.py`.
  - **`close_all()`** forgets a dropped socket with the rest and does not close it again, and it now
    clears the per-IP counts: the handlers' later `disconnect()` finds no record to release, so before,
    every address with a socket open at `close_all()` stayed charged against `max_connections_per_ip`
    for good.
  - **Tests**: `tests/test_websocket_unsendable_late_frame_and_slot.py` (28 tests) pins all three over
    a real Starlette `WebSocket` bound to an in-memory ASGI peer that encodes text as UTF-8. Against
    the previous `manager.py` and `control_stream.py` 23 of them fail; the other 5 are controls: an
    oversized message with the same value is delivered as before, a message's own `seq` field is
    still overwritten, the loop's own close is unchanged, a socket its handler disconnected before the
    drop is not held, and a dropped socket's slots are released once however often it is
    disconnected. juniper-ml's `util/ad-hoc/2026-11-25_flood4_s14_r23w_mutants.py` runs 27 mutants
    (24 restoring one fixed site, 3 of the drop-and-close entry's re-expressed on the new code), and
    each is killed by a test it names, on Python 3.12 and 3.13.

- **A task of one round no longer counts toward the next** (ruling 50 in section 8 of
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`, "Port cascor's fix now",
  2026-11-30; a validator of the flood-4 juniper-ml docs carrier had reported it on 2026-11-07, and no
  ruling covered it until then). `WorkerCoordinator.submit_tasks` cleared `_results` and
  `_completed_task_ids` at a round's start but neither `_pending_tasks` nor `_unassigned_tasks`, and
  `submit_result` checked neither a task's `completed` flag nor its `round_id`. Unless `cancel_round()`
  ran between two rounds:
  - the result of a task still running when the next round began, sent by the worker that held it, was
    accepted into the new round and could complete it with the previous round's value;
  - a late copy of a finished task's result, sent by its worker after the next round began, was accepted
    into the new round. It could complete that round with the old value, and its `complete_task` cleared
    the worker's in-flight task of the new round in the registry;
  - a round abandoned with tasks still undispatched (`collect_results` stops waiting at once when no
    worker is connected) left them on the queue, so they went out first in the next round and their
    results counted toward it;
  - `pending_tasks_count()`, the pending-tasks gauge's source, counted every task of every round.

  Every release that ships the coordinator has it, 0.2.0 through 0.7.2. Now `submit_tasks` drops the
  previous round's tasks, finished or not, and releases each worker that still held an unfinished one
  with `complete_task(..., success=False)` (the task was abandoned at the boundary, not completed), and `submit_result` refuses a task whose `round_id` is not the current round's (`Result
  for stale-round task`), as juniper-cascor's own coordinator has since its 0.8.0. A late copy is then
  `Result for unknown task`. `pending_tasks_count()` counts the current round's tasks, completed ones
  included, and its docstring now says so; so do the pending-tasks gauge's HELP text, `workers/metrics.py`'s
  module docstring and `WorkerRegistryCollector`'s, which said "in-flight".
  - **Unchanged.** The duplicate check, the ownership checks and their order are as before, with the round
    check between the task lookup and ownership, where juniper-cascor has it.
  - **Ported afterwards, by ruling 53** (its entry below): juniper-cascor's `cancel_round()` release of the
    workers that held its tasks (also its 0.8.0), and its `get_next_assignment` refusal of a busy worker (its
    0.6.0). Without the refusal, a worker released at a round boundary while still computing was handed two
    tasks of the new round: one on its next heartbeat, and one by the dispatch that follows its late, refused
    result.
  - **Tests**: `tests/test_coordinator_round_boundary.py` (10 tests). Five follow juniper-cascor's own
    (the prior-round clear, the release, idle workers left alone, the stale-result refusal and the
    lingering-task defense), four are the routes of juniper-ml's
    `util/ad-hoc/2026-11-29_flood4_s19_coordinator_stale_round_probe.py`, which reproduced the defect on
    `main`, and one is a control of the duplicate check. Against the previous `coordinator.py` 7 of
    them fail; the other 3 are controls: idle workers and finished tasks are not released,
    `cancel_round()` between rounds still refuses a late copy, and a duplicate within the round is
    still refused.

- **`control_stream._check_handshake_gates`'s docstring says when the pre-accept close codes reach
  uvicorn's log** (ruling 52 in section 8 of the same record). It said they "survive in uvicorn's own
  logging", with no condition. Below `--log-level trace` uvicorn logs a pre-accept close only as
  `"WebSocket <path>" 403`, in each of its three WebSocket implementations (the two `websockets` ones
  add the library's `connection rejected (403 Forbidden)`), with neither the code nor the reason; at
  trace, its `MessageLoggerMiddleware` logs every ASGI message on `uvicorn.asgi`, the `websocket.close`
  with its code and reason among them (read in uvicorn 0.49.0 and 0.46.0). The third of the docstring's
  "Three reasons this stays as it is" is now the posture's cost, stated with that condition, not a
  reason for it. No code changed.

- **A busy worker is refused a second task, and `cancel_round()` releases the workers that held its tasks**
  (ruling 53 in section 8 of `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`,
  2026-11-30: "Let's port cascor's cancel_round release together with its busy-worker refusal since the two only
  make sense together"; ruling 50's code lens had measured both). Two juniper-cascor fixes, ported together.
  Every release that ships the coordinator lacks both, 0.2.0 through 0.7.2.
  - **The busy-worker refusal** (juniper-cascor 0.6.0). `get_next_assignment` marked the task assigned and
    then called `WorkerRegistry.assign_task`, ignoring its `False`, so a worker the registry had busy with one
    task could be handed a second, which the registry never tracked. It now asks the registry first. On a
    refusal the task goes back to the head of the queue untouched, nothing is built for it, and the call
    returns `None`.
  - **The `cancel_round()` release** (juniper-cascor 0.8.0). `cancel_round()`, and `shutdown()`, which calls
    it, dropped the round's tasks but left each worker that held an unfinished one busy in the registry, for a
    task nothing tracked. It now names those workers before the drop and releases them after, with
    `complete_task(..., success=False)` (the task was abandoned, not completed), as a new round's
    `submit_tasks` does since ruling 50.
  - **Why together.** The refusal alone leaves a worker that `cancel_round()` left busy without work: its
    registry slot still holds a task nothing tracks, so each dispatch refuses it (measured through the
    `/ws/workers` handler: no task of the next round after its late result and two more heartbeats). The
    release alone lets a worker released while it still computes the dropped task be handed two tasks of the
    next round, one on its heartbeat and one by the dispatch after its late, refused result, of which the
    registry tracks one (measured: two `task_assign` frames, after a round boundary and after a
    `cancel_round()`). With both, it is handed one task of the next round in each.
  - **Unchanged.** `websocket/worker_stream.py`: the heartbeat's idle guard stays, and the dispatch after a
    result now gets `None` for a worker the registry has busy; juniper-cascor's stream has the same two
    dispatch points. A worker released while it still computes can still be handed one task of the next round
    before it finishes the dropped one, as under juniper-cascor. A result the stream refused before it reached
    the coordinator, for naming more than `_MAX_ATTACHMENTS` attachments or for attachments adding up to more
    than `_MAX_TOTAL_BINARY_SIZE` bytes, did not free the worker, so that dispatch sent it nothing: the worker and
    its task waited for the reassignment sweep (`task_reassignment_timeout`, 120 s by default), where before it was
    handed a second task. R53-F1 (under Changed) now frees the worker in those two cases when the result names
    the task the worker holds, once per task per round. A result `submit_result` cannot match to the task the
    worker holds (one with no `task_id`, for instance: `Result for unknown task`) still does not free it, and
    neither does a refused result that names no task. juniper-cascor's manifest-size refusal frees the worker the
    same way since juniper-cascor#794 (merged 2026-12-14): when the result names the task the worker holds, once per
    task per round, and only while the worker's registry slot holds that task or nothing. cascor has no
    aggregate-size check.
  - **Tests**: `tests/test_coordinator_busy_refusal_and_cancel_release.py` (9 tests). Four follow
    juniper-cascor's own (the busy refusal, an unknown worker refused without consuming a task, a worker
    that finished its task taking the next, and `cancel_round()` freeing its worker), two pin the release
    further (every holder released, counted in `tasks_failed`; idle workers and finished tasks left alone),
    one pins the refusal's other half (a worker that leaves between the registry check and the assignment is
    refused, and its task goes back to the head of the queue), and two drive the real `/ws/workers` handler on
    a scripted socket through a round boundary and through a `cancel_round()`. Against the previous
    `coordinator.py` 6 of them fail; the other 3 are controls: an unknown worker, a worker that finished its
    task, and idle workers and finished tasks at a cancel. With the refusal alone 3 fail, and with the release
    alone 4; the `cancel_round()` scenario fails under each.
    `tests/test_worker_stream_edges.py`'s docstring no longer says that without the idle guard a mid-task
    heartbeat is handed a second task: the refusal now prevents that too.

- **`AnomalyDetector` refuses a `duplicate_window` of 1 or 2** (ruling 52 in section 8 of
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`, "Refuse window 1 or 2"). The
  duplicate-score check fires only when the worker's history holds three or more scores, all equal to six decimals, and
  the history is trimmed to the last `duplicate_window` records after each append, so a window of 1 or 2 could never
  flag; the constructor accepted one silently. It now raises `ValueError` naming the window. A window of 0 (no trimming)
  and one of 3 or more behave as before, and so does a negative window, which never flags either and which the ruling
  does not cover. No Juniper consumer imports `juniper_service_core.workers` (juniper-cascor has its own detector), so
  no consumer is affected.
  - **Tests**: `tests/test_anomaly_detector_window_refusal.py` (9 cases). Against the previous `security.py` the two
    refusal cases fail; the other seven pass: five controls (windows 0, 3 and 10, the default, and a negative window,
    which stays accepted and never flags), and two that pin why the refusal exists (built past the guard, a window of 1
    or 2 never flags).

## [0.7.2] - 2026-11-08

### Fixed

- **A test now counts the API-key compare's calls** (round-42 findings F3 and F8,
  consolidated-plan item P3-07). No test saw `hmac.compare_digest` itself, and two mutants passed
  the whole suite and juniper-ml's drift gate (round-42 validation, 2026-09-24): a bytes `==`
  (right answers and no exception, but it leaks timing), and a `break` after `matched = True`,
  which stops the walk at the first match. A spy now replaces `compare_digest`. Each of five
  configured keys is presented in turn, then a key that is not configured, and each `validate`
  call must make one compare per configured key, with bytes on both sides. So a walk that stops at
  a match fails whatever order it walks in, and `any()`, APD-CASCOR-005's form of that early exit,
  is pinned too. Counting calls does not show that the compare's answer decides, so a second test
  forces `compare_digest` to answer "no", then "yes", and checks that `validate` follows it. That
  catches a bytes `==` that can decide the result, `compare_digest(...) or presented ==
  candidate` or an `==` that decides while `compare_digest` is called and ignored; both passed
  every test until then. An `==` that runs and never decides is beyond any behavioral test. **Correction to the 0.7.1
  entry**: it says of APD-CASCOR-005's walk that "No behavioral test pins this, and none can". A
  test of `validate`'s result cannot, but these count and steer the compare's calls.
- **The encoding matrix holds the surrogate pair, and five more probes** (round-42 finding F5, and
  P3-07's own validation, 2026-11-08). Its comment claimed that only a total and injective
  encoding passes every pair in it. UTF-16-LE with `surrogatepass` is total but not injective, and
  it passed anyway: it gives the pair U+D83D U+DD11 the same bytes as U+1F511, and the matrix held
  only U+1F511. It now holds both. Five probes are prepended for compares that also passed every
  test: `REAL-KEY` (a case-folded compare), two 42-character keys that differ only in their last
  character (a compare cut to 16 or 32 bytes), and the strings that `backslashreplace` (or `namereplace`) and
  `xmlcharrefreplace` make of U+DCFF. The matrix is 13x13 (the 0.7.1 entry says 7x7). Its comment
  now names the compares it catches, and says that no finite list proves an encoding injective.
  The pair is built with `chr()`, and a test asserts that it is in the list and that the list
  holds no duplicates: typed as an escape through some agent tools, the pair arrives as U+1F511.
- **Correction to the 0.7.1 entry** (round-42 finding F9). `tests/test_t2_websocket.py` checks that
  the handshake closes 4001, but that is the ASGI close code. A close before accept never reaches
  the client as a close frame: uvicorn answers the upgrade with HTTP 403. So a non-ASCII key is
  rejected with ASGI close 4001, which is HTTP 403 on the wire.
- **One module change**: the `FailedAuthThrottle` rounding in the next entry. Everything above
  is tests and CHANGELOG text.
- **A throttled failed-auth caller is told to wait until the window actually closes.**
  `FailedAuthThrottle.check` reported `max(1, int(window - elapsed))`. The floor of 1 stopped
  `Retry-After: 0`, which `RateLimiter` already fixed (`APD-SVCCORE-004`), but truncation still
  under-reports every remainder with a fractional part: 9.4s left said 9, and a client obeying
  the header woke while the window was closed and was rejected again. The wait is now rounded
  up, with the same floor of 1. A caller who is not blocked still gets `retry_after` 0.
  `tests/test_failed_auth_retry_after.py` pins the direction with a frozen clock. (Carried from
  ml#2514, opened by the Cursor automation.)

## [0.7.1] - 2026-10-09

### Fixed

- **`APIKeyAuth.validate` no longer short-circuits its walk over the configured keys**
  (`APD-CASCOR-005`). It accumulated into `any(hmac.compare_digest(api_key, k) for k in
  self._api_keys)`, which stops at the first match, so the NUMBER of comparisons performed
  depended on where the matching key fell in the iteration. `compare_digest` already makes each
  individual comparison constant-time in the key's *content*; the iteration is the part that was
  not. Now mirrors juniper-data's reference implementation
  (`juniper_data/api/security.py`), which has never short-circuited.

  **Scope, stated honestly:** this is defense-in-depth and a convergence of four near-identical
  copies, not the repair of a live vulnerability. What `any()` leaked is the *position* of the
  matching key within the iteration, not the key; and `self._api_keys` is a `set` here, whose
  iteration order is hash-derived rather than configuration order. The reason to do it is that
  divergence between forked copies of security code is the shape that has produced five separate
  register findings (register §2.3, "Copy drift").

  **No behavioral test pins this, and none can:** the two forms return the same value for every
  input. The guard is therefore a source marker in juniper-ml's
  `tests/test_service_fork_drift.py` (`nonshortcircuit-key-compare`), which was verified to FAIL
  against the unported forks before being committed.

### Security

- **A non-ASCII `X-API-Key` is a 401, not a 500 that hands Sentry the real key.**
  `APIKeyAuth.validate` compared `str` with `hmac.compare_digest`, which raises `TypeError` when
  either side holds a non-ASCII character. Starlette decodes header bytes as latin-1, so any byte
  above 0x7f reaches `validate` as one. The validation of juniper-canopy#683 (2026-09-24) sent an
  anonymous `X-API-Key: \xa0`, which both uvicorn parsers pass. It had three consequences:
  - The `TypeError` escaped `SecurityMiddleware`'s `except HTTPException`, so the caller got a
    **500** instead of a 401.
  - Only a 401 records a failure, so a flood of such keys was **never throttled** by
    `FailedAuthThrottle`.
  - Under Sentry's default `include_local_variables=True`, the error event carried the loop's
    `candidate`, the **real configured key**.

  The `/ws/*` handshake calls the same `validate` from `ws_authenticate`, and raised the same way.
  Both sides are now compared as UTF-8 bytes. The encoding uses `surrogatepass`, the one built-in
  error handler that is both total and injective: a lone surrogate (from a JSON-decoded config
  value, say) encodes instead of raising, and no two distinct strings share bytes. So `validate`
  matches exactly when the strings are equal. `surrogateescape` fails on both counts: it raises on
  `"\ud800"`, and it maps `"\xe9"` and `"\udcc3\udca9"` to the same bytes. The
  `blank-api-key-filter` and `nonshortcircuit-key-compare` drift-gate markers are unchanged. The Overtoad
  ruling "Fix everywhere now" (2026-09-24). juniper-observability stops Sentry capturing locals in
  the same change, and juniper-data and juniper-cascor carry the same compare in their forks.
  Pinned by 64 new tests: `tests/test_security.py` covers the non-ASCII mismatch and a 7x7
  equality matrix built to separate the candidate encodings; `tests/test_middleware.py` checks a
  raw-byte header is a 401 and is counted by the throttle; `tests/test_t2_websocket.py` checks the
  handshake closes 4001. Reverting to the `str` compare fails 63 of them: the HTTP tests with
  `assert 500 == 401`, the rest with the `TypeError`. `surrogateescape` fails 15 and strict UTF-8
  fails 33 (juniper-ml's `util/ad-hoc/2026-09-24_bytes_compare_sentry_locals_verify.py`).
- **`FailedAuthThrottle.check()` no longer grows its table by one entry per client address.**
  `check()` runs on every request, before authentication, and is documented as a read-only probe.
  But `_failures` was a `defaultdict`, so reading an unseen source IP inserted it. Pruning,
  including the 10,000-entry `_MAX_ENTRIES` cap, runs only from `record_failure()`. Under open auth
  or valid-key traffic nothing ever calls that, so the table grew without bound: one entry per
  distinct client, never removed. That is the memory denial of service the class's own cleanup
  exists to prevent. `_failures` is now a plain `dict`, and both reads use `.get(client_ip, (0, 0.0))`;
  behavior is otherwise unchanged. Found by the 2026-10-08 Cursor flood-3 evaluation
  (`notes/JUNIPER_2026-10-08_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-3-DISPOSITION.md` §4). The juniper-data
  and juniper-cascor forks carry the same fix in their own repos, each pinned by its own test.
  Pinned here by `test_failed_auth_throttle_check_does_not_track_unseen_ips`: 1,000 unseen
  addresses leave the table empty. Against the previous code it fails at
  `assert len(throttle._failures) == 0`.

## [0.7.0] - 2026-08-30

### Added

- **`WorkerCoordinator.release_worker_tasks` — new public method on an exported class.** The shared
  helper that returns a worker's in-flight tasks to the unassigned queue. Idempotent, and takes
  `free_worker` so an abort on a still-connected worker also marks it idle. `WorkerCoordinator` is
  exported from `juniper_service_core` (`__init__.py:193`, lazy map `:276`), so this is **new public
  API surface**, which is what makes the release carrying it a minor rather than a patch under
  SemVer §7. Filed here rather than under `Fixed` deliberately: the behavior change below is what
  the work was *for*, but the new method is what consumers can now call, and the release-train
  detector derives its bump proposal from these headings.

### Fixed

- **Worker-stream disconnect and mid-result abort now reclaim in-flight tasks.** A clean
  `/ws/workers` disconnect used to `deregister` without returning the assigned task to the
  unassigned queue, so a round with that worker as the sole assignee waited the full
  `task_reassignment_timeout` (default 120s) even though the worker was already gone. The
  stale-heartbeat sweep already requeued; disconnect did not. The same hole existed on
  expected-binary-got-text and oversize attachment aborts: the handler sent an error and
  returned while leaving the worker busy, so `_try_dispatch_task` could not redispatch.
  Both paths now go through `release_worker_tasks` (above).

## [0.6.0] - 2026-08-29

### Added

- **A guard on the three parallel declarations of the public surface** (`APD-SVCCORE-009`).
  `__all__`, the `_LAZY_EXPORTS` name→module map, and the `TYPE_CHECKING` import block are
  maintained by hand and nothing checked that they agree. They did agree, which is exactly when
  the guard is worth adding: the failure mode is a name exported but unresolvable
  (`AttributeError` for a consumer) or resolvable but invisible to type checkers, and neither
  surfaces until someone hits it. The lists are read from source with `ast`, because
  `TYPE_CHECKING` is `False` at run time and its block is one of the three things under test.
  A behavioral arm additionally resolves every exported name, which is what catches a typo'd
  module path in the lazy map — that passes every list comparison.

- **`JuniperServiceCoreError`** — a package base exception, exported eagerly from the package
  root (defect register `APD-SVCCORE-006`). Before it, the exceptions this package raises had
  nothing in common: three subclassed `RuntimeError` and two `KeyError`, so catching "anything
  juniper-service-core raises" meant naming them all, and the nearest category — `except
  RuntimeError` — also swallowed unrelated runtime failures that should propagate.
  **Additive**: each exception now derives from the base *in addition to* its original base, never
  instead of it, so an existing `except RuntimeError` / `except KeyError` handler is unaffected.
  `SnapshotNotFoundError` in particular is raised where a mapping lookup would be, and callers
  legitimately treat it as a `KeyError`.
  Exported eagerly alongside `__version__` because a consumer must be able to write `except
  JuniperServiceCoreError` without the lazy PEP 562 machinery importing fastapi /
  pydantic-settings to resolve the name; `exceptions.py` is dependency-free, and the blocked-import
  smoke test now covers that.
  **One deliberate exclusion**: `UnknownTunableError` keeps `KeyError` alone. `websocket/tunables.py`
  is pinned stdlib-only and standalone by two tests, one of which loads it *by file path bypassing
  the package `__init__`* — importing the package base there would erase that property, to add a
  base to the one exception in the package with no production consumer. The exclusion is asserted,
  so it stays a decision rather than an oversight.

- **`DependencyFloorError.violations`** — the structured `tuple[FloorViolation, ...]` behind the
  message (`APD-SVCCORE-014`). `check_dependency_floors` computes distribution / floor / installed
  per row and `enforce_dependency_floors` used to render that into prose and discard it, leaving a
  caller to parse the text back apart to learn which distribution to upgrade. The message is
  byte-identical; the structure is simply also available, and single-argument construction still
  works.

- **`FailedAuthThrottle` + `build_failed_auth_throttle(...)`** — an IP-keyed, fixed-window throttle
  for *failed* authentication attempts, checked before authentication and consuming budget only on
  a 401. `SecurityMiddleware` gains an optional `failed_auth_throttle=` argument and **enables one
  by default** (10 failures per 60 s per source IP), returning 429 with `Retry-After` past the
  budget.
  Defaulting to enabled is safe because budget is spent only on failure: a caller presenting a
  valid key is never counted, so well-behaved traffic sees no behavior change whatsoever. A 429
  from the quota limiter is deliberately *not* counted either — it is a quota outcome, not a
  credential guess, and counting it would let an authenticated caller throttle itself out of the
  auth path by exceeding its own quota. Opt out with
  `build_failed_auth_throttle(enabled=False)`.
  Both names are exported through the lazy PEP 562 surface, so the dependency-free top-level
  import is unchanged.
  Note the throttle is in-memory and per-process: behind multiple replicas the effective budget
  multiplies by the replica count, and exact fleet-wide enforcement needs a shared store.

- **`JsonTaskProtocol`** — the package default `WorkerTaskProtocol`, a JSON-only worker with no
  binary frames (`APD-SVCCORE-015`). The `LifecycleCommandExecutor` analog for the worker seam:
  publishing the Protocol *and* a working default means a consumer implements the three methods
  only when it actually carries a model-specific wire schema. Structural, not inherited — a
  consumer may use it, wrap it, or ignore it.
  **Derived, not invented**: the envelope is the one this package's own tests already wrote from
  scratch three times, and `PendingTask`'s docstring already named the shape ("a JSON-only worker
  packs a plain dict").
  It declares **no** attachments deliberately, so it never enters the binary-receive loop at all.
  Exported through the lazy PEP 562 surface, so the dependency-free top-level import is unchanged.

### Changed

- **`WorkerTaskProtocol`'s members are now `@abstractmethod` and raise `NotImplementedError`**
  (`APD-SVCCORE-011`). They previously had `pass` bodies, so a partial implementation returned
  `None` into `WorkerCoordinator.get_next_assignment`'s dispatch path. The package's other Protocol
  (`CommandExecutor`) already used the abstract convention; the primer's instruction was to pick one
  per package, and this is that convention applied. Because `Protocol`'s metaclass derives from
  `ABCMeta`, an incomplete implementation now fails at **construction** rather than silently at
  dispatch.
  **Potentially breaking** for a consumer that subclassed `WorkerTaskProtocol` without implementing
  all three members — no such consumer exists in the ecosystem, and no service imports this module.

- **The two shipped defaults refuse subclassing** (`APD-SVCCORE-012`). `LifecycleCommandExecutor`
  and `JsonTaskProtocol` are `@final` **and** raise `TypeError` from `__init_subclass__`. Publishing
  a concrete default beside a Protocol invites the inheritance the composition-only design exists to
  avoid, and neither docstring said whether it was supported — so the answer was whatever the first
  consumer assumed. It is now stated and enforced, and each docstring names the supported variation
  points instead: injection (the `start` callback), implementing the Protocol directly, or wrapping
  an instance.
  `@final` alone would not have held — nothing type-checks this package — so the runtime guard is
  the enforcement and the decorator is documentation for a later checker adoption.
  **Potentially breaking** for a consumer that subclassed either class; verified zero such consumers
  across cascor, data, canopy, recurrence and cascor-worker.

- **An over-limit `/ws/control` frame now closes the connection (1009) instead of continuing**
  (`APD-SVCCORE-005`). The size check necessarily runs after `receive_text()` has materialized the
  frame — that is a transport property, and the real ceiling is uvicorn's `ws_max_size` (16 MiB by
  default) — but the `continue` returned before `_handle_command_message`, the only place a
  rate-limit token is spent, so every oversize frame was free and one connection could repeat the
  allocation indefinitely. Charging the bucket instead would be accounting, not protection: by then
  the allocation has already happened. Closing is also what this loop already does for the adjacent
  protocol violations (malformed JSON, non-object JSON both close 1003), and reconnection is
  governed by the handshake cooldown. 1009 is RFC 6455's "Message Too Big".
  A `pong` frame still costs no token, deliberately and now pinned: the bucket is the *command*
  budget, and charging keepalive would let a command burst rate-limit the client's pong, which the
  heartbeat loop reads as a dead peer and closes 1011.

### Fixed

- **`LeakyBucket`'s docstring no longer misdescribes its own algorithm** (`APD-SVCCORE-013`).
  The class is a **token bucket** — it accumulates up to `capacity` tokens at `refill_rate` per
  second and decrements one per admission, so an idle connection banks a burst and may spend it at
  once. The docstring asserted "leaky-bucket" (a traffic shaper draining at exactly `R`) with no
  correction anywhere, so a reader had nothing to weigh the class name against.
  **The name is deliberately unchanged**: it is exported from `juniper_service_core.websocket`, and
  renaming it would break a published surface to settle an ambiguity the reference material calls
  conventional ("in practice the two are implemented identically and named interchangeably — read
  the code, not the class name"). The docstring now states which algorithm this is, why the name
  stays, and the consequence a caller must not get wrong: **sizing `capacity` as though output were
  smoothed to `refill_rate` will admit `capacity` commands in one instant.** Documentation only: no
  behavior change, and the burst is now pinned by a test.

- **The `/ws/control` handshake gates are documented as deliberately pre-accept, and the ordering is
  pinned** (`APD-SVCCORE-016`). The four distinct close codes (`1013`, `4029`, `4003`, `4001`) do
  not reach the client — uvicorn converts a pre-accept close into a plain HTTP 403 and discards both
  code and reason. That is **conformant**, not defective: a handshake failure is still HTTP, and
  RFC 6455 §10.2 recommends `403` for an unacceptable Origin. Making the codes observable would
  require accepting the socket *first* and then closing it, completing a handshake for a caller the
  kill switch, the cooldown or the Origin allowlist has already refused — a weaker posture.
  Recorded at `_check_handshake_gates` so the ordering is not "fixed" into that regression, and a
  new test asserts every rejection path leaves the socket un-accepted. Documentation and test only:
  no behavior change.

- **The worker attachment list is now bounded by count and by total bytes** (`APD-SVCCORE-001`).
  `_handle_task_result` received one binary frame per declared attachment and checked only
  `len(raw_bytes) > _MAX_BINARY_SIZE` per frame, so one submission permitted
  `len(attachment_names) × _MAX_BINARY_SIZE` — a bound on each item is not a bound on the sum, and
  every accepted frame is retained in memory until the submission completes.
  Two independent bounds: `_MAX_ATTACHMENTS = 32` (cardinality, checked **before the first
  `receive()`** so an over-long declaration cannot hold the handler in a receive loop) — ported from
  juniper-cascor's `_MAX_TENSOR_MANIFEST_ENTRIES`, whose own comment names this failure mode — and
  `_MAX_TOTAL_BINARY_SIZE` (aggregate per submission), set equal to the per-frame cap by a stated
  principle rather than an invented magnitude: one submission may not deliver more bytes than a
  single frame was already permitted to carry. The two stay independent policies that merely
  coincide today.

- **The rate limiter's per-process scope is now stated where it is used** (`APD-SVCCORE-007`).
  The constraint itself is deliberate and unchanged — fixed-window counters live in memory, so
  behind multiple replicas each process keeps its own and the effective budget multiplies by the
  replica count. What was missing was disclosure: `RateLimiter` said only "suitable for
  single-process deployments" without the consequence, and `build_rate_limiter` — the function a
  consuming service actually calls — said nothing at all, so a caller choosing
  `requests_per_minute` had no way to learn that four replicas admit four times the configured
  budget. `FailedAuthThrottle`, the sibling control in the same module, already documented this
  properly; the two now agree, and a test pins that they keep agreeing. Documentation only: no
  behavior change.

- **`Retry-After` no longer tells a rate-limited caller to retry immediately**
  (`APD-SVCCORE-004`). `reset_in` was `int(window - elapsed)`, which truncates toward zero, so any
  sub-second remainder became `0`. A client obeying the header retried at once into a limiter
  guaranteed to reject it again, and kept doing so for the tail of every window. Measured on a
  1-second window before the fix: `Retry-After: 0` at 0.30s, 0.60s, 0.90s and 0.99s in — every
  rejection, not an edge case. Now rounded **up** with a floor of 1: waiting a fraction too long
  costs the caller nothing, waking a fraction early reproduces the defect. Applied to the allowed
  path too, which feeds `X-RateLimit-Reset` — the two headers describe the same instant and were
  free to disagree by a second.

- **`dir(juniper_service_core)` no longer hides the module's own attributes**
  (`APD-SVCCORE-017`). Defining `__dir__` *replaces* the default rather than extending it, so
  returning `sorted(__all__)` made `dir()` a strictly smaller view than the module: `__name__`,
  `__file__`, `__doc__`, `__path__` and every eagerly bound name disappeared. A `__dir__` on a
  PEP 562 module exists to *add* the lazily resolvable names that `globals()` cannot know about,
  not to hide the ones already there. REPL completion and `inspect`-style tooling both read it.

- **WebSocket heartbeat timeouts no longer close with the reserved code 1006.** Both
  `websocket/control_stream.py` and `websocket/training_stream.py` closed a pong-timeout
  connection with `code=1006`. [RFC 6455 §7.4.1](https://www.rfc-editor.org/rfc/rfc6455.html)
  reserves that value and forbids an endpoint from setting it as a Close-frame status — it
  exists for a *receiver* to report a closure that carried no Close frame at all. The
  `websockets` server used under uvicorn enforces this and raises on serialization, so the
  close frame never reached the peer: the client was left holding a silent half-open socket
  with no code and no reason string. Both sites now close **1011** with reason
  `"Heartbeat timeout: no pong or traffic within <N>s"`, matching the fix `juniper-cascor`
  already applied to its own copies after the 2026-07-10 control-WS incident. The timeout and
  ping interval are also now included in the timeout log line. Guarded by an AST-based
  anti-resurrection test so a new handler cannot reintroduce 1006.

### Security

- **The 401 path is no longer unthrottled.** `SecurityMiddleware` runs authentication before the
  identity-keyed `RateLimiter`, which is correct — a rejected request must not spend a legitimate
  caller's quota, and the limiter's bucket key depends on the auth result (`key:{api_key}`, else
  `ip:{client_ip}`), so limiting first would collapse every authenticated caller behind one NAT
  into a single bucket. But because an auth failure raises before the limiter is ever reached,
  **failed authentication consumed no budget at all**: credential guessing and garbage-credential
  floods were rate limited by nothing.
  The fix is not to reorder — that trades a real protection for a worse one — but to add a second,
  coarse limiter ahead of authentication. See `FailedAuthThrottle` above.

- **The OpenAPI document is no longer served to unauthenticated callers.** `/docs`,
  `/openapi.json` and `/redoc` were in `EXEMPT_PATHS`, and `_is_exempt` is a bare membership test
  evaluated *regardless of whether any API key is configured*. Listing a doc path there therefore
  did not "enable" the document — it **published** it. Because `create_app` also passed no
  `docs_url` / `redoc_url` / `openapi_url`, FastAPI's defaults mounted all three unconditionally,
  so every consumer that used the factory served its complete API surface — every route, schema
  and parameter — to callers with no credentials, even with auth configured and required.
  This is the sibling of `APD-DATA-024` (juniper-data#295) and, unlike the cascor copy, it was
  **live**: `juniper-recurrence` is the sole production consumer of this middleware, it mounts the
  document, and it publishes a host port with `REQUIRE_AUTH` defaulting to true.
  The fix follows the posture already chosen for juniper-data: the three paths are removed from
  `EXEMPT_PATHS` so `SecurityMiddleware` authenticates `/openapi.json` like any other route, and
  `create_app` gains **`explorers_enabled`** (default `True`) to unmount `/docs` and `/redoc` when
  auth is on. The explorers are browser pages that fetch the document by XHR with no `X-API-Key`
  header, so mounting them behind the key would serve a page that can only 401 — while leaving
  them exempt looks like "behind the key" and is in fact "open to everyone". A secured deployment
  stays self-describing to *authenticated* callers instead of silently schema-less.
  **Consumer action required**: pass `explorers_enabled=not settings.api_keys` to `create_app`.
  The default preserves the previous behavior for deployments that run without auth.
  Pinned by `tests/test_security_middleware_exempt_paths.py`, which asserts the paths' **absence**
  — the regression is additive, so presence-only tests cannot catch it.

## [0.5.1] - 2026-08-09

### Fixed

- **`APIKeyAuth` blank/whitespace-only configured keys no longer enable auth** — aligns with
  `auth_posture.real_keys` so an empty/placeholder secret file cannot leave auth "enabled"
  while accepting an empty `X-API-Key` via `compare_digest("", "")`.
- **Control / worker WebSocket JSON-valid non-object frames fail closed** — arrays / scalars /
  `null` no longer AttributeError on `msg.get` in the control receive loop or worker
  registration handshake; control closes `1003` with `"Invalid control message"`, worker
  registration closes `4008` without registering.
- `WorkerCoordinator.submit_result` now rejects results from a worker that does not own the
  task (`assigned_worker_id is None` or `!= worker_id`) **before** protocol parse — closes the
  cross-worker / unassigned accept footgun that left the assignee busy while a stranger's
  result was collected.
- `WorkerCoordinator.submit_result`: when `parse_result` returns `None`, clear
  `task.assigned_worker_id` and requeue onto `_unassigned_tasks` (in addition to
  `complete_task(..., success=False)`). Pre-fix the worker went idle while the
  task stayed assigned-but-not-queued, so `has_pending_tasks()` went false and a
  later `_check_task_timeouts` sweep could `complete_task` a *newer*
  `active_task_id` on the same worker. `_check_task_timeouts` now only frees the
  worker when `registry.active_task_id` still matches the timed-out task.
- `juniper_service_core/_version.py` `__version__` healed `0.4.0` -> `0.5.0` (the ml#701 stale-dunder class, second live instance — undetected for five days because no gate existed; healed in juniper-ml#702). The 0.5.0 wheel on PyPI carries correct metadata but its `__version__` dunder reports `0.4.0`; this patch release ships the corrected dunder. The release-train now bumps a static package's `_version.py` in lockstep with `pyproject.toml` (juniper-ml#710) and a generic gate guards the class.

## [0.5.0] - 2026-07-17

### Added

- **`enforce_auth_posture(...)`** (new `auth_posture` module) — a boot-time auth-posture
  self-check (**SEC-F01**), the security companion to the E-8 `enforce_dependency_floors`
  check. A service calls it at startup, before binding, passing its resolved API keys and
  whether auth is required in this deployment (`require_auth`); it **fails loud** (logs
  `CRITICAL` and raises `AuthPostureError`) when `require_auth=True` but no real key is
  configured, so the server refuses to start rather than silently serving open. This is the
  failure mode confirmed in the containerized-stack security audit (HO-2): every juniper
  HTTP service computes `enabled = len(api_keys) > 0`, so an empty/placeholder secret
  disables `APIKeyAuth` and serves protected routes unauthenticated — with no startup error
  and a `healthy` health check. Three outcomes: a real key → `INFO` (secured); no key +
  `require_auth` False → loud `WARNING` (running OPEN); no key + `require_auth` True →
  `CRITICAL` + raise. A blank/whitespace key (what an empty secret file resolves to) counts
  as unset. Stdlib-only (preserving the dependency-free top-level import); escape hatch
  `JUNIPER_SKIP_AUTH_POSTURE_CHECK` bypasses the check, logged loudly. Exported lazily:
  `enforce_auth_posture`, `auth_is_configured`, `AuthPostureError`. Consuming services adopt
  it at lifespan (mirroring the E-8 `enforce_dependency_floors(distribution=..., logger=...)`
  adoption) and set `require_auth=True` outside an explicit dev/open profile — a follow-up
  per service, gated on the next `juniper-service-core` release.

### Fixed

- **`[test]` extra now includes `prometheus-client>=0.20.0`** — the `workers/metrics`
  tests exercise `WorkerRegistryCollector` (a `prometheus_client` bridge), but the
  dependency was absent from the `test` extra, so those tests silently **skipped** in CI
  and `workers/metrics.py` under-measured. Adding the pin makes CI exercise them. The
  floor mirrors the sibling `juniper-observability` package. Test-only surface — no
  runtime dependency and no version bump.

### Changed

- **Test coverage lifted** for the `workers/`, `lifecycle/`, `routes/`, and top-level
  `juniper_service_core` sub-modules — part of work-unit **C-4** of the per-file coverage
  rollout ([`notes/JUNIPER_2026-06-30_JUNIPER-ECOSYSTEM_PER-FILE-COVERAGE-ROLLOUT-SCOPING.md`](../notes/JUNIPER_2026-06-30_JUNIPER-ECOSYSTEM_PER-FILE-COVERAGE-ROLLOUT-SCOPING.md)).
  Each named source file reaches ≥90% statement coverage and each of these sub-modules
  ≥95% statement-weighted pooled coverage, via **real tests only** (no source changes).
  The `websocket/` sub-module is lifted in a parallel sibling PR (C-4a); the blocking
  coverage gate is wired in a follow-up PR once both land.

## [0.4.0] - 2026-07-01

### Added

- **`enforce_dependency_floors(...)`** (new `dependency_floors` module) — a boot-time
  dependency-floor self-check (**E-8**). A service calls it at startup, before binding, and
  it **fails loud** (raises `DependencyFloorError` naming dep + floor + installed) if any
  installed `juniper-*` wheel is below the service's declared floor — the automatic
  *prevention* companion to the E-2 env-floor-drift *detector*, which would have caught the
  canopy "green tests / dead app" incident at first start with zero human action. Floors
  resolve from an explicit `{dist: min_version}` mapping, the caller's installed Requires-Dist
  metadata (`distribution=`), or a source `pyproject.toml` (`pyproject_path=`). Stdlib-only
  (`importlib.metadata` / `tomllib`; `packaging` optional), so the dependency-free top-level
  import is preserved. An escape hatch (`JUNIPER_SKIP_DEP_FLOOR_CHECK`) bypasses the check —
  logged loudly — so a false positive can never permanently block a legitimate start.

## [0.3.0] - 2026-06-25

### Added

- **`create_app(lifespan=...)`** — the app factory now accepts an optional FastAPI
  `lifespan` context manager and forwards it to `FastAPI(lifespan=...)`. A consuming
  service can run startup/shutdown hooks (logging configuration, build-info, resource
  setup/teardown) in a lifespan instead of at import time or in its CLI entrypoint.
  Backward-compatible: omitting `lifespan` is unchanged.

## [0.2.0] - 2026-06-21

The **T2 surface** of the OUT-11 service-tier extraction: the full training-lifecycle orchestrator,
generic HTTP routes, snapshot persistence + replay, the websocket subsystem, and the remote-worker
subsystem — all extracted and de-cascored from `juniper-cascor` with zero cascor coupling. Additive
over 0.1.0; cascor is untouched (its adoption of these bases is WS-6's A-phase). The cascade-bound
parts (correlation reduction, the `Task`/`TaskResult` envelope, cascade frames, dataset-swap history)
stay cascor-side per the OUT-11 design audit (OQ-11).

### Added

#### Training lifecycle (threaded) + generic routes (step 1)

- `ServiceLifecycleManager` — the model-agnostic, **background-threaded** lifecycle body that
  model-core's `TrainingLifecycleBase` deferred to WS-2: drives an injected `TrainableModel` through
  `fit()` on a worker thread, tracks a `LifecycleStateMachine`
  (`STOPPED → STARTED → {PAUSED, COMPLETED, FAILED}`, phase = open `str`), folds `TrainingEvent`s into
  a thread-safe `LifecycleMonitor` (live-state snapshot + bounded metric history), and honors
  cooperative pause/stop at event boundaries.
- **Generic HTTP routes** (`juniper_service_core.routes`) — model-agnostic training-control
  (`/v1/training/{start,stop,pause,resume,reset,status,params}`), metrics (`/v1/metrics`,
  `/v1/metrics/history`), dataset (`/v1/dataset`, `/v1/dataset/data`), and read-only
  model-introspection (`/v1/network`, `/v1/network/topology`) routes over the injected lifecycle
  (`app.state.lifecycle`), plus the shared `ResponseEnvelope` / `success_response` (with numpy-scalar
  coercion). Mount via `create_app(routers=build_routers())`.

#### Snapshot persistence + replay (steps 1b / 1c)

- **Snapshot persistence** — a serializer-injected `SnapshotStore` (one bundle directory per
  snapshot: the model written by an injected `juniper-model-core` `ModelSerializer` + a JSON sidecar
  of lifecycle state) plus the `ServiceLifecycleManager` methods `save_snapshot` / `list_snapshots` /
  `get_snapshot` / `load_snapshot` (→ `INVESTIGATING`) / `restore_for_retrain` (→ `STOPPED`) /
  `resume_from_snapshot` (→ `RESUME_READY`), and the `/v1/snapshots` routes (disk I/O off the event
  loop). Enabled only when a service injects a `ModelSerializer` (otherwise the routes return `501`).
- **Snapshot replay** — `ReplaySession` plays a snapshot's stored metric history back as timed frames
  on a background daemon (play / pause / seek / speed / range / stop / status; an injectable
  `on_frame` sink), plus `start_replay` (→ `REPLAYING`) / `replay_control` / `stop_replay` /
  `get_replay_state` and the `POST /v1/snapshots/{id}/replay[/control]` routes.

#### WebSocket subsystem (step 2)

- `juniper_service_core.websocket` — the model-agnostic websocket surface: `WebSocketManager`
  (monotonic sequencing, bounded replay buffer, oversized-message chunking, thread-safe broadcast,
  per-endpoint connection accounting) + the generic message builders (the 7 model-agnostic frames) +
  control-path security (`validate_control_origin` / `LeakyBucket` / `HandshakeCooldown`) + the
  `/ws/training` (metrics stream) and `/ws/control` (command channel) handlers + `build_websocket_router`.
- **Injectable `CommandExecutor`** (default `LifecycleCommandExecutor`) — the control-channel dispatch
  adapter, so a service maps the wire commands onto its own orchestration.
- `attach_websocket` lifecycle→broadcast bridge — live-training **and** replay frames push to
  `/ws/training` clients via the manager's additive `frame_sink`.

#### Worker subsystem (step 3)

- **Worker-pool foundations** (`juniper_service_core.workers`) — `WorkerRegistry` /
  `WorkerRegistration` / `WorkerRegistryFullError` + security primitives (`TLSConfig` mTLS,
  `ConnectionRateLimiter` token-bucket, `AnomalyDetector` over a generic bounded quality `score`) +
  audit (`AuditLogger` / `WorkerMetrics` / `AuditEventType`) + `WorkerRegistryCollector` (a
  `prometheus_client` bridge; configurable `metric_prefix`, pending-tasks via an injected callable).
- **`WorkerCoordinator`** — generic task dispatch / collect / timeout / retry with a worker-liveness
  early-exit and a background health monitor, over an injectable `WorkerTaskProtocol` seam
  (`build_assignment` + `parse_result` + `result_attachments`; the `CommandExecutor` analog). Result
  reduction stays consumer-side (`collect_results` returns the raw list).
- **`/ws/workers` stream** (`worker_stream_handler`) — the machine-to-machine worker channel
  (origin-reject, `X-API-Key` auth, per-source rate-limit, registration handshake with a
  server-assigned id, heartbeat + enriched-field forwarding, dispatch + binary-frame transport), plus
  `attach_worker_pool` app-wiring and `build_worker_router`.

### Changed

- `lifecycle` is now a subpackage (`lifecycle/{sync,manager,monitor,state_machine,snapshots,replay}.py`);
  the synchronous `TrainingLifecycle` / `EventCollector` moved to `lifecycle/sync.py` and are
  re-exported, so `from juniper_service_core.lifecycle import TrainingLifecycle` is unchanged.
- All new lifecycle / route / websocket / worker public names are exported **lazily** via the PEP 562
  `__getattr__` (and listed in the `TYPE_CHECKING` block for CodeQL), so the dependency-free top-level
  import (`import juniper_service_core`) still holds (`fastapi` loads only when a subsystem is accessed).

### Notes

- **Adds a `numpy>=1.24` runtime dependency** (the generic routes marshal inline request arrays at the
  model boundary). It loads lazily with `.routes`, so the dependency-free top-level import is preserved.
- **Cascade-bound parts stay cascor-side** per OQ-11: correlation-based result reduction, the
  `Task`/`TaskResult` envelope, the `cascade_add` / `candidate_progress` frames, topology /
  per-sample-weight replay, and dataset-swap history. cascor adopts the generic bases in WS-6.
- Every generic surface is proven by a both-stacks-green contract test driven by model-core's
  **regression** reference models (the RK-6 guard against classification/cascade assumptions).

## [0.1.0] - 2026-06-14

### Added

- Initial package scaffold for the shared service-tier library (WS-2 of the
  model/middleware refactor).
- `SettingsBase` — `pydantic-settings` base with generic `service_name` / `host` /
  `port` / `log_level` fields; subclasses set their own `env_prefix`.
- `create_app(...)` — model-agnostic FastAPI application factory that mounts the
  generic health router and any service-supplied routers.
- Generic health router (`health_router()`) exposing `GET /v1/health` (liveness) and
  `GET /v1/health/ready` (readiness), plus a `HealthStatus` model.
- Dependency-free top-level import: `import juniper_service_core` exposes only
  `__version__` eagerly; `create_app` / `SettingsBase` load lazily via PEP 562
  `__getattr__`.
- Generic service-infra extraction from `juniper-cascor` (de-cascored, zero cascor
  coupling): `security` (`APIKeyAuth`, `RateLimiter`, `api_key_header`, plus the
  config-injected `build_api_key_auth` / `build_rate_limiter` factories replacing
  cascor's global-settings singletons), `secrets` (`get_secret` Docker file-secret
  reader), and `middleware` (`SecurityHeadersMiddleware`, `RequestBodyLimitMiddleware`,
  `SecurityMiddleware`, `EXEMPT_PATHS`) — with cascor's `cascor_constants` body-size /
  status-code imports replaced by local module constants. All exported lazily via the
  PEP 562 `__getattr__` so the dependency-free top-level import still holds.
- `launcher` — generic subprocess-managed companion-service runner extracted from
  `juniper-cascor` (de-cascored, zero cascor coupling): `ManagedService` (subprocess
  wrapper with `is_running` / `terminate`), `wait_for_health` (poll an HTTP health
  endpoint), `start_service` (`Popen` a service and wait for health), plus the
  `atexit`-registered cleanup of the module-level active-services registry. Cascor's
  `cascor_constants` timeout/interval imports are replaced by local module constants,
  and the log-dir resolution is generic (`JUNIPER_SERVICE_LOG_DIR`, else `./logs`).
  Exported lazily via the PEP 562 `__getattr__` (stdlib-only, so the dependency-free
  top-level import still holds).
- `lifecycle` — the **synchronous** `TrainingLifecycleBase` body: `TrainingLifecycle`
  drives a `juniper-model-core` `TrainableModel`'s `fit()` to completion and forwards its
  `TrainingEvent`s to the injected sink, stamping a monotonic run-scoped `seq` so the
  lifecycle owns event ordering; plus an `EventCollector` ordered sink. Growable models
  grow inside `fit()` (model-core contract), so this one body drives both fixed-topology
  and growable models. The threaded / FSM / worker-coordinated bodies (OQ-11) are
  deferred. Exported lazily so the dependency-free top-level import still holds.
- Publish (`publish-service-core.yml`) and CI (`ci-service-core.yml`) workflows.

### Notes

- Additive only. Extracts cascor's generic service infra (security / secrets / middleware /
  launcher); the websocket / worker / generic-route helpers are not extracted yet.
- The `lifecycle` body adds a dependency on **`juniper-model-core`** (the model contract).
  **Publish-first:** `juniper-model-core` must be on PyPI before `juniper-service-core` is
  published; in the monorepo, CI installs it editable from the sibling subdir first. The
  dependency-free top-level import is preserved (the lifecycle module is imported lazily).
- Published to PyPI 2026-06-16 (tag `juniper-service-core-v0.1.0`).

[Unreleased]: https://github.com/pcalnon/juniper-ml/compare/juniper-service-core-v0.2.0...HEAD
[0.2.0]: https://github.com/pcalnon/juniper-ml/releases/tag/juniper-service-core-v0.2.0
[0.1.0]: https://github.com/pcalnon/juniper-ml/releases/tag/juniper-service-core-v0.1.0
