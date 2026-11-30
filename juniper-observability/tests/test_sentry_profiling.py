"""End-to-end tests for ``configure_sentry``'s profiling options (0.4.4), on the installed sentry-sdk.

Each test runs the REAL SDK in a fresh child interpreter. The SDK keeps one profiler per process, and
whether a later ``sentry_sdk.init`` replaces it depends on the release: 2.35.0 to 2.37.1 keep the first
init's, while 2.38.0 and later, 3.x included, replace it on the inits these tests make. In one
interpreter, the first test to initialise the SDK would decide every later test's profiling on the
older releases.

A profile chunk passes through none of ``configure_sentry``'s hooks, so what its frames may carry is
pinned here: code locations, never a frame's locals. The secret checks cover the whole wire, so they
do not isolate the hooks; ``test_sentry.py`` tests those, beside the option tests (which keywords
reach ``sentry_sdk.init`` on each major).
"""

import json
import os
import pathlib
import re
import subprocess  # nosec B404 - runs this interpreter on a fixed script
import sys
import textwrap

import pytest

pytest.importorskip("sentry_sdk")
pytest.importorskip("fastapi")

import sentry_sdk  # noqa: E402

import juniper_observability  # noqa: E402

#: Built at run time, so that the whole value never appears in any source a frame could ship.
_SECRET = "-".join(("profiled", "configured", "key", "PROFMARK", "c41e"))

#: As juniper-cascor's bootstrap ``sentry_sdk.init`` passes them.
_PROFILING = {"profile_session_sample_rate": 1.0, "profile_lifecycle": "trace"}

#: Every key a profile chunk's frame may carry: a code location. No ``vars``, no source context.
_PROFILE_FRAME_KEYS = {"abs_path", "module", "filename", "function", "lineno", "in_app"}

#: The installed SDK, as ``(major, minor, patch)``; a pre-release suffix is ignored.
_SDK_VERSION = tuple(int(part) for part in re.findall(r"\d+", sentry_sdk.VERSION)[:3])

#: The child: one ``configure_sentry`` call per entry of ``calls`` (each client gets its own capturing
#: transport), then one traced request whose handler holds the secret in a local for 0.3 s, long
#: enough for the profiler (about 100 samples a second) to catch it. The secret also rides the
#: request's headers. Its input comes on stdin: 2.x's default ``ArgvIntegration`` would put
#: ``sys.argv`` into every event's ``extra``.
_CHILD = textwrap.dedent(
    """
    import json
    import sys
    import time

    import sentry_sdk
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from sentry_sdk.transport import Transport

    from juniper_observability import configure_sentry

    args = json.loads(sys.stdin.read())
    secret = args["secret"]


    class Capturing(Transport):
        def __init__(self):
            super().__init__()
            self.envelopes = []

        def capture_envelope(self, envelope):
            self.envelopes.append(envelope)


    transports = []
    real_init = sentry_sdk.init


    def init(**kwargs):
        transports.append(Capturing())
        return real_init(transport=transports[-1], **kwargs)


    sentry_sdk.init = init
    for profiling in args["calls"]:
        configure_sentry("http://public@127.0.0.1:9/1", "juniper-test", "1.0.0", traces_sample_rate=1.0, **profiling)

    app = FastAPI()


    @app.get("/busy")
    def busy():
        held = secret
        deadline = time.perf_counter() + 0.3
        total = 0
        while time.perf_counter() < deadline:
            total += len(held)
        return {"total": total}


    TestClient(app).get("/busy", headers={"X-API-Key": secret, "Authorization": "Bearer " + secret})
    # A "manual" profiler sends its chunk only when it stops (or after 60 s), so stop it: a profiler
    # that something started by hand must show up below too. A no-op for "trace", and for an
    # unsampled session.
    sentry_sdk.profiler.stop_profiler()
    sentry_sdk.flush()


    def items(transport):
        return [item for envelope in list(transport.envelopes) for item in envelope.items]


    # The profiler's own thread sends a chunk once no profiled trace is running, on its own schedule
    # rather than inside ``sentry_sdk.flush()``.
    deadline = time.monotonic() + args["wait"]
    while time.monotonic() < deadline and not any(item.type == "profile_chunk" for transport in transports for item in items(transport)):
        time.sleep(0.05)
    sentry_sdk.flush()
    wire = b"\\n".join(envelope.serialize() for transport in transports for envelope in transport.envelopes)
    print(
        json.dumps(
            {
                "clients": [
                    {
                        "item_types": [item.type for item in items(transport)],
                        "chunks": [json.loads(item.get_bytes()) for item in items(transport) if item.type == "profile_chunk"],
                    }
                    for transport in transports
                ],
                "secret_on_the_wire": secret.encode() in wire,
            }
        )
    )
    """
)


