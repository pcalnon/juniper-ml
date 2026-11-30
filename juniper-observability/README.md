# juniper-observability

[![PyPI](https://img.shields.io/pypi/v/juniper-observability)](https://pypi.org/project/juniper-observability/)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](../LICENSE)

**Shared observability primitives for the Juniper platform — health models, structured logging,
middleware, and crash-safe Prometheus collector registration.**

`juniper-observability` is the single place every Juniper service gets its cross-cutting observability
wiring, so each service doesn't re-implement it: Pydantic health-response models for the
`/v1/health/ready` endpoint, structured-JSON logging with `request_id` propagation, the Starlette
`RequestIdMiddleware` and `PrometheusMiddleware`, **idempotent `prometheus_client` collector helpers**,
the matching pytest reset fixture, and Sentry initialization.

The collector helpers are the headline. Registering a `Counter` / `Gauge` / `Histogram` / … twice —
across a module reload or a pytest-fixture reset — normally raises
`Duplicated timeseries in CollectorRegistry`. `register_or_reuse` adopts the existing collector
instead, so registration is safe to repeat.

> **Part of the Juniper platform.** juniper-observability is the shared observability layer of
> [Juniper](https://github.com/pcalnon/juniper-ml) — a multi-package ML research platform built around
> constructive (Cascade-Correlation) and recurrent neural networks. It's a small infrastructure
> library; you don't need the rest of the platform to use it.

## Install

```bash
pip install juniper-observability                 # core
pip install "juniper-observability[prometheus]"   # + Prometheus middleware/utilities
pip install "juniper-observability[sentry]"       # + Sentry init
pip install "juniper-observability[all]"          # everything
```

It is also pulled in by the meta-package's `juniper-ml[tools]` and `juniper-ml[all]` extras.

## Quick start

```python
from prometheus_client import CollectorRegistry, Counter
from juniper_observability import register_or_reuse

registry = CollectorRegistry()
c1 = register_or_reuse(Counter, "demo_total", "demo counter", registry=registry)
c2 = register_or_reuse(Counter, "demo_total", "demo counter", registry=registry)
assert c1 is c2   # the second call adopts the existing collector — no exception
```

For tests that touch collector state, use the canonical reset fixture:

```python
from juniper_observability.testing import reset_prometheus_registry  # pytest fixture
```

## What's in the box

| Surface | What it gives you |
|---|---|
| `register_or_reuse` / `register_fresh` / `register_info_or_update` / `lazy_register_or_reuse` | Idempotent `prometheus_client` collector registration (adopt-existing is the default). |
| `testing.reset_prometheus_registry` | Pytest fixture that resets collector state between tests. |
| `RequestIdMiddleware`, `PrometheusMiddleware` | Starlette middlewares applied across the service fleet. |
| Health-response models | Pydantic models for the `/v1/health/ready` endpoint. |
| Structured-JSON logging | Logging configuration with `request_id` propagation. |
| Sentry init | `configure_sentry` works with sentry-sdk 2.x and 3.x. It never captures frame locals (2.x: `include_local_variables=False`; 3.x: `data_collection` with `stack_frame_variables` off; no switch to turn them back on), and the SEC-10 `before_send` hook always runs. The hook also deletes frame `vars`. On 3.x a second hook, `before_send_span`, scrubs the same headers from span attributes. |

`configure_sentry` never captures frame locals. Sentry's `EventScrubber` redacts locals by name, and the local that held the configured API key during the comparison in the juniper-canopy#683 finding is not on that list. The `before_send` hook deletes `vars` as well, because the opt-in `PureEvalIntegration` (sentry-sdk 2.58.0) writes them without consulting `include_local_variables`. Releases up to and including **0.4.0** use the SDK default (`True`). There is no parameter to turn locals back on.

On sentry-sdk 3.x, which removed `send_default_pii`, `include_local_variables`, `enable_logs` and `before_send_transaction`, the same choices go through `data_collection`.
It also turns off what 2.x did not collect under the same `send_pii` (SQL parameters, redis arguments, queue job arguments, GenAI, MCP and GraphQL data), and it sends no request bodies.
3.0.0 deleted 2.x's `EventScrubber`, so on 3.x the hooks redact its denylisted names (`password`, `api_key`, `token` ...) themselves, and without `send_pii` its PII names too (`ip_address`, `remote_addr`, `x_forwarded_for`, `x_real_ip`). On 2.x they leave that to the SDK, so 2.x output is unchanged.
Spans replace transactions there, and carry each request header as an attribute, which `before_send_span` scrubs.
3.x installs no logging integration by default, so `configure_sentry` passes one with `event_level=logging.ERROR`, and an ERROR record is still an error event.

**Profiling (0.4.4).** `configure_sentry(dsn, service, version, profile_session_sample_rate=1.0, profile_lifecycle="trace")` profiles every thread while a sampled trace runs, on either major; a caller's `sentry-trace` header can mark a trace sampled even at a `traces_sample_rate` of 0.0. Both arguments default to `None`, which passes nothing to the SDK. A profile chunk carries no frame locals: its frames are code locations, and it names the process's threads. No hook sees it.
The SDK keeps one continuous profiler per process, and a later `sentry_sdk.init`, a consumer's own included, can turn profiling off or leave an earlier init's profiler running, depending on the sentry-sdk release and that init's options. A consumer that initialises more than once must pass the same profiling options each time.

Operator notes: [juniper-ml REFERENCE](../docs/REFERENCE.md#non-ascii-api-keys-and-sentry-frame-locals).

**Per-service metrics stay in each repo.** This package exposes only *cross-cutting* infrastructure;
service-specific metric definitions (training-loop counters, dataset-gen histograms, websocket gauges)
live in their owning repo and register via `register_or_reuse` against `prometheus_client.REGISTRY`.

## Consumers

The service repos — [`juniper-data`](https://github.com/pcalnon/juniper-data),
[`juniper-cascor`](https://github.com/pcalnon/juniper-cascor),
[`juniper-canopy`](https://github.com/pcalnon/juniper-canopy) — import the middlewares, health models,
and collector helpers (pin `>=0.2.0`). The client libraries
([`juniper-data-client`](https://github.com/pcalnon/juniper-data-client),
[`juniper-cascor-client`](https://github.com/pcalnon/juniper-cascor-client)) pull it in via their
`[observability]` extra for `X-Request-ID` propagation and Prometheus counters.

## Status

**Live** on PyPI, published independently of the meta-package on `juniper-observability-v*` tags. The
current version is shown by the badge above; see [`CHANGELOG.md`](./CHANGELOG.md). Consumers should
pin `juniper-observability>=0.4.3`, the first release whose `configure_sentry` runs on sentry-sdk 3.x:
0.4.2's `sentry` extra admits 3.x, and on 3.x its `configure_sentry` raises `TypeError` at startup
whenever a DSN is set. A consumer that passes `configure_sentry`'s profiling arguments pins `>=0.4.4`,
the first release that takes them. 0.4.2 was the security patch in which `configure_sentry` also scrubs Sentry
transactions, parsed cookies and four more credential headers; 0.4.1 stopped it sending frame-local
variables.

### Compatibility policy — pinning, not deprecation cycles

This package ships **no deprecation machinery**: no `DeprecationWarning`, no
`PendingDeprecationWarning`, no legacy aliases. That is deliberate, not an oversight
(defect-register `APD-ECO-007`).

While pre-1.0, compatibility is managed by **external pinning** — consumers pin a floor
and a ceiling, so each `0.x` is a compatibility boundary and a breaking change is
absorbed by a ceiling raise the consumer performs deliberately. That holds while the
consumer set is a known, enumerable handful of first-party repositories.

**What would change this:** a third-party dependent, or 1.0 — at which point the
consumer set stops being enumerable and a census stops being a sufficient substitute
for a deprecation cycle. When that happens, reuse the implementations this ecosystem
already has rather than writing a third:
`juniper_config_tools.env_with_legacy_alias` for env-var renames, and the
`juniper-data-client` alias pattern (a `DeprecationWarning` with a correct `stacklevel`
and a **dated** removal window) for API renames. Re-derivation is exactly how the
env-var lookup drifted across three services before it was consolidated.

## Design

Part of the [Juniper](https://github.com/pcalnon) ML research platform. Rationale and history:

- [`register_or_reuse` helper design + migration history](../notes/observability/JUNIPER_2026-05-05_JUNIPER-ML_REGISTER-OR-REUSE-HELPER-DESIGN.md)
- [METRICS-MON R2.1 shared-observability design](../notes/legacy/METRICS_MONITORING_R2.1_SHARED_OBSERVABILITY_DESIGN_2026-04-28.md) (archived)

## License

MIT — see [LICENSE](../LICENSE).
