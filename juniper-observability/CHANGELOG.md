# Changelog

All notable changes to the `juniper-observability` package are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html)
with [PEP 440](https://peps.python.org/pep-0440/) pre-release identifiers.

## [Unreleased]

## [0.5.2] - 2026-12-31

### Security

- **`probe_dependency` no longer puts the dependency's URL or an exception's text in the status it returns** (security
  audit finding SEC-F35). The readiness routes that return it answer without authentication. `message` is now
  `reachable` or `probe failed; see the service log`; a failure logs the name, the URL and the exception at WARNING.
  `name`, `status` and `latency_ms` are unchanged. A consumer that parses `message` for the URL or the exception's
  name must read the log instead.

## [0.5.1] - 2026-12-30

### Changed

- **The juniper-logging dependency admits 0.2.x** (`juniper-logging>=0.1.1,<0.3.0`, was `<0.2.0`). juniper-logging
  0.2.0 changes one default: `default_mode()` reads "under systemd" from the process's own stdout and stderr, no longer
  from an inherited `INVOCATION_ID` or `JOURNAL_STREAM` (§1.2 of
  `notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`). So with juniper-logging 0.2.x
  installed, `configure_logging` defaults to custom mode (its own file and the console) in an IDE terminal, an agent
  session or under a launcher that redirects output to a file, where 0.1.x gave 12-factor mode. A unit whose output
  goes to the journal still defaults to 12-factor. A unit that sends both streams elsewhere
  (`StandardOutput=append:<file>`) now defaults to custom and sets `JUNIPER_<APP>_LOG_MODE=12factor` itself. The floor
  does not move, so which default applies follows the installed juniper-logging; a mode set by any route outranks both.

### Fixed

- **The sdist carries every Python file under `tests/`.** setuptools puts `tests/test*.py` in an sdist by default and
  nothing else from `tests/`, and the package had no `MANIFEST.in`, so 0.5.0's sdist lacks the empty
  `tests/__init__.py`. Nothing fails for it: the suite passes from the unpacked 0.5.0 sdist. `MANIFEST.in` now includes
  every Python file under `tests/`, and the package's CI build job fails when the sdist lacks a tracked file there, so
  a conftest or helper added later cannot be left out. The wheel is unchanged.

## [0.5.0] - 2026-12-27

### Changed

- **juniper-observability depends on juniper-logging** (`>=0.1.1,<0.2.0`, stdlib-only; 0.1.0 reached TestPyPI only; PR 1.5 of
  `notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`), and `configure_logging` sets the
  root logger up through `juniper_logging.configure` (LR-13, LR-15, LR-51). Breaking for 0.5.0:
  - **An unknown level or format raises `ValueError`** naming its source. Until now an unknown level meant INFO
    and any format other than `json` meant text. The level takes juniper-logging's whole table (`STATUS`,
    `VERBOSE`, `TRACE`, `FATAL` included), in any case.
  - **The mode decides where records go.** In 12-factor mode (the default under k8s, systemd or a container) every
    record goes, one line each, to stdout, where it went to stderr. In custom mode (the default elsewhere) the
    process writes its own file, `<app>.<pid>.log` under `$XDG_STATE_HOME/juniper/<app>/logs`, and the console.
    `mode=` sets it, and so do `JUNIPER_<APP>_LOG_MODE` and `JUNIPER_LOG_MODE`, where `<APP>` is the service name
    without `juniper-` (`juniper-data` reads `JUNIPER_DATA_LOG_MODE`).
  - **The text line is juniper-logging's**, `[file: function:line] (2026-09-01T10:35:59.045Z) [LEVEL] message`.
    `DEFAULT_LOG_FORMAT_PLAIN` stays exported but is no longer used.
  - `log_level` and `log_format` accept `None`, which resolves them from the environment, config and defaults.
    `configure_logging` returns juniper-logging's `LoggingSetup`.
- **`JuniperJsonFormatter` builds on juniper-logging's `JsonFormatter`**: every key it emitted is still there, the
  `timestamp` is ISO 8601 UTC with milliseconds, and it adds `level_no`, the OpenTelemetry `severity_number` and
  `severity_text`, `syslog_severity`, and the call site (`file`, `function`, `line`) (LR-14). It takes an optional
  `channel`.

## [0.4.4] - 2026-11-30

### Added

