"""Drift gate: security and worker-pool guards that must not silently diverge across the forks.

``juniper-data`` and ``juniper-cascor`` each maintain their own copy of the
service-tier middleware and security code that ``juniper-service-core`` also
ships, and ``juniper-canopy`` maintains its own ``APIKeyAuth`` -- a fourth copy of
the key-handling code, which this gate could not name until ``APD-ECO-008``
(2026-09-22) -- and its own ``RateLimiter``. Canopy is a site of the two
key-handling guards and of ``retry-after-rounds-up`` (``APD-ECO-016``), and of
nothing else. The shared package's own security module is a site of four guards: the
two key-handling guards (Overtoad ruling 2026-09-23), ``throttle-check-never-inserts``
and ``retry-after-rounds-up``. ``juniper-recurrence`` imports it, so a regression
there reaches a service with no change of its own. That is the single most
productive defect shape in the 2026-08-14 ecosystem defect register: **a guard
adopted in one copy of near-identical code and not in its siblings** (register
§2.3, "Copy drift"). §2.3 counts twenty-one register entries of this shape on
2026-11-15, and nothing in CI noticed any of them.

The natural experiment that proves the shape: ``juniper-ml#1082`` added
``FailedAuthThrottle`` to the shared package and it reached ``juniper-recurrence``
**automatically**, because recurrence imports the shared middleware. It never
reached ``juniper-data`` or ``juniper-cascor``, because both import their own
forks. Same fix, same ecosystem, three services; the only differentiator is
library-versus-copy. Closing that gap took two hand-written PRs against the two
forks (``juniper-data#266``, ``juniper-cascor#524``) -- the per-fork cost this
gate exists to make visible up front, rather than at the next audit.

Why a targeted invariant registry and not a file diff
-----------------------------------------------------
The forks diverge *legitimately* and constantly -- different constants, different
imports, different middleware inventories -- and some divergence is deliberate:
``juniper-data`` holds API keys in a ``list`` specifically so ``compare_digest``
runs per key without a set-membership timing side-channel, where service-core
uses a ``set``. A whole-file diff would drown a real signal in that noise. So
this gate asserts **named guards**, each a small source marker that is present
if and only if the guard is implemented.

Scoped sites: one function's code, not the whole file
-----------------------------------------------------
A whole-file substring match is satisfied by marker TEXT wherever it sits
(register ``APD-ML-008``): in a docstring, in a comment, or in another function
that legitimately carries the same expression. So a site may name a ``scope`` --
a dotted path to one definition, such as ``FailedAuthThrottle.check`` -- and its
markers are then matched only against that definition's code, re-rendered by
``ast.unparse`` with every docstring dropped, so neither prose nor formatting can
satisfy them. A scoped site may also list ``forbidden`` markers, which must NOT
occur in that code. ``throttle-check-never-inserts`` (``APD-ECO-015``) needs both:
its regression is an inserting read inside ``check()``, written with an
expression the same module's other methods use legitimately, and only a scope
can say "not here". It is still a structural proxy -- it reads code, not
behaviour.

``retry-after-rounds-up`` (``APD-ECO-016``) asks three things of one file: the
helper must round up, BOTH returns of ``RateLimiter.check`` that carry a remainder
must go through it, and the throttle must round up too. It needs a scope for two
reasons. The helper and the throttle share the ``max(1, math.ceil(`` text, so a
whole-file marker is satisfied by either one: a copy whose helper truncates passes
on the throttle's text, and the shared package before ``juniper-ml#2524``, a fixed
helper beside a truncating throttle, passes outright. And its forbidden forms need
a scope, because ``int(`` is legitimate elsewhere in these files (juniper-data's
``_warn_on_capacity_locked``, canopy's ``int(port)``). So a repo appears there
once per definition.

The worker pool: two copies, guarded since S24-Q2
-------------------------------------------------
``juniper-cascor`` runs its own remote-worker pool (``src/api/workers/coordinator.py``
and ``src/api/websocket/worker_stream.py``), and the shared package ships a second
(``workers/coordinator.py`` and ``websocket/worker_stream.py``). Fixes have crossed
between them by hand in both directions -- the busy-worker refusal and the round
releases from cascor to the shared pool, R53-F1's keyed release from the shared pool
to cascor (juniper-cascor#794) -- which is this gate's shape again, so the Overtoad's
ruling S24-Q2 ("Guard the two pools") made both pools sites. Every pool site is
scoped except the five that read a module constant's value (the 32-attachment bound
and the one-retry cap in each pool, and the shared pool's total-byte budget), which
has no definition to scope to. Those five are deliberately brittle: a trailing
comment or an annotation on the assignment fails them, as a renamed local fails a
scoped marker, and the marker then moves with the code. Seven
guards hold in both pools. Five hold in one pool only, by design differences no
ruling has settled; each of those is a PAIR of rows, an ENFORCED one naming the pool
that has it and a KNOWN_GAP one naming the pool that does not, because a guard's
status covers all its sites. Where the register has no row, a
pool guard cites the pull request or issue instead. One difference is not a row:
"a wrong-worker reject frees nothing" holds in the shared pool and not in cascor
(juniper-cascor#793), but it is a statement about one branch of ``submit_result``,
and the shared pool's parse-failure branch of the same method frees the worker
legitimately, so neither a marker nor a forbidden marker over the method can say it.

The KNOWN_GAP ledger is self-maintaining
----------------------------------------
Guards the forks have *not* adopted are recorded with ``status=KNOWN_GAP`` and
asserted to be **still absent**. That is deliberate: when someone closes one of
those gaps, this test fails and tells them to promote the row to ``ENFORCED``.
A ledger that only ever asserted the good news would rot silently into a list of
things that used to be true -- which is the exact failure mode this file exists
to prevent.

Scope, cross-repo gating, and cadence mirror ``test_ci_tools_drift.py`` /
``test_doc_tools_drift.py``: the sibling-walking assertions run under
``GITHUB_ACTIONS=true`` (the weekly ``docs-full-check`` job clones the siblings)
or locally with ``JUNIPER_DRIFT_TEST_FORCE_LOCAL=1``. The registry's own
structural checks, the matchers' negative controls and the shared package's own
sites (read from this checkout; ``SharedPackageGuardTest``) always run.
"""

from __future__ import annotations

import ast
import os
import re
import unittest
from dataclasses import dataclass
from pathlib import Path

ENFORCED = "ENFORCED"
KNOWN_GAP = "KNOWN_GAP"
_VALID_STATUSES = frozenset({ENFORCED, KNOWN_GAP})

# Repos a guard site may name. juniper-data and juniper-cascor fork the
# service-core middleware and security code, and juniper-cascor's worker pool is
# the other copy of the shared package's. The only canopy code this gate checks
# is its own ``APIKeyAuth`` (APD-ECO-008) and ``RateLimiter`` (APD-ECO-016), so
# canopy is a site of the two key-handling guards and of ``retry-after-rounds-up``,
# and of nothing else. ``juniper-recurrence`` consumes the shared package directly
# and so cannot drift this way -- which is exactly why the shared package itself is
# a site: a regression there reaches recurrence silently.
_FORK_REPOS = ("juniper-data", "juniper-cascor", "juniper-canopy", "juniper-ml")

# The repo this file lives in. Its sites are read from THIS checkout, never from
# ``<ecosystem root>/juniper-ml``: in a session worktree that path is the MAIN
# checkout, so the gate would pass or fail on code the branch under test does not
# contain. In CI the two coincide (``docs-full-check.yml`` checks juniper-ml out at
# ``juniper-ml`` beside the clones), which is what would hide the mistake. Its sites
# need no sibling, so they are also asserted on every run -- see
# ``SharedPackageGuardTest``.
_SELF_REPO = "juniper-ml"

# The repos whose presence LOCATES the ecosystem root -- deliberately not all of
# ``_FORK_REPOS``. Requiring every member means a single failed clone of one of
# them finds no root at all, and a missing root is a SKIP: the whole gate, the
# original two forks included, would go silently blind while the job stays green
# (``docs-full-check.yml``'s clone step swallows a failed clone). Anchoring on the
# original two keeps that failure LOUD instead: an absent canopy checkout fails
# ``test_fork_files_named_by_the_registry_exist`` rather than skipping every
# guard. The naive widening was caught by juniper-ml#2032's validation.
_ROOT_ANCHOR_REPOS = ("juniper-data", "juniper-cascor")

# A ``register_ids`` entry that is not a defect-register row (``APD-...``): a pull request or issue,
# ``<repo>#<number>``, for the guards the register never filed.
_PULL_OR_ISSUE_ID = re.compile(r"juniper-[a-z][a-z-]*#[0-9]+")


