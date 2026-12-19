#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-10
# Status      : ad-hoc — known-answer checks for one phase's instruments; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Known-answer checks of the 2026-10-10 pacer instruments' pure parts, run before any live use.

Covers, with no browser and no leg:
  * ``2026-10-10_pacer_failure_injection.py``: ``classify`` on each feeder's request body as each tree sends it
    (pacer ``25c5c887``, parent ``4f69524b``), on the WS append callback that shares the metrics store's Output, and
    on an unrelated callback; ``judge`` on a passing and a failing case of every prediction, so the verdict rule can
    say DIFFERS;
  * ``2026-10-10_pacer_full_mode_cadence.py``: ``feeder_count`` and ``predicted_fetch`` on the same bodies, and on
    the mode switch's own request.

Each body below is shaped as dash 4.2.0 posts it (``output``, ``outputs``, ``inputs`` with values, ``state``,
``changedPropIds``), with the ids each tree registers (``/_dash-dependencies`` captured from the legs, in
``reports/e2e-canopy-2026-09-02/pacer-merged-live/``).

    python3 util/ad-hoc/2026-10-10_pacer_instruments_selftest.py      # exit 0 if every check passes
"""

import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def body(output, inputs, changed=None):
    return json.dumps({"output": output, "outputs": [], "inputs": inputs, "state": [], "changedPropIds": changed or []})


PACER_METRICS = body(
    "..metrics-panel-metrics-store.data...metrics-store-ack.data..",
    [{"id": "metrics-store-request", "property": "data", "value": {"seq": 10, "issued_at": 1234.5, "reason": "tick", "extra_key": "{}", "stale": False}}],
    ["metrics-store-request.data"],
)
PACER_METRICS_STALE = body(
    "..metrics-panel-metrics-store.data...metrics-store-ack.data..",
    [{"id": "metrics-store-request", "property": "data", "value": {"seq": 11, "issued_at": 9.0, "reason": "stale", "extra_key": "{}", "stale": True}}],
)
PACER_METRICS_EXTRA = body(
    "..metrics-panel-metrics-store.data...metrics-store-ack.data..",
    [{"id": "metrics-store-request", "property": "data", "value": {"seq": 12, "issued_at": 9.0, "reason": "extra", "extra_key": "{}", "stale": False}}],
)
PACER_STATUS = body(
    "..status-indicator.style...connection-status.children...latency-display.children...top-status-display.children...status-bar-ack.data..",
    [{"id": "status-bar-request", "property": "data", "value": {"seq": 3, "issued_at": 5.0, "reason": "tick", "extra_key": None, "stale": False}}],
)
PARENT_METRICS = body(
    "metrics-panel-metrics-store.data",
    [{"id": "metrics-store-interval", "property": "n_intervals", "value": 15}, {"id": "metrics-panel-display-mode-store", "property": "data", "value": {"mode": "full"}}],
    ["metrics-store-interval.n_intervals"],
)
PARENT_METRICS_MODE = body(
    "metrics-panel-metrics-store.data",
    [{"id": "metrics-store-interval", "property": "n_intervals", "value": 16}, {"id": "metrics-panel-display-mode-store", "property": "data", "value": {"mode": "full"}}],
    ["metrics-panel-display-mode-store.data"],
)
PARENT_STATUS = body(
    "..status-indicator.style...connection-status.children...latency-display.children...top-status-display.children...live-dataset-switch-button.disabled..",
    [{"id": "fast-update-interval", "property": "n_intervals", "value": 40}],
)
WS_APPEND = body("metrics-panel-metrics-store.data@7d1c", [{"id": "ws-metrics-buffer", "property": "data", "value": [1, 2]}])
OTHER = body("network-info-panel.children", [{"id": "slow-update-interval", "property": "n_intervals", "value": 2}])


def main():
    fi = _load("pacer_failure_injection", "2026-10-10_pacer_failure_injection.py")
    fm = _load("pacer_full_mode_cadence", "2026-10-10_pacer_full_mode_cadence.py")
    checks = []

    def check(name, got, want):
        ok = got == want
        checks.append(ok)
        print(f"{'PASS' if ok else 'FAIL'} {name}: got {got!r}" + ("" if ok else f", want {want!r}"))

    # classify
    check("classify pacer metrics", fi.classify(PACER_METRICS), ("metrics", {"seq": 10, "reason": "tick", "stale": False}))
    check("classify pacer status", fi.classify(PACER_STATUS), ("status", {"seq": 3, "reason": "tick", "stale": False}))
    check("classify parent metrics", fi.classify(PARENT_METRICS), ("metrics", {"n_intervals": 15}))
    check("classify parent status", fi.classify(PARENT_STATUS), ("status", {"n_intervals": 40}))
    check("classify WS append is not the feeder", fi.classify(WS_APPEND), (None, None))
    check("classify other callback", fi.classify(OTHER), (None, None))
    check("classify junk body", fi.classify("not json"), (None, None))

    # judge: pacer, bound 30 s
    after_ok = [{"t": 1, "stale": True, "reason": "stale"}, {"t": 2, "reason": "tick"}]
    base = {"lane": "metrics", "kind": "500", "max_rtt_ms_before": 4000}
    check("judge pacer on time", fi.judge("pacer", dict(base, gap_s=30.6, next=after_ok[0], after=after_ok))[0], "AS-PREDICTED")
    check("judge pacer too early (next tick)", fi.judge("pacer", dict(base, gap_s=1.1, next={"stale": False, "reason": "tick"}, after=after_ok))[0], "DIFFERS")
    check("judge pacer too late", fi.judge("pacer", dict(base, gap_s=40.0, next=after_ok[0], after=after_ok))[0], "DIFFERS")
    check("judge pacer not stale", fi.judge("pacer", dict(base, gap_s=30.6, next={"stale": False, "reason": "tick"}, after=after_ok))[0], "DIFFERS")
    check("judge pacer never recovers", fi.judge("pacer", dict(base, gap_s=30.6, next=after_ok[0], after=[after_ok[0]]))[0], "DIFFERS")
    check("judge pacer bound from rtt", fi.judge("pacer", dict(base, max_rtt_ms_before=15000, gap_s=45.5, next=after_ok[0], after=after_ok))[0], "AS-PREDICTED")
    check("judge pacer no request after", fi.judge("pacer", dict(base, gap_s=None))[0], "DIFFERS")
    # judge: parent
    check("judge parent metrics/500 next tick", fi.judge("parent", {"lane": "metrics", "kind": "500", "gap_s": 1.2})[0], "AS-PREDICTED")
    check("judge parent metrics/500 stalled", fi.judge("parent", {"lane": "metrics", "kind": "500", "gap_s": 31.0})[0], "DIFFERS")
    check("judge parent metrics/abort watchdog", fi.judge("parent", {"lane": "metrics", "kind": "abort", "gap_s": 34.0})[0], "AS-PREDICTED")
    check("judge parent metrics/abort next tick", fi.judge("parent", {"lane": "metrics", "kind": "abort", "gap_s": 1.0})[0], "DIFFERS")
    check("judge parent status/abort next tick", fi.judge("parent", {"lane": "status", "kind": "abort", "gap_s": 1.0})[0], "AS-PREDICTED")
    check("judge MISSED", fi.judge("parent", {"lane": "status", "kind": "abort", "verdict": "MISSED"})[0], "MISSED")

    # full-mode cadence: feeder_count / predicted_fetch
    check("count pacer tick", fm.feeder_count(PACER_METRICS), {"seq": 10, "reason": "tick", "stale": False, "changed": ["metrics-store-request.data"]})
    check("fetch pacer seq 10 tick", fm.predicted_fetch(fm.feeder_count(PACER_METRICS)), True)
    check("fetch pacer seq 11 stale", fm.predicted_fetch(fm.feeder_count(PACER_METRICS_STALE)), False)
    check("fetch pacer extra", fm.predicted_fetch(fm.feeder_count(PACER_METRICS_EXTRA)), True)
    check("fetch parent n 15", fm.predicted_fetch(fm.feeder_count(PARENT_METRICS)), True)
    check("fetch parent mode switch", fm.predicted_fetch(fm.feeder_count(PARENT_METRICS_MODE)), True)
    check("count WS append", fm.feeder_count(WS_APPEND), None)
    check("count status is not the metrics feeder", fm.feeder_count(PACER_STATUS), None)

    n_fail = checks.count(False)
    print(f"{len(checks) - n_fail} of {len(checks)} passed")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