- **`configure_sentry` takes `profile_session_sample_rate` and `profile_lifecycle`** (keyword-only, default
  `None`), and passes each to `sentry_sdk.init` only when it is given, under the same names on sentry-sdk 2.x and
  3.x: every release from 2.35.0 to 3.0.1 published by 2026-11-30 takes both. A call without them passes exactly
  0.4.3's options. juniper-cascor's bootstrap `sentry_sdk.init` passes `profile_session_sample_rate=1.0` and
  `profile_lifecycle="trace"`, and its port to `configure_sentry` needs both (the Overtoad's ruling of 2026-11-29: a
  patch, 0.4.4; R-OBS-SC-3's scrubbing work moves to 0.4.5).
  - `None` means "not given": `configure_sentry` passes nothing, and the SDK's default applies. Passed to
    `sentry_sdk.init` itself, `profile_lifecycle=None` would match neither lifecycle, and the SDK would never start
    the profiler, not even through `sentry_sdk.profiler.start_profiler()`. Neither value is validated: for a
    lifecycle other than `"trace"` or `"manual"` the SDK profiles nothing, without an error.
  - With `"trace"`, in a session that `profile_session_sample_rate` sampled (1.0 always does), the SDK profiles every
    thread while a sampled trace runs, including a trace that a caller's `sentry-trace` header marks sampled, even at
    a `traces_sample_rate` of 0.0. `"manual"`, the SDK's default, profiles only between
    `sentry_sdk.profiler.start_profiler()` and `stop_profiler()`.
  - A profile chunk carries no frame locals, request data or source context: its frames are code locations, and it
    names the process's threads (measured on the wire on 2.35.0, 2.77.0 and 3.0.1). It passes through none of
    `configure_sentry`'s hooks. `tests/test_sentry_profiling.py` checks that no frame carries a key but `abs_path`,
    `module`, `filename`, `function`, `lineno` and `in_app`, and that a secret held in the sampled handler's locals and
    sent in its headers reaches no byte of the wire.
  - **One continuous profiler per process.** A later `sentry_sdk.init` in the same process, a consumer's own
    included, can turn profiling off or leave an earlier init's profiler running, depending on the sentry-sdk release
    (2.38.0 changed it) and that init's options. A consumer that initializes more than once must pass the same
    profiling options each time. `tests/test_sentry_profiling.py` runs each case in a fresh child interpreter for that
    reason.

## [0.4.3] - 2026-11-26

### Fixed

- **`configure_sentry` works on sentry-sdk 3.x, and the `sentry` and `test` extras admit it
  (`sentry-sdk[fastapi]>=2.35.0,<4`).** sentry-sdk 3.0.0 (PyPI, 2026-11-23 09:30Z) removed four of
  the options `configure_sentry` passed (`send_default_pii`, `include_local_variables`,
  `enable_logs` and `before_send_transaction`), and its `sentry_sdk.init` raises
  `TypeError: Unknown option 'send_default_pii'`. The published 0.4.2 admits 3.x, so a fresh
  `[sentry]` install raised at startup whenever a DSN was set, and 20 tests in `tests/test_sentry.py`
  failed. juniper-ml#2608 capped the extras below 3 on `main`; that cap never shipped, and this
  replaces it (Overtoad ruling, 2026-11-24). The installed SDK's major decides which options are
  passed. On 2.x they are unchanged. On 3.x:
  - `data_collection` carries the same choices. `user_info` is
    `send_pii`. Without `send_pii` no cookie is collected, and with it only the cookies' names. The
    request-header denylist also names the seven headers the hook scrubs, and without `send_pii`
    `X-Forwarded-For` and `X-Real-IP` too: 2.x removed both unless `send_default_pii` was on, and
    3.x's denylist matches neither. `stack_frame_variables` is off. With the SDK's defaults, 3.0.0
    sent every frame's locals (the request's raw headers among them) and the client's address.
  - 3.0.0 deleted 2.x's `EventScrubber`, which by default redacted denylisted names (`password`,
    `api_key`, `token` ...) in request headers, request bodies, `extra`, `user`, breadcrumb data and
    span data, and without `send_default_pii` also its PII names (`ip_address`, `remote_addr`,
    `x_forwarded_for`, `x_real_ip`). On 3.x the hooks apply both of 2.76.0's lists themselves, the PII
    one unless the active client is the one `configure_sentry(send_pii=True)` made and its `user_info`
    is on: a later `sentry_sdk.init` gets 2.x's default, no PII. On 2.x they leave those containers to
    the SDK, so what 2.x sends is unchanged on every 2.x: 2.35.0 matches names without reading `-` as
    `_`, so a second pass there would have changed it. `data_collection` also turns
    off what 2.x did not collect without `send_default_pii` and 3.x's defaults do: SQL parameters
    and redis arguments (never), queue job arguments, GenAI and MCP inputs and outputs, GraphQL
    documents and variables (only with `send_pii`). 3.x sends no request bodies until R-OBS-SC-3
    decides them, and `attach_stacktrace` is off, as on 2.x. A sentry-sdk major other than 2 or 3,
    or a `VERSION` that does not start with ASCII digits, initializes nothing. A stand-in module
    without a string `VERSION` (juniper-data's and juniper-cascor's tests use one; a `MagicMock` is
    one too) gets 0.4.2's options.
  - 3.x streams spans in place of transactions, and the server span carries each request header as
    an `http.request.header.<name>` attribute. A second hook, installed as `before_send_span`,
    filters the seven headers there. The SDK's denylist matches no term in
    `sec-websocket-protocol`, so with its defaults juniper-canopy's WebSocket key reached every span,
    and every error event, raw (measured on 3.0.0). The hook never raises and always returns the
    span: 3.0.0 sends the original span when `before_send_span` raises.
  - 3.x installs no logging integration by default, so an ERROR record became neither an error
    event nor a Sentry Log. `configure_sentry` passes it with `event_level=logging.ERROR`, which is
    how 2.x behaved by default.
  - Left to R-OBS-SC-3, as before: query strings, Sentry Logs, request bodies, breadcrumbs and
    exception values. On 3.x the SDK's own denylist filters a query parameter whose name matches it
    (`?api_key=` among them); 2.x sends the query string raw.