@dataclass(frozen=True)
class ForkSite:
    """One fork's copy of a guarded code path."""

    repo: str
    path: str
    markers: tuple[str, ...]
    #: When True, the markers must also appear in this ORDER in the source.
    #:
    #: Some guards are an ordering, not a token. Middleware registration is the
    #: case in hand: Starlette's ``add_middleware`` prepends, so the layer
    #: registered LAST executes OUTERMOST. "CORS runs outside auth" is therefore
    #: a statement about where two ``add_middleware`` calls sit relative to each
    #: other, and substring presence cannot express it -- both calls are present
    #: either way. First-occurrence order can.
    ordered: bool = False
    #: A dotted path from module level to ONE definition (``"FailedAuthThrottle.check"``).
    #:
    #: When set, the markers are matched only against that definition's code --
    #: its body re-rendered by ``ast.unparse`` with every docstring dropped -- never
    #: against the whole file. The same text elsewhere in the module cannot satisfy
    #: the guard, and neither can marker text moved into a docstring or a comment
    #: (``APD-ML-008``). A scope that cannot be found reads as the guard being ABSENT.
    scope: str | None = None
    #: Markers that must NOT occur in the scoped code. Scoped sites only: across a
    #: whole module they would match legitimate code in the other functions.
    forbidden: tuple[str, ...] = ()


@dataclass(frozen=True)
class Guard:
    """A security or worker-pool guard that should hold identically in every site it names.

    ``register_ids`` cites the defect-register rows (``APD-<AREA>-<NNN>``) a guard closes, or, where no
    row exists -- most worker-pool guards came from pull requests the register never filed -- the pull
    requests and issues (``<repo>#<number>``) that introduced or keep it.
    """

    guard_id: str
    summary: str
    register_ids: tuple[str, ...]
    status: str
    canonical: str
    sites: tuple[ForkSite, ...]


_DATA_MIDDLEWARE = "juniper_data/api/middleware.py"
_CASCOR_MIDDLEWARE = "src/api/middleware.py"
_DATA_SECURITY = "juniper_data/api/security.py"
_CASCOR_SECURITY = "src/api/security.py"
_DATA_APP = "juniper_data/api/app.py"
_CASCOR_APP = "src/api/app.py"
_CANOPY_SECURITY = "src/security.py"
_SERVICE_CORE_SECURITY = "juniper-service-core/juniper_service_core/security.py"

# ``throttle-check-never-inserts`` (APD-ECO-015) asks the same thing of every copy:
# inside ``check()``, the failure table is read through ``.get()`` and never
# subscripted or ``setdefault``-ed. Both forbidden reads insert an entry (a
# ``defaultdict`` subscript and ``setdefault`` alike); ``.get()`` never does.
_THROTTLE_CHECK_SCOPE = "FailedAuthThrottle.check"
_THROTTLE_CHECK_MARKERS = ("self._failures.get(",)
_THROTTLE_CHECK_FORBIDDEN = ("self._failures[", "self._failures.setdefault(")

# ``retry-after-rounds-up`` (APD-ECO-016) asks the same thing of every copy of the
# limiter, and of the throttle where a copy has one: the seconds until a window
# resets are ``max(1, math.ceil(...))``, never a truncation. It reads three
# definitions, each through its own scoped site:
#
# * ``RateLimiter._seconds_until_reset`` holds the formula;
# * ``RateLimiter.check`` returns it on BOTH paths that carry a remainder. The
#   rejection path feeds ``Retry-After`` and the allowed path ``X-RateLimit-Reset``,
#   so each return has its own marker: one marker would be satisfied by either.
#   Each marker is its return's whole tuple up to the helper call, byte-identical
#   in all four copies. That is deliberately brittle. A correct refactor of either
#   return (a local ``reset_in``, which was the pre-fix shape, or a clamp on the
#   remaining count) fails the gate as a regression of APD-ECO-016, and the marker
#   has to move with it. A looser ``1, self._seconds_until_reset(`` would also
#   match a new-window return rewritten to call the helper, so a copy whose allowed
#   return had stopped rounding would still pass;
# * ``FailedAuthThrottle.check`` rounds its wait the same way.
#
# The forbidden forms are the wrong roundings of that remainder: ``int(`` on the
# window arithmetic or on ``remaining``, and any ``int(`` after a space or an
# opening parenthesis (truncation, the defect); ``//`` (floor division); and
# ``math.floor(``, ``math.trunc(`` and ``round(``, which under-report it too. The
# space and parenthesis prefixes keep ``print(x)`` out of ``" int("`` and
# ``"(int("`` only. The other forms can false-alarm: ``int(remaining`` matches
# ``print(remaining)``, ``int(self._window`` matches ``print(self._window - e)``,
# ``round(`` matches ``background(`` and ``//`` a URL in a string. Each fails
# closed, so it can only fail the gate on correct code, never pass it vacuously.
# None of the eight occurs in any of the eleven scoped bodies on each
# repository's ``main`` (2026-11-15).
_RESET_HELPER_SCOPE = "RateLimiter._seconds_until_reset"
_RATE_LIMITER_CHECK_SCOPE = "RateLimiter.check"
_ROUND_UP_MARKERS = ("max(1, math.ceil(",)
_CHECK_RETURNS_THE_HELPER_MARKERS = ("(False, 0, self._seconds_until_reset(", "(True, self._limit - count - 1, self._seconds_until_reset(")
_WRONG_ROUNDINGS = ("int(self._window", "int(remaining", " int(", "(int(", "//", "math.floor(", "math.trunc(", "round(")


def _retry_after_sites(repo: str, path: str, throttle: bool) -> tuple[ForkSite, ...]:
    """One copy's sites for ``retry-after-rounds-up``: the helper, ``check``, and the throttle if it has one."""
    sites = [
        ForkSite(repo, path, _ROUND_UP_MARKERS, scope=_RESET_HELPER_SCOPE, forbidden=_WRONG_ROUNDINGS),
        ForkSite(repo, path, _CHECK_RETURNS_THE_HELPER_MARKERS, scope=_RATE_LIMITER_CHECK_SCOPE, forbidden=_WRONG_ROUNDINGS),
    ]
    if throttle:
        sites.append(ForkSite(repo, path, _ROUND_UP_MARKERS, scope=_THROTTLE_CHECK_SCOPE, forbidden=_WRONG_ROUNDINGS))
    return tuple(sites)


# The worker pool's two copies: juniper-cascor's own and the shared package's (S24-Q2, "Guard the two
# pools"). A scoped site's markers are matched against ``ast.unparse`` output, which quotes strings
# with single quotes: ``msg.get('task_id')``, never the source's ``msg.get("task_id")``.
_CASCOR_COORDINATOR = "src/api/workers/coordinator.py"
_CASCOR_WORKER_STREAM = "src/api/websocket/worker_stream.py"
_SERVICE_CORE_COORDINATOR = "juniper-service-core/juniper_service_core/workers/coordinator.py"
_SERVICE_CORE_WORKER_STREAM = "juniper-service-core/juniper_service_core/websocket/worker_stream.py"

# R53-F1's release compares the id a refused result names by equality, never by hashing it: the id is
# whatever the worker sent, and an unhashable one must not raise. A lookup keyed on it is the regression.
_HASHED_TASK_ID_LOOKUPS = ("self._pending_tasks.get(task_id", "self._pending_tasks[task_id", "task_id in self._pending_tasks", "task_id in self._completed_task_ids")


def _coordinator_sites(scope: str, markers: tuple[str, ...], ordered: bool = False) -> tuple[ForkSite, ForkSite]:
    """Both pools' sites for a coordinator guard whose rendered code is the same in each."""
    return (
        ForkSite("juniper-cascor", _CASCOR_COORDINATOR, markers, ordered=ordered, scope=scope),
        ForkSite(_SELF_REPO, _SERVICE_CORE_COORDINATOR, markers, ordered=ordered, scope=scope),
    )