def _run(*calls, wait):
    """Run ``_CHILD`` with one ``configure_sentry`` call per profiling mapping in ``calls``, and return its report.

    The child imports the package this test imports, with every ``SENTRY_*`` variable unset (the SDK
    reads several) and the SDK's coding-agent hint off.
    """
    package_root = str(pathlib.Path(juniper_observability.__file__).resolve().parent.parent)
    env = {name: value for name, value in os.environ.items() if not name.startswith("SENTRY_")}
    env["SENTRY_AGENT_HINTS"] = "0"
    env["PYTHONPATH"] = os.pathsep.join(filter(None, (package_root, env.get("PYTHONPATH"))))
    child_input = json.dumps({"secret": _SECRET, "calls": list(calls), "wait": wait})
    result = subprocess.run([sys.executable, "-c", _CHILD], input=child_input, capture_output=True, text=True, env=env, timeout=120, check=False)  # nosec B603 - fixed argv, this interpreter
    assert result.returncode == 0, result.stderr[-4000:]
    return json.loads(result.stdout.strip().splitlines()[-1])


def _traced(client):
    """Whether a client received a trace item: a transaction on 2.x, a span batch on 3.x."""
    return any(item_type in ("transaction", "span") for item_type in client["item_types"])


def test_a_profiled_request_sends_a_chunk_of_code_locations_only():
    """Also the control for the tests below: the harness receives a chunk when profiling is on."""
    report = _run(_PROFILING, wait=5.0)

    [client] = report["clients"]
    assert client["chunks"], f"no profile chunk reached the transport: {client['item_types']}"
    frames = [frame for chunk in client["chunks"] for frame in chunk["profile"]["frames"]]
    # Non-vacuous: the handler that held the secret was on a sampled stack.
    assert "busy" in {frame.get("function") for frame in frames}, sorted({str(frame.get("function")) for frame in frames})
    assert all(set(frame) <= _PROFILE_FRAME_KEYS for frame in frames), sorted({key for frame in frames for key in frame} - _PROFILE_FRAME_KEYS)
    assert {chunk.get("release") for chunk in client["chunks"]} == {"juniper-test@1.0.0"}
    assert report["secret_on_the_wire"] is False


@pytest.mark.parametrize(
    "profiling",
    [
        {},
        # "manual", the SDK's default lifecycle: nothing until ``sentry_sdk.profiler.start_profiler()``.
        {"profile_session_sample_rate": 1.0},
        # No session rate: the session is never sampled.
        {"profile_lifecycle": "trace"},
        {"profile_session_sample_rate": 0.0, "profile_lifecycle": "trace"},
        # "manual" given explicitly, with a sampled session: still nothing until started by hand.
        {"profile_session_sample_rate": 1.0, "profile_lifecycle": "manual"},
    ],
    ids=["default", "rate-only", "lifecycle-only", "zero-rate", "manual"],
)
def test_no_chunk_unless_both_options_ask_for_one(profiling):
    report = _run(profiling, wait=1.0)

    [client] = report["clients"]
    # Non-vacuous: the request was traced, so a "trace" profiler would have run.
    assert _traced(client), client["item_types"]
    assert client["chunks"] == []


@pytest.mark.parametrize(("first", "second"), [({}, _PROFILING), (_PROFILING, {})], ids=["plain-then-profiled", "profiled-then-plain"])
def test_a_later_call_decides_from_2_38_0_and_the_first_one_before(first, second):
    """Two ``configure_sentry`` calls in one process: which one's profiling options hold.

    From sentry-sdk 2.38.0 (3.x included) each of these calls replaces the profiler, so the later
    call decides, and a later call without the options turns profiling off. On 2.35.0 to 2.37.1 the
    first call's profiler stays, and sends through the first client. A consumer that calls
    ``configure_sentry`` more than once must pass the same profiling options each time.
    """
    report = _run(first, second, wait=2.0)

    chunks = [len(client["chunks"]) > 0 for client in report["clients"]]
    if _SDK_VERSION >= (2, 38, 0):
        assert chunks == [False, second == _PROFILING]
    else:
        assert chunks == [first == _PROFILING, False]
    assert _traced(report["clients"][1])
    assert report["secret_on_the_wire"] is False