- Pinned in `tests/test_sentry.py`, which holds 197 tests where it held 75. The option tests check
  both majors' options whichever SDK is installed, and the wire tests run the installed SDK. CI runs
  them under both majors: the `test` job resolves 3.x, and a new `test-sentry-sdk-2` job holds
  sentry-sdk below 3, which resolves the newest 2.x (the 2.35.0 floor is tested locally, not in CI). `util/ad-hoc/2026-11-24_sentry_sdk_major_wire_probe.py` in juniper-ml prints what each
  item carries on either major.

## [0.4.2] - 2026-11-08

### Security

- **Transactions are scrubbed too: `configure_sentry` installs its hook as
  `before_send_transaction`** (round-42 finding F2, consolidated-plan item P3-07). The SDK never
  hands a transaction to `before_send`, so the hook never saw one. Under `send_pii=True` the SDK's
  own header filter is off, and its `EventScrubber` redacts by name, with `x_api_key` on its
  denylist but not `x-api-key`. So every sampled transaction carried the raw `X-API-Key` header,
  while the error events beside it did not. The round-42 validation reproduced it on sentry-sdk
  2.58.0 and 2.70.0 (2026-09-24), and juniper-ml's
  `util/ad-hoc/2026-11-08_p3_07_sentry_wire_probe.py` on 2.74.0. The hook is installed whatever
  `traces_sample_rate` says: even at 0.0 the SDK sends a transaction that the caller's
  `sentry-trace` header marks sampled. Only juniper-data can turn `send_pii` on
  (`JUNIPER_DATA_SENTRY_SEND_PII`; opt-in and off by default, and no deploy config sets it).
  juniper-cascor and juniper-canopy never pass it, and juniper-cascor's own `sentry_sdk.init` in
  `main.py` sets `send_default_pii=False`.
- **The hook also redacts the request's parsed `cookies`.** Under `send_pii=True` the Starlette
  and FastAPI integrations add `request.cookies`, the `Cookie` header parsed into names and
  values, beside the header the hook already filtered. The SDK's denylist redacts a cookie by name
  (`session`, `csrftoken` and others), so a cookie under any other name reached the wire, in error
  events and in transactions. Every value of a non-empty `cookies` dict is now `[Filtered]`, and
  its names are kept. A non-empty `cookies` of any other shape (a raw header string, a list of
  pairs) is dropped: the protocol reads a string as a raw `Cookie` header, which a bare
  `[Filtered]` is not. An absent or empty one is left alone. This was found while reproducing F2
  (2026-11-08) and is not in the round-42 register. juniper-data neither sets nor reads a cookie,
  but a client's cookies reached its events whenever `send_pii` was on.