GUARDS: tuple[Guard, ...] = (
    Guard(
        guard_id="streaming-body-cap",
        summary=("CR-024: POST/PUT/PATCH bodies are always stream-read against a cumulative cap. Content-Length is an early-reject hint only, so an omitted or under-declared header cannot buy passage."),
        register_ids=("APD-DATA-002",),
        status=ENFORCED,
        canonical="juniper-service-core/juniper_service_core/middleware.py",
        sites=(
            ForkSite("juniper-data", _DATA_MIDDLEWARE, ("request.stream()", '("POST", "PUT", "PATCH")')),
            ForkSite("juniper-cascor", _CASCOR_MIDDLEWARE, ("request.stream()", '("POST", "PUT", "PATCH")')),
        ),
    ),
    Guard(
        guard_id="content-length-parse-guard",
        summary=("A malformed Content-Length is a 400, not an uncaught ValueError. BaseHTTPMiddleware.dispatch runs outside ExceptionMiddleware, so an unguarded int() escapes the app's own ValueError handler and surfaces as a 500."),
        register_ids=("APD-DATA-036",),
        status=ENFORCED,
        canonical="juniper-service-core/juniper_service_core/middleware.py",
        sites=(
            ForkSite("juniper-data", _DATA_MIDDLEWARE, ("Invalid Content-Length header",)),
            ForkSite("juniper-cascor", _CASCOR_MIDDLEWARE, ("Invalid Content-Length header",)),
        ),
    ),
    Guard(
        guard_id="narrow-serialization-error",
        summary=("PydanticSerializationError subclasses ValueError but is a SERVER fault. The blanket ValueError->400 handler must special-case it, or the app's own serialisation failures are reported as client errors and never reach 5xx alerting."),
        register_ids=("APD-CASCOR-002", "APD-DATA-034"),
        status=ENFORCED,
        canonical="(no shared implementation -- both services fixed independently)",
        sites=(
            ForkSite("juniper-data", _DATA_APP, ("PydanticSerializationError",)),
            ForkSite("juniper-cascor", _CASCOR_APP, ("PydanticSerializationError",)),
        ),
    ),
    Guard(
        guard_id="blank-api-key-filter",
        summary=(
            "Blank / whitespace-only API keys must be filtered before auth is enabled. Unfiltered in the two forks, an empty secret file enabled auth that then accepted an empty X-API-Key -- strictly worse than auth being off, because the deployment believed it was protected. "
            "Unfiltered in canopy, a whitespace-only env key enabled auth on a key no ASCII header can carry, so HTTP refused every caller while the boot posture check reported the service OPEN: one rule, applied two ways by one service. The filter makes a blank key mean no key everywhere, as the posture check already said."
        ),
        register_ids=("APD-DATA-003", "APD-CASCOR-006", "APD-ECO-008"),
        status=ENFORCED,
        canonical="juniper-service-core/juniper_service_core/security.py",
        sites=(
            # Two markers, mirroring the canonical filter
            # ``{k for k in (api_keys or []) if isinstance(k, str) and k.strip()}``.
            # The previous bare ``.strip()`` marker was sufficient to DETECT this
            # fix -- neither fork's security.py contained a strip beforehand -- but
            # it is not specific to it: any unrelated strip later added to that
            # module (normalising a header, trimming a secret-file read) would flip
            # the guard green while the blank-key filter stayed absent. Pairing it
            # with ``isinstance(k, str)`` ties the marker to the guard's actual
            # shape instead of to an incidental call.
            ForkSite("juniper-data", _DATA_SECURITY, ("isinstance(k, str)", "k.strip()")),
            ForkSite("juniper-cascor", _CASCOR_SECURITY, ("isinstance(k, str)", "k.strip()")),
            # APD-ECO-008: canopy's copy, fixed by juniper-canopy#660.
            ForkSite("juniper-canopy", _CANOPY_SECURITY, ("isinstance(k, str)", "k.strip()")),
            # The canonical copy itself (Overtoad ruling 2026-09-23). Unwatched until then,
            # although recurrence imports it and would inherit a regression unseen.
            ForkSite(_SELF_REPO, _SERVICE_CORE_SECURITY, ("isinstance(k, str)", "k.strip()")),
        ),
    ),
    Guard(
        guard_id="nonshortcircuit-key-compare",
        summary=("The API-key check walks EVERY configured key and accumulates into a flag, instead of `any(...)`, which stops at the first match. `compare_digest` already makes each individual comparison constant-time in the key's CONTENT; what `any()` leaks is the POSITION of the matching key within the iteration. juniper-data has never short-circuited; both forks did, and so did the shared package they were de-cascored from."),
        register_ids=("APD-CASCOR-005", "APD-ECO-008"),
        status=ENFORCED,
        canonical="juniper-data/juniper_data/api/security.py (juniper-service-core carries it too; the release train assigns its version)",
        sites=(
            # Two markers, for the same reason blank-api-key-filter needs two.
            # ``matched = False`` alone would go green on any unrelated boolean
            # accumulator later added to this module; pairing it with ``return
            # matched`` ties the marker to THIS loop's shape -- accumulate, walk to
            # the end, then return -- which is the guard itself.
            #
            # A source marker is not a second-best instrument here, it is the ONLY
            # possible one: `any(...)` and the flag loop return the same value for
            # every input, so no behavioural test can tell them apart, and one
            # written to try would pass against both and be vacuous (the round-39
            # §5.3 trap).
            ForkSite("juniper-data", _DATA_SECURITY, ("matched = False", "return matched")),
            ForkSite("juniper-cascor", _CASCOR_SECURITY, ("matched = False", "return matched")),
            # APD-ECO-008: canopy's copy, fixed by juniper-canopy#660. Canopy configures
            # exactly one key, so this changes no timing there today; it holds the copy
            # to the same shape as its siblings, which is the class this gate exists for.
            ForkSite("juniper-canopy", _CANOPY_SECURITY, ("matched = False", "return matched")),
            # The shared package, which recurrence imports (Overtoad ruling 2026-09-23).
            ForkSite(_SELF_REPO, _SERVICE_CORE_SECURITY, ("matched = False", "return matched")),
        ),
    ),
    Guard(
        guard_id="pre-auth-throttle",
        summary=("juniper-ml#1082 added FailedAuthThrottle to the shared package so the 401 path consumes budget. This was the natural experiment above -- the fix reached recurrence automatically and neither fork at all -- until it was ported into both (juniper-data#266, juniper-cascor#524)."),
        register_ids=("APD-DATA-001", "APD-CASCOR-004"),
        status=ENFORCED,
        canonical="juniper-service-core/juniper_service_core/security.py",
        sites=(
            # Two markers, not one. The class name alone would go green on a bare
            # ``import``, and the half-port that matters -- wiring the pre-auth
            # ``check()`` but omitting ``record_failure`` -- is a throttle that never
            # accumulates, i.e. a silent no-op that still satisfies a name-only marker.
            # Behavioural coverage lives in each fork's own suite; this pair is the
            # cheapest structural proxy for "both halves are present".
            ForkSite("juniper-data", _DATA_MIDDLEWARE, ("FailedAuthThrottle", "record_failure")),
            ForkSite("juniper-cascor", _CASCOR_MIDDLEWARE, ("FailedAuthThrottle", "record_failure")),
        ),
    ),
    Guard(
        guard_id="throttle-check-never-inserts",
        summary=("FailedAuthThrottle.check() runs on every non-exempt request, BEFORE authentication, and must read the failure table without inserting into it. Pruning -- the age sweep and the 10,000-entry _MAX_ENTRIES cap -- runs only from record_failure(), so the inserting read all three copies carried until 2026-10-08 (a defaultdict subscript) grew the table by one entry per distinct source IP, forever, under open auth or valid-key traffic, where nothing records a failure."),
        register_ids=("APD-ECO-015",),
        status=ENFORCED,
        canonical="juniper-service-core/juniper_service_core/security.py",
        sites=(
            # SCOPED to check() and matched against its code, because whole-file
            # markers are vacuous here in both directions. record_failure() makes the
            # same ``self._failures.get(`` read, so a regression confined to check()
            # would still satisfy a whole-file marker; and _maybe_cleanup() and
            # record_failure() subscript the table legitimately, so a whole-file
            # ``self._failures[`` could never be forbidden. All three copies were fixed
            # before this guard existed (ml#2187, juniper-cascor#710, juniper-data#476),
            # so it entered ENFORCED and was never a KNOWN_GAP. juniper-canopy has no
            # FailedAuthThrottle at all (APD-ECO-010, open), so it is not a site.
            #
            # Still a structural proxy: an alias (``failures = self._failures``) or a
            # helper method that inserts would get past it. The behavioural pins are
            # each repo's own test, and each fails on its pre-fix code with
            # ``assert 1000 == 0``: service-core's
            # test_failed_auth_throttle_check_does_not_track_unseen_ips, juniper-cascor's
            # test_check_never_inserts_an_unseen_source_ip and juniper-data's
            # test_check_never_allocates_an_entry. A behavioural arm here could reach the
            # shared package only -- the forks are other repos -- and ci.yml installs no
            # fastapi, which that module imports, so it would skip where it matters.
            ForkSite("juniper-data", _DATA_SECURITY, _THROTTLE_CHECK_MARKERS, scope=_THROTTLE_CHECK_SCOPE, forbidden=_THROTTLE_CHECK_FORBIDDEN),
            ForkSite("juniper-cascor", _CASCOR_SECURITY, _THROTTLE_CHECK_MARKERS, scope=_THROTTLE_CHECK_SCOPE, forbidden=_THROTTLE_CHECK_FORBIDDEN),
            ForkSite(_SELF_REPO, _SERVICE_CORE_SECURITY, _THROTTLE_CHECK_MARKERS, scope=_THROTTLE_CHECK_SCOPE, forbidden=_THROTTLE_CHECK_FORBIDDEN),
        ),
    ),
    Guard(
        guard_id="retry-after-rounds-up",
        summary=(
            "The seconds until a rate-limit window resets are rounded UP and never below 1: max(1, math.ceil(window - elapsed)). RateLimiter.check reported int(window - elapsed), which truncates, so a rejection in a window's last second "
            "said Retry-After: 0 -- an instruction to retry at once into a limiter that rejects again -- and every other fractional remainder was a second short. The allowed path, which feeds X-RateLimit-Reset, truncated the same way, "
            "and FailedAuthThrottle.check reported max(1, int(...)): never 0, still short. The shared package fixed its limiter (APD-SVCCORE-004, juniper-ml#1300) and its throttle (juniper-ml#2524); the three forks import none of its security module and kept truncating until 2026-11-13 (UTC), when juniper-canopy#817, juniper-cascor#757 and juniper-data#537 merged."
        ),
        register_ids=("APD-ECO-016", "APD-SVCCORE-004"),
        status=ENFORCED,
        canonical="juniper-service-core/juniper_service_core/security.py",
        sites=(
            # SCOPED, one site per definition (see the comment at _RESET_HELPER_SCOPE). Every
            # copy was fixed before this guard existed, so it entered ENFORCED and was never
            # a KNOWN_GAP: the shared package by juniper-ml#1300 and, for the throttle,
            # juniper-ml#2524; the forks by juniper-data#537, juniper-cascor#757 and
            # juniper-canopy#817.
            #
            # juniper-canopy has a RateLimiter and no FailedAuthThrottle (APD-ECO-010, open),
            # so it has two sites where the others have three.
            #
            # Still a structural proxy, which reads the rendered code of three definitions.
            # Inside a scope the markers prove only that their text is present. What it
            # cannot see: arithmetic after a correct round-up (``- 1`` on the helper's
            # result, or on ``max(1, math.ceil(...))``), which brings ``Retry-After: 0``
            # back; a second helper the formula delegates to; any return path added beside
            # the kept markers that skips the helper or rounds in a spelling the list does
            # not name (a literal 0, an unrounded float, ``[int(x)][0]``, a bare ``floor(``,
            # ``x - x % 1``); and the header formatting, which happens outside every scope:
            # each limiter's ``__call__`` builds its 429's headers, and each copy's
            # middleware writes the allowed path's X-RateLimit-Reset, and the throttle's
            # Retry-After where the copy has a throttle. The behavioural pins:
            # test_retry_after_rounds_up.py in each fork, which freezes the clock and reads
            # both headers; juniper-service-core's tests/test_failed_auth_retry_after.py,
            # which freezes it too; and its tests/test_security.py, whose APD-SVCCORE-004
            # class waits with time.sleep (only its window-boundary class freezes the clock).
            *_retry_after_sites("juniper-data", _DATA_SECURITY, throttle=True),
            *_retry_after_sites("juniper-cascor", _CASCOR_SECURITY, throttle=True),
            *_retry_after_sites("juniper-canopy", _CANOPY_SECURITY, throttle=False),
            *_retry_after_sites(_SELF_REPO, _SERVICE_CORE_SECURITY, throttle=True),
        ),
    ),
    Guard(
        guard_id="cors-outside-auth",
        summary=("CORS must execute OUTSIDE SecurityMiddleware. add_middleware prepends, so the LAST registration runs outermost -- registering CORS first put auth in front of it and every browser preflight to a non-exempt path was answered 401. A preflight carries no X-API-Key by construction, so no browser client on a configured origin could reach a protected endpoint at all."),
        register_ids=("APD-CASCOR-001b", "APD-DATA-035"),
        status=ENFORCED,
        canonical="(no shared implementation -- both services fixed independently)",
        sites=(
            # An ORDERED pair, and it has to be: both markers are present whether
            # or not the guard holds, because the bug was never a missing call --
            # it was the same two calls in the wrong sequence. Requiring
            # ``RequestIdMiddleware`` to be registered BEFORE ``CORSMiddleware``
            # is exactly the invariant "CORS is registered last, so it runs
            # outermost". A plain presence marker here would be vacuous.
            #
            # ``CORSMiddleware,`` (with the comma) matches the add_middleware
            # argument and not the import line, which has no trailing comma.
            ForkSite("juniper-data", _DATA_APP, ("app.add_middleware(RequestIdMiddleware)", "CORSMiddleware,"), ordered=True),
            ForkSite("juniper-cascor", _CASCOR_APP, ("app.add_middleware(RequestIdMiddleware)", "CORSMiddleware,"), ordered=True),
        ),
    ),
    # -- the worker pool: juniper-cascor's and the shared package's (S24-Q2, "Guard the two pools") ----
    #
    # Seven guards hold in both pools and are ENFORCED at a site in each. Five more hold in one pool only,
    # by design differences no ruling has settled, so each is a PAIR: an ENFORCED row naming the pool that
    # has it, and a KNOWN_GAP row naming the one that does not (status is per guard, not per site). The
    # pool-local markers are ordered where the guard is a sequence: the registry is asked before the
    # assignment, the busy workers are named before the maps are dropped, a bound is checked before the
    # first receive(). Where a guard is a call nested under its check, the marker spans both lines with
    # ast.unparse's indentation, so a call moved out of its ``if`` fails.
    #
    # Still structural proxies. What no marker here can say, because it needs branch semantics: that a
    # refusing branch still RETURNS (the wrong-worker reject in submit_result, the busy refusal in
    # get_next_assignment, cascor's non-object JSON ``continue``), that cascor's dispatch rollback is
    # reachable (a ``raise`` before it passes), that cascor's round-boundary loop iterates the captured
    # workers, and that a module constant is not rebound later in the file. Each fork's own suite pins those
    # behaviorally.
    Guard(
        guard_id="worker-busy-refusal",
        summary=("get_next_assignment asks the registry (assign_task) BEFORE it marks a task assigned, and on a refusal puts the task back at the head of the queue. The registry keeps one active task per worker; a pool that ignored the refusal handed a busy worker a second task the registry never tracked, and the stale-worker sweep, which requeues only the registry's active task, orphaned it until the reassignment timeout. The shared pool took cascor's refusal under flood-4 ruling 53."),
        register_ids=("juniper-ml#2773",),
        status=ENFORCED,
        canonical="juniper-cascor/src/api/workers/coordinator.py (the shared package carries it too)",
        sites=_coordinator_sites("WorkerCoordinator.get_next_assignment", ("if not self._registry.assign_task(worker_id, task_id):", "self._unassigned_tasks.insert(0, task_id)", "task.assigned_worker_id = worker_id"), ordered=True),
    ),
    Guard(
        guard_id="worker-round-boundary-release",
        summary=("submit_tasks names every worker holding an unfinished task of the previous round BEFORE it drops the round's maps, and frees each one after (complete_task(..., success=False)). Without the release the registry keeps the worker busy for a task nothing tracks any more: get_next_assignment refuses it new work and the reassignment sweep cannot reclaim it, so it leaves the pool until it reconnects."),
        register_ids=("juniper-cascor#471", "juniper-ml#2723"),
        status=ENFORCED,
        canonical="juniper-cascor/src/api/workers/coordinator.py (the shared package carries it too)",
        sites=_coordinator_sites("WorkerCoordinator.submit_tasks", ("assigned_worker_id is not None and (not ", "self._pending_tasks.clear()", "self._registry.complete_task(stale_worker_id, success=False)"), ordered=True),
    ),
    Guard(
        guard_id="worker-cancel-round-release",
        summary=("cancel_round names every worker holding an unfinished task BEFORE it drops the round's maps, and frees each one after, for the same reason as worker-round-boundary-release: a task nothing tracks must not keep its worker busy."),
        register_ids=("juniper-cascor#472", "juniper-ml#2773"),
        status=ENFORCED,
        canonical="juniper-cascor/src/api/workers/coordinator.py (the shared package carries it too)",
        sites=_coordinator_sites("WorkerCoordinator.cancel_round", ("assigned_worker_id is not None and (not ", "self._pending_tasks.clear()", "self._registry.complete_task(worker_id, success=False)"), ordered=True),
    ),
    Guard(
        guard_id="worker-result-ownership",
        summary=("submit_result records a result only from the worker the task is assigned to: a still-unassigned task and another worker's task are refused BEFORE the result is recorded, so a peer that merely knows a task_id cannot complete work it was never given."),
        register_ids=("juniper-cascor#474", "juniper-ml#984"),
        status=ENFORCED,
        canonical="juniper-cascor/src/api/workers/coordinator.py (the shared package carries it too)",
        # What the wrong-worker branch then does differs, and no row says so: cascor frees the submitter's
        # registry slot (juniper-cascor#793, open), the shared pool frees nothing. "Frees nothing" is not a
        # marker -- the shared pool's submit_result calls complete_task(worker_id, success=False) legitimately
        # in its parse-failure branch, so a forbidden marker over the method would always fire.
        sites=_coordinator_sites("WorkerCoordinator.submit_result", ("if task.assigned_worker_id is None:", "if task.assigned_worker_id != worker_id:", "self._completed_task_ids.add(task_id)"), ordered=True),
    ),
    Guard(
        guard_id="worker-stale-round-result-refused",
        summary=("submit_result refuses a task of another round BEFORE recording it, so a late copy of a previous round's result can never count toward this round's total and unblock collect_results early."),
        register_ids=("juniper-cascor#471", "juniper-ml#2723"),
        status=ENFORCED,
        canonical="juniper-cascor/src/api/workers/coordinator.py (the shared package carries it too)",
        sites=_coordinator_sites("WorkerCoordinator.submit_result", ("if self._current_round_id is not None and task.round_id != self._current_round_id:", "self._completed_task_ids.add(task_id)"), ordered=True),
    ),
    Guard(
        guard_id="worker-result-cardinality-bound",
        summary=("A result declaring more than 32 binary attachments is refused BEFORE the first receive(), so a hostile declaration cannot stall the handler part-way through a binary sequence. The pools name the bound differently -- cascor's _MAX_TENSOR_MANIFEST_ENTRIES over its tensor_manifest, the shared pool's _MAX_ATTACHMENTS over the protocol's attachment list -- and both set it to 32."),
        register_ids=("juniper-cascor#463", "APD-SVCCORE-001"),
        status=ENFORCED,
        canonical="juniper-cascor/src/api/websocket/worker_stream.py (the shared package took it in APD-SVCCORE-001's fix)",
        sites=(
            ForkSite("juniper-cascor", _CASCOR_WORKER_STREAM, ("if len(manifest) > _MAX_TENSOR_MANIFEST_ENTRIES:", "await websocket.receive()"), ordered=True, scope="_handle_task_result"),
            ForkSite(_SELF_REPO, _SERVICE_CORE_WORKER_STREAM, ("if len(attachment_names) > _MAX_ATTACHMENTS:", "await websocket.receive()"), ordered=True, scope="_handle_task_result"),
            # The value, whole-file: a module constant has no definition to scope to. The leading
            # newline keeps a commented-out assignment from matching. Deliberately brittle: a trailing
            # comment or an annotation on the line fails the guard, and the marker moves with the code.
            ForkSite("juniper-cascor", _CASCOR_WORKER_STREAM, ("\n_MAX_TENSOR_MANIFEST_ENTRIES = 32\n",)),
            ForkSite(_SELF_REPO, _SERVICE_CORE_WORKER_STREAM, ("\n_MAX_ATTACHMENTS = 32\n",)),
        ),
    ),
    Guard(
        guard_id="worker-refused-result-keyed-release",
        summary=(
            "R53-F1 (flood-4 rulings S23-Q1, 'Keyed + one retry', and S24-Q1): a result the stream refuses before submit_result frees the worker and requeues its task only when the result names the task the worker holds, at most once per task per round "
            "(_MAX_FAST_RECLAIMS = 1), under the coordinator lock. A result that names no task, or another one, frees nothing and waits for the reassignment sweep, and the id is compared by equality, never hashed. The shared pool landed it first; juniper-cascor#794 ported it."
        ),
        register_ids=("juniper-ml#2963", "juniper-cascor#794"),
        status=ENFORCED,
        canonical="juniper-service-core/juniper_service_core/workers/coordinator.py",
        sites=(
            # The stream calls the keyed release in the refusal branch, before the receive loop. The shared
            # pool has a second refusal, the total-byte budget (worker-result-total-byte-budget), which must
            # call it too: its marker is the call at the receive loop's indentation (eight spaces in the
            # rendered code; the first call sits at four), not the error text, which may be reworded. cascor has
            # no such budget, so its one call is the whole of its stream half.
            ForkSite("juniper-cascor", _CASCOR_WORKER_STREAM, ("if len(manifest) > _MAX_TENSOR_MANIFEST_ENTRIES:", "coordinator.release_refused_result(worker_id, msg.get('task_id'))", "await websocket.receive()"), ordered=True, scope="_handle_task_result"),
            ForkSite(
                _SELF_REPO,
                _SERVICE_CORE_WORKER_STREAM,
                (
                    "if len(attachment_names) > _MAX_ATTACHMENTS:",
                    "coordinator.release_refused_result(worker_id, msg.get('task_id'))",
                    "await websocket.receive()",
                    "\n        coordinator.release_refused_result(worker_id, msg.get('task_id'))",
                ),
                ordered=True,
                scope="_handle_task_result",
            ),
            # The lookup, the checks, the requeue and the release run in one section of the coordinator lock.
            *_coordinator_sites("WorkerCoordinator.release_refused_result", ("with self._lock:", "self._release_refused_result_locked(worker_id, task_id)"), ordered=True),
            # Keyed, then capped, then counted, then released. The pools key differently: cascor's coordinator
            # and registry can disagree, so its release also requires the worker's registry slot to hold the
            # named task or nothing; the shared pool requires the named task to be among the tasks it has
            # assigned to the worker, and frees through its release helper.
            ForkSite(
                "juniper-cascor",
                _CASCOR_COORDINATOR,
                (".task_id == task_id", "task.assigned_worker_id != worker_id", "current.active_task_id not in (None, task.task_id)", "task.fast_reclaims >= _MAX_FAST_RECLAIMS", "task.fast_reclaims += 1", "task.assigned_worker_id = None", "self._unassigned_tasks.append(task.task_id)", "self._registry.complete_task(worker_id, success=False)"),
                ordered=True,
                scope="WorkerCoordinator._release_refused_result_locked",
                forbidden=_HASHED_TASK_ID_LOOKUPS,
            ),
            ForkSite(
                _SELF_REPO,
                _SERVICE_CORE_COORDINATOR,
                ("task.assigned_worker_id == worker_id", ".task_id == task_id", "task.fast_reclaims >= _MAX_FAST_RECLAIMS", "task.fast_reclaims += 1", "self._release_worker_tasks_locked(worker_id, free_worker=True)"),
                ordered=True,
                scope="WorkerCoordinator._release_refused_result_locked",
                forbidden=_HASHED_TASK_ID_LOOKUPS,
            ),
            # "One retry": the cap's value, whole-file and deliberately brittle, as for
            # worker-result-cardinality-bound.
            ForkSite("juniper-cascor", _CASCOR_COORDINATOR, ("\n_MAX_FAST_RECLAIMS = 1\n",)),
            ForkSite(_SELF_REPO, _SERVICE_CORE_COORDINATOR, ("\n_MAX_FAST_RECLAIMS = 1\n",)),
        ),
    ),
    # The pairs. Each KNOWN_GAP row keeps a difference no ruling has settled; closing one fails
    # test_known_gaps_are_still_open_or_get_promoted (and, for the shared package, SharedPackageGuardTest),
    # and the row then joins its ENFORCED twin as a second site. A KNOWN_GAP marker detects a fix written
    # the way the other pool wrote it; one phrased differently (an inverted check that ``continue``s,
    # swapped operands) leaves the gap reading open until someone promotes the row by hand.
    Guard(
        guard_id="worker-sweep-frees-only-the-holder",
        summary=("The reassignment sweep (_check_task_timeouts) frees a timed-out task's assignee only when the worker's registry slot still holds THAT task, so a stale assigned_worker_id cannot clear a newer active task through complete_task."),
        register_ids=("juniper-ml#997",),
        status=ENFORCED,
        canonical="juniper-service-core/juniper_service_core/workers/coordinator.py",
        sites=(ForkSite(_SELF_REPO, _SERVICE_CORE_COORDINATOR, ("reg.active_task_id == task.task_id:\n                self._registry.complete_task(assignee, success=False)", "task.assigned_worker_id = None"), ordered=True, scope="WorkerCoordinator._check_task_timeouts"),),
    ),
    Guard(
        guard_id="worker-sweep-frees-only-the-holder-cascor",
        summary=("cascor's reassignment sweep frees a timed-out task's assignee whatever its registry slot holds. A design difference between the pools that no ruling has settled."),
        register_ids=("juniper-ml#997",),
        status=KNOWN_GAP,
        canonical="juniper-service-core/juniper_service_core/workers/coordinator.py",
        sites=(ForkSite("juniper-cascor", _CASCOR_COORDINATOR, ("active_task_id == task.task_id",), scope="WorkerCoordinator._check_task_timeouts"),),
    ),
    Guard(
        guard_id="worker-sweep-queue-guard",
        summary=("The reassignment sweep appends a reclaimed task to the queue only when it is not queued already, so one task can never sit in the queue twice."),
        register_ids=("juniper-ml#997",),
        status=ENFORCED,
        canonical="juniper-service-core/juniper_service_core/workers/coordinator.py",
        sites=(ForkSite(_SELF_REPO, _SERVICE_CORE_COORDINATOR, ("if task.task_id not in self._unassigned_tasks:\n                self._unassigned_tasks.append(task.task_id)",), scope="WorkerCoordinator._check_task_timeouts"),),
    ),
    Guard(
        guard_id="worker-sweep-queue-guard-cascor",
        summary=("cascor's reassignment sweep appends a reclaimed task without checking the queue. A design difference between the pools that no ruling has settled."),
        register_ids=("juniper-ml#997",),
        status=KNOWN_GAP,
        canonical="juniper-service-core/juniper_service_core/workers/coordinator.py",
        sites=(ForkSite("juniper-cascor", _CASCOR_COORDINATOR, ("not in self._unassigned_tasks",), scope="WorkerCoordinator._check_task_timeouts"),),
    ),
    Guard(
        guard_id="worker-result-total-byte-budget",
        summary=("APD-SVCCORE-001: one result may not deliver more than _MAX_TOTAL_BINARY_SIZE bytes in total. A bound on each frame is not a bound on the sum, and the handler keeps every frame in memory until the result is submitted."),
        register_ids=("APD-SVCCORE-001",),
        status=ENFORCED,
        canonical="juniper-service-core/juniper_service_core/websocket/worker_stream.py",
        sites=(
            ForkSite(_SELF_REPO, _SERVICE_CORE_WORKER_STREAM, ("total_bytes += len(raw_bytes)", "if total_bytes > _MAX_TOTAL_BINARY_SIZE:"), ordered=True, scope="_handle_task_result"),
            # The budget's value, whole-file and deliberately brittle, as for worker-result-cardinality-bound.
            ForkSite(_SELF_REPO, _SERVICE_CORE_WORKER_STREAM, ("\n_MAX_TOTAL_BINARY_SIZE = _MAX_BINARY_SIZE\n",)),
        ),
    ),
    Guard(
        guard_id="worker-result-total-byte-budget-cascor",
        summary=("cascor bounds each tensor frame (_MAX_BINARY_SIZE) and their count (32), not their sum, so one result may deliver 32 frames at the per-frame cap. APD-SVCCORE-001's shape in the other pool; no register row or issue names cascor's copy."),
        register_ids=("APD-SVCCORE-001",),
        status=KNOWN_GAP,
        canonical="juniper-service-core/juniper_service_core/websocket/worker_stream.py",
        sites=(ForkSite("juniper-cascor", _CASCOR_WORKER_STREAM, ("_MAX_TOTAL_BINARY_SIZE",), scope="_handle_task_result"),),
    ),
    Guard(
        guard_id="worker-non-object-json-refused",
        summary=("A worker's JSON text that is not an object is answered with an error frame and the session goes on, instead of reaching msg.get(...) as a list or a scalar."),
        register_ids=("juniper-cascor#463",),
        status=ENFORCED,
        canonical="juniper-cascor/src/api/websocket/worker_stream.py",
        sites=(ForkSite("juniper-cascor", _CASCOR_WORKER_STREAM, ("if not isinstance(msg, dict):", "msg_type = msg.get('type')"), ordered=True, scope="_message_loop"),),
    ),
    Guard(
        guard_id="worker-non-object-json-refused-shared",
        summary=("The shared pool's message loop calls msg.get(...) on whatever JSON arrived, so a list or a scalar raises AttributeError and the session ends (its registration check refuses one; its loop does not). A design difference between the pools that no ruling has settled."),
        register_ids=("juniper-cascor#463",),
        status=KNOWN_GAP,
        canonical="juniper-cascor/src/api/websocket/worker_stream.py",
        sites=(ForkSite(_SELF_REPO, _SERVICE_CORE_WORKER_STREAM, ("isinstance(msg, dict)",), scope="_message_loop"),),
    ),
    Guard(
        guard_id="worker-dispatch-send-rollback",
        summary=("A task_assign send that raises frees the worker and requeues the task at once (requeue_after_dispatch_failure), so a worker whose connection still heartbeats is not left busy with an assignment it never received until the reassignment timeout."),
        register_ids=("juniper-cascor#477",),
        status=ENFORCED,
        canonical="juniper-cascor/src/api/websocket/worker_stream.py",
        sites=(ForkSite("juniper-cascor", _CASCOR_WORKER_STREAM, ("except Exception:", "coordinator.requeue_after_dispatch_failure(worker_id, task_id)"), ordered=True, scope="_try_dispatch_task"),),
    ),
    Guard(
        guard_id="worker-dispatch-send-rollback-shared",
        summary=("The shared pool's dispatch has no rollback: a send that raises ends the session, and the stream's finally then requeues the worker's tasks and deregisters it. A design difference between the pools that no ruling has settled."),
        register_ids=("juniper-cascor#477",),
        status=KNOWN_GAP,
        canonical="juniper-cascor/src/api/websocket/worker_stream.py",
        sites=(ForkSite(_SELF_REPO, _SERVICE_CORE_WORKER_STREAM, ("requeue_after_dispatch_failure(",), scope="_try_dispatch_task"),),
    ),
)

# Register §2.3's "OPTIONS bypass in the exempt check" row is cors-outside-auth, above.
# It was tracked unencoded while it had landed in *no* copy -- there was no
# reference implementation to derive a marker from. juniper-data#273 and
# juniper-cascor#540 fixed both copies (by reordering the middleware rather than
# adding an OPTIONS bypass, which would have exempted every OPTIONS request from
# auth), which is what made the pattern encodable.


def markers_out_of_order(source: str, site: ForkSite) -> list[str]:
    """Return the markers that break ``site``'s declared order, else ``[]``.

    Only meaningful for ``ordered`` sites. Absence is *not* reported here: a
    missing marker is a different failure with a different message, and folding
    the two together would blame a reorder for a deletion.
    """
    if not site.ordered:
        return []
    positions = [source.find(marker) for marker in site.markers]
    if any(position < 0 for position in positions):
        return []
    return [site.markers[i] for i in range(1, len(positions)) if positions[i] < positions[i - 1]]


_DEFINITION_TYPES = (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)


def _is_docstring(statement: ast.stmt) -> bool:
    return isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Constant) and isinstance(statement.value.value, str)


def scoped_code(source: str, scope: str) -> str | None:
    """Return the code of the one definition ``scope`` names in ``source``, else ``None``.

    ``scope`` is a dotted path of class and function names from module level. Where
    a name is defined twice in one body the LAST definition is taken, because that
    is the one Python binds: a regression appended below a fixed method must not be
    able to hide behind it. The body is re-rendered statement by statement with
    ``ast.unparse`` after every docstring in it is dropped, so comments, docstrings
    and formatting can neither satisfy a marker nor trip a forbidden one. A string
    literal that is NOT a docstring is code to ``ast``, and is still matched. ``None``
    -- the file does not parse, or holds no such definition -- means the guard is
    ABSENT and must never be read as a pass.
    """
    try:
        body: list[ast.stmt] = ast.parse(source).body
    except SyntaxError:
        return None
    definition: ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef | None = None
    for name in scope.split("."):
        matches = [child for child in body if isinstance(child, _DEFINITION_TYPES) and child.name == name]
        if not matches:
            return None
        definition = matches[-1]
        body = definition.body
    if definition is None:
        return None
    for inner in [node for node in ast.walk(definition) if isinstance(node, _DEFINITION_TYPES)]:
        if inner.body and _is_docstring(inner.body[0]):
            placeholder: list[ast.stmt] = [ast.Pass()]
            inner.body = inner.body[1:] or placeholder
    return "\n".join(ast.unparse(statement) for statement in definition.body)