- **Four more headers are scrubbed: `Proxy-Authorization`, `Sec-WebSocket-Protocol`,
  `X-CSRF-Token` and `X-XSRF-Token`** (Overtoad ruling, 2026-11-08). `Sec-WebSocket-Protocol` carries
  juniper-canopy's WebSocket key (`bearer, <key>`) when its opt-in `ws_auth_enabled` is on. It and
  the two CSRF tokens are on neither of the SDK's own lists, so they reached Sentry in every error
  event and transaction, under either `send_pii` value (measured on sentry-sdk 2.35.0 and 2.74.0).
  sentry-sdk 2.35.0 lets `Proxy-Authorization` through in both modes too; 2.74.0 filters it.
  **Still open, for 0.4.3** (a follow-up, to be designed and validated on its own): query strings,
  including juniper-canopy's `?api_key=` WebSocket parameter, which reaches Sentry under the
  default `send_pii=False`; Sentry Logs (`enable_logs=True` has no `before_send_log`, so neither
  the hook nor the SDK's scrubber sees a log record, and a uvicorn access line carries its query
  string); request bodies; breadcrumbs; exception values; and `headers` sent as a list of pairs,
  which nothing in Juniper emits.
- Pinned in `tests/test_sentry.py`, which holds 75 tests where it held 33: 3 for F6 under Fixed,
  and 40 for the three entries above and for `before_send` itself (6 of the 40 replace one older,
  unparametrized test of `before_send`).
  Both hooks are asserted on the `init` call, for both `send_pii` values at three sample
  rates. The header and cookie handling is unit-tested. `TestNoSensitiveRequestValueReachesTheWire`
  sends one request carrying a secret in the seven headers and two cookies through FastAPI and
  the real SDK into a local transport, for a transaction and for an error event. It runs four
  ways: in the production configuration, under both `send_pii` values; at
  `traces_sample_rate=0.0`, which `configure_sentry` itself is given, for an error event and for
  a transaction that a parent-sampled `sentry-trace` header marks sampled; with the SDK's own
  scrubbing turned off, so that only the hook stands between the secret and the wire; and as a
  control, which turns the hook off too and asserts that the harness sees the secret in every one
  of those headers and cookies.

### Fixed

- **The frame-locals backstop is pinned for library frames** (round-42 finding F6). No test frame
  was marked library code (the unit tests' frames carried no `in_app` key, and the wire tests'
  were `in_app: True`), so a backstop that skipped library frames stayed green. Yet a frame in an
  installed package is library code. juniper-data's image installs juniper-data itself
  (`pip install --no-deps .`), so its own `validate` frame is library code there, and an installed
  juniper-service-core's `validate` serializes as `in_app: False`. (The frame of the
  juniper-canopy#683 leak was canopy's own, which runs from source as application code.) The test
  frames are now marked `in_app: False`, a unit test mixes library, application and unmarked
  frames, and a wire test sends a library frame (via `in_app_exclude`) through the real SDK with
  `include_local_variables` on. Tests only: the hook already stripped every frame.
- **The `sentry` and `test` extras require `sentry-sdk[fastapi]>=2.35.0`, not `>=2.0.0`.**
  `configure_sentry` passes `enable_logs`, which sentry-sdk first accepts in 2.35.0. On every
  earlier release each call raised `TypeError: Unknown option 'enable_logs'`. The tests'
  `EventScrubber(pii_denylist=...)` fails on early 2.x releases too. juniper-data, juniper-cascor
  and juniper-canopy declare `sentry-sdk>=2.0.0` themselves rather than through this extra, so
  this floor does not reach them; their locks pin 2.73.0.
- **Correction to the 0.4.1 entry** (round-42 finding F10). Its sentence "Consumers inherit both on
  upgrade, with no code change" was false. No consumer needed a code change, but juniper-data,
  juniper-cascor and juniper-canopy each pinned `juniper-observability==0.4.0` in their locks.
  None received the fix until its lock was refreshed and the consumer was released again; the
  juniper-data and juniper-cascor CHANGELOGs said so. For this release: an image built from a lock
  gets 0.4.2 with that lock's next refresh, and on 2026-11-08 every consumer lock (juniper-data's,
  juniper-cascor's two, juniper-canopy's and juniper-recurrence's) pins 0.4.1. A fresh install
  gets it at once, since no consumer caps it out, and so does `pip install -U
  juniper-observability`. `pip install -U <consumer>` over an environment that holds 0.4.1 keeps
  0.4.1: no consumer requires more than 0.4.1, and pip's default upgrade strategy
  (`only-if-needed`) upgrades a dependency only when the installed version fails the requirement.

## [0.4.1] - 2026-10-09

### Fixed

- **Inbound `X-Request-ID` is validated before propagation** (defect-register `APD-OBS-001`,
  [ml#1156](https://github.com/pcalnon/juniper-ml/pull/1156)). The header is attacker-controlled and
  its value flows into a process-wide `ContextVar` that any consumer may write to a line-oriented
  sink, and that is echoed back on the response. That was contained only *incidentally*, by machinery
  this package does not own: h11 caps the whole request head at `max_incomplete_event_size` (16384 by
  default, and uvicorn leaves it alone) and rejects CR/LF in header values outright. Both are h11
  defaults, so the guarantee was borrowed rather than held. Ingress validation moves it here: a new
  `MAX_REQUEST_ID_LENGTH` (128 — generous beside a 36-character UUID4 or a 55-character W3C
  `traceparent`, small enough not to bloat a log line) and an **allowlist** pattern
  `[A-Za-z0-9._:-]+`, chosen over a denylist because the set of characters safe in *every* downstream
  sink is far easier to enumerate correctly than the set dangerous in any of them. An invalid inbound
  value is replaced with a freshly generated ID rather than rejected.
- **`register_info_or_update` declares its real return type** (defect-register `APD-OBS-003`,
  [ml#1245](https://github.com/pcalnon/juniper-ml/pull/1245)). It returned `Any`, which silently
  laundered the type for every caller. It now returns `Info`, imported under `TYPE_CHECKING` only —
  `prometheus_client` is an optional extra and must never be imported at runtime here, and
  `from __future__ import annotations` makes the annotation a string, so the import costs nothing
  outside a type checker.
- **`__all__` is pinned against the module's actual public surface** (defect-register `APD-OBS-004`,
  [ml#1245](https://github.com/pcalnon/juniper-ml/pull/1245)). A guard test now fails when the two
  disagree, so an export can no longer be added or removed without the advertised surface following.
- **The `py.typed` marker is actually shipped in the wheel** (defect-register `APD-OBS-002`,
  [ml#1237](https://github.com/pcalnon/juniper-ml/pull/1237)). The package carried the
  `Typing :: Typed` classifier while the marker was not included as package data, so every consumer's
  type checker silently treated this package as untyped. Part of the six-sub-package packaging sweep.

> These four entries are a **backfill**: the changes shipped between 0.4.0 and this release with an
> empty `[Unreleased]` section, which is what the release-train detector reported as
> "CHANGELOG [Unreleased] has no feature/fix/security bullets (under-documented)". All four are
> fixes; none adds package-level public API — `is_valid_request_id` and `MAX_REQUEST_ID_LENGTH` are
> module-level and are not exported from `juniper_observability.__init__`. The bump this documents is
> therefore a **patch**, which is what `detect.py --local-git` proposes for this package.

### Security

- **`configure_sentry` no longer sends frame-local variables to Sentry.** It now passes
  `include_local_variables=False` to `sentry_sdk.init`. The SDK default is `True`, which snapshots
  every frame's locals into each error event. The validation of juniper-canopy#683 (2026-09-24)
  showed what that costs. An anonymous request with `X-API-Key: \xa0` made `hmac.compare_digest`
  raise `TypeError` inside `APIKeyAuth.validate`, and the error event carried the comparison
  loop's local `candidate`: the **real configured key**. The SDK's own `EventScrubber` did not
  catch it, because it redacts locals by name. `api_key`, the presented key, is on its default
  denylist; `candidate` is not. No name list can be complete, so no locals are captured at all, and
  there is deliberately no parameter to turn them back on. The Overtoad ruling "Fix everywhere now"
  (2026-09-24).
- **The `before_send` hook also deletes frame `vars`**, as defense in depth. It covers every
  `exception.values[*].stacktrace`, every `threads.values[*].stacktrace` and the top-level
  `stacktrace`. The option covers the SDK's own capture paths but not the opt-in
  `PureEvalIntegration`, whose event processor writes frame `vars` without consulting it
  (sentry-sdk 2.58.0), and event processors run before `before_send`. The hook keeps its name,
  `_strip_sensitive_headers`, because juniper-data and juniper-cascor import it by that name.
- **Consumers inherit both on upgrade, with no code change.** juniper-data, juniper-canopy and
  juniper-cascor's service path all delegate to `configure_sentry`. Pinned in `tests/test_sentry.py`
  (18 new tests): the keyword is asserted, the hook is tested at every frame location, and
  `TestNoSecretLocalReachesTheWire` drives the real SDK into a local transport. There, a frame that
  dies holding the key as `candidate` puts no byte of it on the wire, through `capture_exception`
  and through the logging path uvicorn uses, with each layer disabled in turn. A control asserts
  that the harness does see the leak when both layers are off. Each of the five mutations in
  juniper-ml's `util/ad-hoc/2026-09-24_bytes_compare_sentry_locals_verify.py` fails the suite.

## [0.4.0] - 2026-06-14

### Added

- **Build provenance.** ``set_build_info(namespace, version, *, git_sha=None,
  build_date=None)`` now accepts keyword-only ``git_sha`` and ``build_date``
  and, when provided, emits them as additional labels on the
  ``<namespace>_build`` Info metric so the deployed source revision is
  visible in Prometheus/Grafana. They are omitted (not blank) when ``None``.
- ``ReadinessResponse`` gains optional ``git_sha`` / ``build_date`` fields
  (default ``None``) so ``/v1/health/ready`` can carry the same provenance.

Both changes are additive and backward-compatible: existing two-argument
``set_build_info`` callers and pre-0.4.0 ``ReadinessResponse`` consumers are
unaffected (no public-symbol change). This is the foundation release for the
ecosystem build-provenance / stale-image-detection effort — see juniper-ml
``notes/JUNIPER_2026-06-14_JUNIPER-ECOSYSTEM_BUILD-PROVENANCE-DESIGN.md``. Consumers wanting the
provenance labels should pin ``juniper-observability>=0.4.0``.

## [0.3.1] - 2026-05-30

### Changed

- **``MetricsAuthMiddleware`` now logs the deny reason when
  ``scope["client"][0]`` is not a parseable IP.** Previously the
  ``except ValueError`` branch was silent (``pass``) — operators saw
  only a 403 with no signal to distinguish "legitimately blocked
  scraper" from "ingress / sidecar is putting a hostname into
  ``scope["client"][0]``". The new behavior emits a
  ``logging.warning`` on the
  ``juniper_observability.middleware.metrics_auth`` logger with the
  offending ``client_ip`` repr so the misconfiguration is visible at
  the first denied scrape.

  This aligns the shared middleware with the implementation
  juniper-cascor carried inline in its
  [#313](https://github.com/pcalnon/juniper-cascor/pull/313) merge,
  which had been logging the same warning since promotion of the
  inline copy. Consumers migrating from those inline copies to the
  shared wrapper now see identical observability behavior. The
  deny outcome (403, no fall-through to the wrapped app) is
  unchanged.

  New regression test ``test_malformed_client_address_logs_warning``
  in ``tests/test_metrics_auth_middleware.py`` pins the new log
  record — message must contain ``"unparseable client IP"`` and the
  ``repr`` of the offending value. The pre-existing
  ``test_malformed_client_address_rejects`` continues to pin the
  403.

  Consumers should pin ``juniper-observability>=0.3.1`` if they
  rely on the new deny-reason warning. The migration follow-ups
  (juniper-data + juniper-cascor swap inline copy for shared
  import) move to this floor going forward.

## [0.3.0] - 2026-05-29

### Added

- **``MetricsAuthMiddleware``** — IP-allowlist ASGI wrapper for
  ``/metrics`` mounts. Promoted from the inline duplicates that
  shipped in juniper-data
  [#157](https://github.com/pcalnon/juniper-data/pull/157) and
  juniper-cascor
  [#313](https://github.com/pcalnon/juniper-cascor/pull/313). Two
  consumers maintaining the same shape was the deferred follow-up in
  POC remediation §6 ("Promote ``MetricsAuthMiddleware`` to
  ``juniper-observability``"); this release fires that trigger.

  Public surface added to ``juniper_observability``:

  - ``MetricsAuthMiddleware`` — the ASGI wrapper. Bare-IP and CIDR
    allowlist with IPv6 zone-id strip and IPv4-mapped IPv6 unwrap so
    Docker bridge clients appearing as ``::ffff:172.18.0.5`` match an
    IPv4 ``172.18.0.0/16`` allowlist entry. Returns 403 from the
    middleware (no fallthrough to the wrapped app) when the client IP
    is missing, malformed, or not in any allowlist network. Non-HTTP
    scopes (WebSocket, lifespan) pass through.
  - ``METRICS_DEFAULT_TRUSTED_IPS = ("127.0.0.1", "::1")`` — loopback-
    only default consumed when ``trusted_ips`` is ``None``. Mirrors the
    per-service ``Settings.metrics_trusted_ips`` defaults.
  - ``parse_trusted_networks(raw) -> tuple[TrustedNetwork, ...]`` —
    compiles bare-IP literals and CIDR strings to ``ip_network``
    objects. Fail-loud on unparseable entries — operator typos
    surface as ``ValueError`` at init, not as silent 403s on every
    scrape. Per-service fail-loud Pydantic ``field_validator`` calls
    this same function so the error surfaces at ``Settings()``.
  - ``normalize_client_ip(client_ip) -> IPv4Address | IPv6Address`` —
    strips IPv6 zone-ids and unwraps IPv4-mapped IPv6.
  - ``TrustedNetwork`` — type alias for ``Union[IPv4Network, IPv6Network]``.

  Public-API regression test (``tests/test_public_api.py``) updated
  to pin the seven new symbols + the version bump.

  Consumers should pin ``juniper-observability>=0.3.0`` going forward.
  Migration follow-ups in juniper-data and juniper-cascor (replace
  inline copy with import from this package) are tracked in the
  deploy-side PR queue.

  New regression test ``tests/test_metrics_auth_middleware.py`` (22
  cases) pins: default constant, ``parse_trusted_networks`` host-
  network widening for bare IPv4/IPv6 + mixed + fail-loud,
  ``normalize_client_ip`` zone-strip + ipv4-mapped unwrap + passthrough,
  middleware default-loopback allow/reject, CIDR v4 allow + miss,
  mixed CIDR + literal, CIDR v6, ipv4-mapped IPv6 against IPv4 CIDR
  (the docker-bridge regression), IPv6 zone-id strip, malformed
  client rejects, missing-client rejects, invalid-CIDR raises at
  init, non-HTTP scopes pass through, response passthrough verbatim,
  and a source-level guard that the ``metrics_auth`` module does not
  import starlette (kept ASGI-only so future consumers can strip the
  starlette runtime dep if they only want this surface).

### Changed

- ``PrometheusMiddleware.__init__`` and ``set_build_info`` now use the
  canonical ``register_or_reuse`` / ``register_info_or_update`` helpers
  introduced in ``0.2.0`` instead of inlining the try/except + REGISTRY-
  lookup pattern. Pure internal refactor — production behavior and the
  collectors' wire format are unchanged. Phase 1 of the migration plan
  in ``notes/observability/JUNIPER_2026-05-05_JUNIPER-ML_REGISTER-OR-REUSE-HELPER-DESIGN.md``.

## [0.2.0] - 2026-05-05

Minor bump for additive new public API surface. No breaking changes vs `0.1.1`; existing consumers of `PrometheusMiddleware`, `set_build_info`, `configure_logging`, etc. continue to work unchanged. Recommended pin for new consumers: `juniper-observability>=0.2.0`.

### Added

- ``juniper_observability.prometheus_helpers`` — four idempotent
  ``prometheus_client`` collector helpers retiring the ~10 inline
  copies of the same try/except pattern that had accumulated in
  consumer repos through 2026-05-04. Public API:
  - ``register_or_reuse(factory, name, *args, **kwargs)`` —
    adopt-existing on duplicate (the default choice for almost every
    call site; samples preserved, latest call's args ignored).
  - ``register_fresh(factory, name, *args, **kwargs)`` —
    drop-and-recreate on duplicate (samples discarded, latest call's
    args take effect). Use only when test fixtures or migrations
    intentionally want different buckets/labels.
  - ``register_info_or_update(name, description, **info_labels)`` —
    sugar over ``register_or_reuse`` for the ``Info`` collector type.
  - ``lazy_register_or_reuse(factory, name, *args, **kwargs)`` —
    cached ``register_or_reuse`` for the lazy-init sentinel pattern;
    process-wide module-private cache keyed by metric name.
  All four lazy-import ``prometheus_client`` so callers without the
  optional dependency only pay the import cost on the path that
  actually needs the SDK.
- ``juniper_observability.testing`` (new sub-module) —
  ``reset_prometheus_registry`` pytest fixture replacing the file-
  scoped autouse fixtures consumer test suites had been hand-rolling.
  Function-scoped, opt-in; consumers wire it autouse in their own
  ``conftest.py``. Caused the juniper-data ``TestSEC16MetricsAppIntegration``
  failure on 2026-05-04 because the file-scoped variant only saw
  collectors registered during its own tests.

### Notes

- See
  ``notes/observability/JUNIPER_2026-05-05_JUNIPER-ML_REGISTER-OR-REUSE-HELPER-DESIGN.md``
  in the juniper-ml repo for the full analysis, design rationale,
  trade-off comparison vs cascor's pre-existing ``_register_or_reuse``,
  and the phased migration plan for the 11 production call sites.

## [0.1.1] - 2026-04-29

### Changed

- **First stable promotion** (METRICS-MON R2.1.3 / seed-06). Promoted from pre-release to stable now that the first consumer (juniper-data, [pcalnon/juniper-data#60](https://github.com/pcalnon/juniper-data/pull/60)) has shipped without surfacing a wire-format regression. **No public-API changes** vs `0.1.1a` — same surface, same behavior; only the version string and trove classifier change.
- Trove classifier moved from `Development Status :: 3 - Alpha` to `Development Status :: 4 - Beta` to reflect the 0.1.x stability commitment.
- Consumers should pin `juniper-observability>=0.1.1` going forward. Existing pins of `>=0.1.0a0` / `>=0.1.1a` continue to resolve to the latest published version, which is now `0.1.1`.

### Notes

- The previous alphas (`0.1.0a0`, `0.1.1a`) remain on PyPI for reproducibility of historical builds. Yanking is intentionally avoided; consumers can downgrade in a hotfix scenario by pinning explicitly.

## [0.1.1a] - 2026-04-28

### Changed

- First publishable alpha. Republishes the `0.1.0a*` source tree under a clean PEP 440 alpha version (`0.1.1a`) following pending-publisher reconfiguration on TestPyPI / PyPI. No source changes from `0.1.0a2`; the bump is required to obtain a fresh, never-uploaded version after the earlier publish attempts under `0.1.0a0` / `0.1.0a2` failed at the trusted-publisher handshake.

### Notes

- `juniper-observability` is not yet wired into the `juniper-ml[all]` extras. It will be added once the alpha graduates and downstream services start importing from it as part of the METRICS-MON R2.1 migration.

## [0.1.0a0] - 2026-04-28 (unpublished)

Initial source drop, never released to PyPI / TestPyPI.

### Added

- **Health models** — Pydantic `DependencyStatus` and `ReadinessResponse` for the standard `/v1/health/ready` response shape used by every Juniper server.
- **`probe_dependency`** — synchronous HTTP health-check helper that returns a populated `DependencyStatus`.
- **Structured logging** — `JuniperJsonFormatter` plus the `configure_logging` helper, with `request_id` propagation across log records.
- **Middleware**
  - `RequestIdMiddleware` — assigns / forwards the `X-Request-ID` header and binds it to the logging context.
  - `PrometheusMiddleware` — request-count + latency middleware with bounded label cardinality per the R1.1 cross-service contract (`UNMATCHED_ENDPOINT_LABEL`).
- **Cross-service constants** — `UNMATCHED_ENDPOINT_LABEL`, `READINESS_HEADER`, `LIVENESS_TICK_BUDGET_MS`, `LIVENESS_STALENESS_SECONDS` (pinned from the R1.1 / R1.2 / R1.3 contracts).
- **Prometheus utilities** — `get_prometheus_app` (mountable ASGI app) and `set_build_info` (for setting the `*_build_info` gauge from `pyproject.toml` metadata).
- **Sentry init** — `configure_sentry` with the SEC-10 `before_send` hook always installed.
- **Package extras** — `[prometheus]`, `[sentry]`, `[all]`.
- **Docs** — design + 5-PR migration sequence in `notes/legacy/METRICS_MONITORING_R2.1_SHARED_OBSERVABILITY_DESIGN_2026-04-28.md` (parent juniper-ml repo; archived to `notes/legacy/` 2026-05-05).

### Notes

- Per-service metric definitions intentionally stay in their owning repo and use the lazy-init pattern with `prometheus_client` directly. This package only exposes cross-cutting infrastructure.

[Unreleased]: https://github.com/pcalnon/juniper-ml/compare/juniper-observability-v0.1.1...HEAD
[0.1.1]: https://github.com/pcalnon/juniper-ml/releases/tag/juniper-observability-v0.1.1
[0.1.1a]: https://github.com/pcalnon/juniper-ml/releases/tag/juniper-observability-v0.1.1a