def site_code(source: str, site: ForkSite) -> str | None:
    """The text ``site``'s markers are matched against: the whole file, or its scoped code."""
    return source if site.scope is None else scoped_code(source, site.scope)


def site_requirement(site: ForkSite) -> str:
    """What ``site`` asks of its file, in words, for the failure messages."""
    words = f"markers {list(site.markers)}"
    if site.ordered:
        words += ", in order"
    if site.scope is not None:
        words += f", in the code of {site.scope} (docstrings and comments excluded)"
    if site.forbidden:
        words += f", and none of {list(site.forbidden)} there"
    return words


def guard_is_present(source: str, site: ForkSite) -> bool:
    """Return True when ``site``'s guard holds in ``source``.

    All markers must be present: a guard that needs two cooperating pieces (the
    stream read *and* the method gate) is not implemented by either alone. For
    an ``ordered`` site they must additionally appear in the declared order. For
    a ``scope``d site all of that is judged on the scoped code alone, a scope that
    cannot be found is a missing guard, and no ``forbidden`` marker may occur there.
    """
    code = site_code(source, site)
    if code is None:
        return False
    if not all(marker in code for marker in site.markers):
        return False
    if any(marker in code for marker in site.forbidden):
        return False
    return not markers_out_of_order(code, site)


def _site_path(site: ForkSite, juniper_ml_root: Path, ecosystem_root: Path | None) -> Path | None:
    """Where ``site``'s source lives: this checkout for ``_SELF_REPO``, else the sibling."""
    if site.repo == _SELF_REPO:
        return juniper_ml_root / site.path
    if ecosystem_root is None:
        return None
    return ecosystem_root / site.repo / site.path


def _find_ecosystem_root(juniper_ml_root: Path) -> Path | None:
    """Walk up looking for a directory holding the fork repos.

    Walks further than the two levels ``test_ci_tools_drift`` checks so the gate
    still resolves when juniper-ml is checked out as a nested session worktree
    (``juniper-ml/.claude/worktrees/<name>``), which is otherwise four levels
    below the ecosystem root.
    """
    candidate = juniper_ml_root
    for _ in range(6):
        candidate = candidate.parent
        if candidate == candidate.parent:
            break
        try:
            if all((candidate / repo).is_dir() for repo in _ROOT_ANCHOR_REPOS):
                return candidate
        except OSError:
            continue
    return None


class GuardRegistryStructureTest(unittest.TestCase):
    """Always-on checks on the registry itself. No sibling repos required."""

    def test_every_guard_is_well_formed(self):
        seen_ids: set[str] = set()
        for guard in GUARDS:
            with self.subTest(guard=guard.guard_id):
                self.assertNotIn(guard.guard_id, seen_ids, "duplicate guard_id")
                seen_ids.add(guard.guard_id)
                self.assertIn(guard.status, _VALID_STATUSES)
                self.assertTrue(guard.summary.strip(), "a guard must say what it protects")
                self.assertTrue(guard.register_ids, "a guard must cite at least one register ID")
                self.assertTrue(guard.sites, "a guard with no fork sites checks nothing")
                for site in guard.sites:
                    self.assertIn(site.repo, _FORK_REPOS)
                    self.assertTrue(site.markers, "a site with no markers always passes")
                    for marker in site.markers:
                        self.assertTrue(marker.strip(), "an empty marker matches everything")
                    if site.ordered:
                        self.assertGreaterEqual(len(site.markers), 2, "an ordered site needs two markers; one can never be out of order, so the flag would be decorative")
                    if site.scope is not None:
                        self.assertTrue(all(part.isidentifier() for part in site.scope.split(".")), f"scope {site.scope!r} must be a dotted path of names")
                    if site.forbidden:
                        self.assertIsNotNone(site.scope, "a forbidden marker needs a scope: across a whole module it matches legitimate code in the other functions")
                        for marker in site.forbidden:
                            self.assertTrue(marker.strip(), "an empty forbidden marker matches everything, so the guard could never hold")
                        self.assertFalse(set(site.markers) & set(site.forbidden), "a marker both required and forbidden can never hold")

    def test_root_anchors_are_fork_repos(self):
        """The root is located by a SUBSET of the fork repos, never by a repo no site can name."""
        self.assertTrue(_ROOT_ANCHOR_REPOS, "an empty anchor set would treat any directory as the root")
        self.assertLessEqual(set(_ROOT_ANCHOR_REPOS), set(_FORK_REPOS))
        # The root is found by walking UP from this checkout, so this repo can never
        # be one of the siblings that locate it.
        self.assertNotIn(_SELF_REPO, _ROOT_ANCHOR_REPOS)

    def test_self_sites_resolve_to_this_checkout(self):
        """A juniper-ml site reads THIS tree, whatever the ecosystem root holds."""
        site = ForkSite(_SELF_REPO, "x.py", ("alpha",))
        here, elsewhere = Path("/checkout/under/test"), Path("/ecosystem")
        self.assertEqual(_site_path(site, here, elsewhere), here / "x.py")
        self.assertEqual(_site_path(site, here, None), here / "x.py")
        sibling = ForkSite("juniper-data", "x.py", ("alpha",))
        self.assertEqual(_site_path(sibling, here, elsewhere), elsewhere / "juniper-data" / "x.py")
        self.assertIsNone(_site_path(sibling, here, None))

    def test_register_ids_look_like_register_ids(self):
        """A register row (``APD-<AREA>-<NNN>``) or, where the register has none, a ``<repo>#<number>`` reference."""
        for guard in GUARDS:
            for register_id in guard.register_ids:
                with self.subTest(guard=guard.guard_id, register_id=register_id):
                    if register_id.startswith("APD-"):
                        continue
                    self.assertIsNotNone(_PULL_OR_ISSUE_ID.fullmatch(register_id), "register IDs are APD-<AREA>-<NNN>, or juniper-<repo>#<number>")

    def test_pull_or_issue_ids_refuse_malformed_references(self):
        """Negative control: ``str.isdigit`` accepts ``²``, and a bare ``juniper-`` names no repo."""
        for good in ("juniper-ml#2963", "juniper-cascor-worker#245"):
            with self.subTest(register_id=good):
                self.assertIsNotNone(_PULL_OR_ISSUE_ID.fullmatch(good))
        for bad in ("juniper-#1", "juniper-ml#\u00b2", "juniper-ml#", "juniper-ml#12a", "ml#12", "juniper-ml#1 ", "juniper-ML#1", "juniper-ml#-1"):
            with self.subTest(register_id=bad):
                self.assertIsNone(_PULL_OR_ISSUE_ID.fullmatch(bad))

    def test_matcher_requires_every_marker(self):
        """Negative control: the matcher must not pass on a partial match."""
        site = ForkSite("juniper-data", "x.py", ("alpha", "beta"))
        self.assertTrue(guard_is_present("alpha and beta", site))
        self.assertFalse(guard_is_present("alpha only", site))
        self.assertFalse(guard_is_present("", site))

    def test_ordered_matcher_requires_the_declared_order(self):
        """Negative control: for an ordered site, presence alone must not pass.

        This is the whole point of the flag. ``cors-outside-auth`` regresses by
        the markers SWAPPING, never by one going missing, so a matcher that only
        counted presence would report SUCCESS on the defect it exists to catch.
        """
        ordered = ForkSite("juniper-data", "x.py", ("alpha", "beta"), ordered=True)
        self.assertTrue(guard_is_present("alpha then beta", ordered))
        self.assertFalse(guard_is_present("beta then alpha", ordered))
        self.assertFalse(guard_is_present("alpha only", ordered))

        # The flag is opt-in: an unordered site keeps matching either sequence.
        unordered = ForkSite("juniper-data", "x.py", ("alpha", "beta"))
        self.assertTrue(guard_is_present("beta then alpha", unordered))

    def test_out_of_order_report_does_not_double_report_absence(self):
        """A missing marker is a deletion, not a reorder; the messages differ."""
        ordered = ForkSite("juniper-data", "x.py", ("alpha", "beta"), ordered=True)
        self.assertEqual(markers_out_of_order("alpha only", ordered), [])
        self.assertEqual(markers_out_of_order("beta then alpha", ordered), ["beta"])

    # -- the scoped matcher: negative controls, always on ------------------------
    #
    # ``_SCOPED_FIXED`` is the fixed shape of ``FailedAuthThrottle`` in miniature;
    # each control below breaks it the way a regression would and must read ABSENT.
    _SCOPED_FIXED = "\n".join(
        (
            "class Throttle:",
            "    def check(self, ip):",
            '        """Read-only probe."""',
            "        count = self._failures.get(ip, 0)",
            "        return count",
            "",
            "    def record_failure(self, ip):",
            "        count = self._failures.get(ip, 0)",
            "        self._failures[ip] = count + 1",
            "",
        )
    )
    _SCOPED_SITE = ForkSite("juniper-data", "x.py", ("self._failures.get(",), scope="Throttle.check", forbidden=("self._failures[", "self._failures.setdefault("))

    def test_scoped_matcher_holds_on_the_fixed_shape(self):
        """Positive control: without it, every negative below could pass by matching nothing."""
        self.assertTrue(guard_is_present(self._SCOPED_FIXED, self._SCOPED_SITE))

    def test_scoped_matcher_reads_only_the_named_definition(self):
        """record_failure() keeps the ``.get(`` read; it must not vouch for check()."""
        regressed = self._SCOPED_FIXED.replace("        count = self._failures.get(ip, 0)\n        return count\n", "        return self._failures[ip]\n", 1)
        self.assertNotEqual(regressed, self._SCOPED_FIXED)
        whole_file = ForkSite("juniper-data", "x.py", ("self._failures.get(",))
        self.assertTrue(guard_is_present(regressed, whole_file), "the whole-file form is fooled by record_failure -- the reason the site is scoped")
        self.assertFalse(guard_is_present(regressed, self._SCOPED_SITE))

    def test_scoped_matcher_ignores_docstrings_and_comments(self):
        """Prose is not code, in either direction (the APD-ML-008 docstring move)."""
        self.assertNotIn("Read-only probe", scoped_code(self._SCOPED_FIXED, "Throttle.check"), "a docstring reached the matched code")
        # A required marker kept only in a docstring and a comment does not count ...
        prose_only = self._SCOPED_FIXED.replace(
            '        """Read-only probe."""\n        count = self._failures.get(ip, 0)\n',
            '        """Reads self._failures.get(ip, 0)."""\n        # count = self._failures.get(ip, 0)\n        count = 0\n',
        )
        self.assertNotEqual(prose_only, self._SCOPED_FIXED)
        self.assertFalse(guard_is_present(prose_only, ForkSite("juniper-data", "x.py", ("self._failures.get(",), scope="Throttle.check")))
        # ... and a docstring that NAMES a forbidden read does not trip the guard.
        warned = self._SCOPED_FIXED.replace('"""Read-only probe."""', '"""Never self._failures[ip] or self._failures.setdefault(ip)."""')
        self.assertNotEqual(warned, self._SCOPED_FIXED)
        self.assertTrue(guard_is_present(warned, self._SCOPED_SITE))

    def test_scoped_matcher_refuses_forbidden_code(self):
        """``.get()`` alongside an inserting read is still an inserting check()."""
        for insert in ("        self._failures.setdefault(ip, 0)\n", "        self._failures[ip] = count\n"):
            with self.subTest(insert=insert.strip()):
                regressed = self._SCOPED_FIXED.replace("        return count\n", insert + "        return count\n", 1)
                self.assertNotEqual(regressed, self._SCOPED_FIXED)
                self.assertFalse(guard_is_present(regressed, self._SCOPED_SITE))

    def test_scoped_matcher_reads_the_definition_python_binds(self):
        """A second ``check`` below the first replaces it at runtime, so it is the one judged."""
        shadowed = self._SCOPED_FIXED + "\n    def check(self, ip):\n        return self._failures[ip]\n"
        self.assertFalse(guard_is_present(shadowed, self._SCOPED_SITE))

    def test_scoped_matcher_reads_a_missing_scope_as_absent(self):
        """A renamed method, a moved class or a file that no longer parses is not a pass."""
        cases = {
            "method renamed": self._SCOPED_FIXED.replace("def check(", "def probe("),
            "class renamed": self._SCOPED_FIXED.replace("class Throttle:", "class Limiter:"),
            "does not parse": self._SCOPED_FIXED.replace("def check(self, ip):", "def check(self, ip:"),
        }
        for name, source in cases.items():
            with self.subTest(case=name):
                self.assertNotEqual(source, self._SCOPED_FIXED)
                self.assertIsNone(scoped_code(source, "Throttle.check"))
                self.assertFalse(guard_is_present(source, self._SCOPED_SITE))


class ServiceForkDriftTest(unittest.TestCase):
    """Assert each guard's real state in each fork's working tree."""

    juniper_ml_root: Path
    ecosystem_root: Path | None

    @classmethod
    def setUpClass(cls):
        cls.juniper_ml_root = Path(__file__).resolve().parent.parent
        cls.ecosystem_root = _find_ecosystem_root(cls.juniper_ml_root)

    def _read_site(self, site: ForkSite) -> str | None:
        """Return the site's source, or None when it cannot be read."""
        path = _site_path(site, self.juniper_ml_root, self.ecosystem_root)
        if path is None:
            return None
        try:
            return path.read_text(encoding="utf-8")
        except OSError:
            return None

    def _require_cross_repo(self):
        if os.environ.get("GITHUB_ACTIONS") != "true" and not os.environ.get("JUNIPER_DRIFT_TEST_FORCE_LOCAL"):
            self.skipTest("skipping local cross-repo lint (set JUNIPER_DRIFT_TEST_FORCE_LOCAL=1 to override; siblings must be `git pull`ed to origin/main first)")
        if self.ecosystem_root is None:
            self.skipTest(f"ecosystem root not found -- need sibling checkouts of {', '.join(_ROOT_ANCHOR_REPOS)}")

    def test_enforced_guards_are_present_in_every_fork(self):
        """An ENFORCED guard missing from a fork is a silent regression."""
        self._require_cross_repo()
        for guard in (g for g in GUARDS if g.status == ENFORCED):
            for site in guard.sites:
                with self.subTest(guard=guard.guard_id, repo=site.repo, scope=site.scope):
                    source = self._read_site(site)
                    if source is None:
                        self.skipTest(f"{site.repo}/{site.path} not readable")
                    code = site_code(source, site)
                    self.assertIsNotNone(
                        code,
                        f"Guard '{guard.guard_id}' is missing from {site.repo}/{site.path}: it is scoped to {site.scope}, and the file holds no such definition or does not parse. Until the registry's scope is corrected the guard checks nothing there. Register: {', '.join(guard.register_ids)}. What it protects: {guard.summary}",
                    )
                    missing = [m for m in site.markers if m not in code]
                    present = [m for m in site.forbidden if m in code]
                    scope_note = f"; matched against the code of {site.scope} only" if site.scope else ""
                    scope_note += f"; forbidden code there too: {present}" if present else ""
                    self.assertFalse(
                        missing,
                        f"Guard '{guard.guard_id}' is missing from {site.repo}/{site.path} (absent markers: {missing}{scope_note}). This guard is ENFORCED because it was already fixed there; its disappearance is a regression of {', '.join(guard.register_ids)}. Canonical implementation: {guard.canonical}. What it protects: {guard.summary}",
                    )
                    self.assertFalse(
                        present,
                        f"Guard '{guard.guard_id}' is broken in {site.repo}/{site.path}: the code of {site.scope} contains {present}, which the guard forbids there. This is a regression of {', '.join(guard.register_ids)}. Canonical implementation: {guard.canonical}. What it protects: {guard.summary}",
                    )
                    disordered = markers_out_of_order(code, site)
                    self.assertFalse(
                        disordered,
                        f"Guard '{guard.guard_id}' has all its markers in {site.repo}/{site.path} but in the WRONG ORDER (first out of place: {disordered}). For an ordered site the sequence IS the guard -- every marker being present proves nothing. This is a regression of {', '.join(guard.register_ids)}. What it protects: {guard.summary}",
                    )

    def test_known_gaps_are_still_open_or_get_promoted(self):
        """A closed gap must be promoted to ENFORCED, not left mislabelled.

        This is the self-maintaining half of the ledger. Failing here is GOOD
        news -- someone fixed the fork -- but the row must move so the fix is
        then protected against regression like every other ENFORCED guard.
        """
        self._require_cross_repo()
        for guard in (g for g in GUARDS if g.status == KNOWN_GAP):
            for site in guard.sites:
                with self.subTest(guard=guard.guard_id, repo=site.repo, scope=site.scope):
                    source = self._read_site(site)
                    if source is None:
                        self.skipTest(f"{site.repo}/{site.path} not readable")
                    self.assertFalse(
                        guard_is_present(source, site),
                        f"Guard '{guard.guard_id}' now appears IMPLEMENTED in {site.repo}/{site.path}, but the registry still lists it as a KNOWN_GAP. If you just fixed it: change that row's status to ENFORCED in this file so the fix is protected against future regression (a worker-pool gap joins its ENFORCED twin as a second site), and close any defect-register row among {', '.join(guard.register_ids)}.",
                    )

    def test_fork_files_named_by_the_registry_exist(self):
        """A renamed or deleted fork file would make every guard vacuously pass."""
        self._require_cross_repo()
        for guard in GUARDS:
            for site in guard.sites:
                with self.subTest(guard=guard.guard_id, repo=site.repo, scope=site.scope):
                    path = _site_path(site, self.juniper_ml_root, self.ecosystem_root)
                    self.assertTrue(
                        path.is_file(),
                        f"{site.repo}/{site.path} does not exist. Either the registry is stale -- until the path is corrected, guard '{guard.guard_id}' is checking nothing -- or the {site.repo} checkout is missing (docs-full-check.yml's clone step swallows a failed clone). This fails rather than skips on purpose: see _ROOT_ANCHOR_REPOS.",
                    )


class SharedPackageGuardTest(unittest.TestCase):
    """The shared package's own sites, asserted on EVERY run.

    They need no sibling checkout. Gating them behind ``_require_cross_repo`` with the
    fork sites would make a regression in the canonical copy wait for the weekly
    ``docs-full-check`` job, and the shared package is published: juniper-recurrence
    imports its security module, and any consumer of its worker pool would inherit a
    pool regression, so either could ship in the meantime.
    """

    def test_guards_hold_in_the_shared_package(self):
        juniper_ml_root = Path(__file__).resolve().parent.parent
        self_sites = [(guard, site) for guard in GUARDS for site in guard.sites if site.repo == _SELF_REPO]
        self.assertTrue(self_sites, "no guard names the shared package, so this test would check nothing")
        for guard, site in self_sites:
            with self.subTest(guard=guard.guard_id, scope=site.scope):
                path = _site_path(site, juniper_ml_root, None)
                self.assertTrue(path.is_file(), f"{site.path} does not exist in this checkout; until the registry is corrected, guard '{guard.guard_id}' checks nothing in the shared package.")
                source = path.read_text(encoding="utf-8")
                if guard.status == ENFORCED:
                    self.assertTrue(
                        guard_is_present(source, site),
                        f"Guard '{guard.guard_id}' is missing from the shared package's {site.path} (required: {site_requirement(site)}). Every consumer of the shared package inherits the regression without any change of its own (juniper-recurrence imports its security module). Register: {', '.join(guard.register_ids)}. What it protects: {guard.summary}",
                    )
                else:
                    self.assertFalse(
                        guard_is_present(source, site),
                        f"Guard '{guard.guard_id}' now appears IMPLEMENTED in the shared package's {site.path}, but the registry still lists it as a KNOWN_GAP. Promote the row to ENFORCED (a worker-pool gap joins its ENFORCED twin as a second site).",
                    )


if __name__ == "__main__":
    unittest.main()
