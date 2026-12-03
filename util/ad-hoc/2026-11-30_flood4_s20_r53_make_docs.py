"""Ruling 53 builder: apply the documentation edits to main's copies (r53/base/) and write r53/final/.

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 20)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- applied ruling 53's documentation edits to main's copies (r53/base/ -> r53/final/); written by session 20's ruling-53 builder, promoted by session 21 when
        juniper-ml#2773 merged (ruling 53 in section 8 of notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session20/fix/r53/report.txt (the builder's report); util/ad-hoc/2026-12-03_flood4_s21_r53_recut.py

Every edit is an exact substitution whose anchor must occur exactly once in main's copy; the script refuses
otherwise. Re-running it rebuilds final/'s docs from base/ (idempotent). Prints one line per edit.
"""

from __future__ import annotations

from pathlib import Path

# Moved from tmp/flood4/session20/fix/r53/ into util/ad-hoc/ when ruling 53 landed (session 21); the build
# directory it reads and writes stays where the builder made it.
R53 = Path(__file__).resolve().parents[2] / "tmp" / "flood4" / "session20" / "fix" / "r53"
RULING53 = "ruling 53 in section 8 of `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`"
RULING50 = "ruling 50 in section 8 of `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`"
FLAG53 = f"fixed on `main`, unreleased; first in the next juniper-service-core release, 0.8.0; {RULING53}"
FLAG50 = f"fixed on `main`, unreleased; first in the next juniper-service-core release, 0.8.0; {RULING50}"

REF = "docs/REFERENCE.md"
SC_LOG = "juniper-service-core/CHANGELOG.md"
ROOT_LOG = "CHANGELOG.md"
EDGES = "juniper-service-core/tests/test_worker_stream_edges.py"

EDITS: list[tuple[str, str, str, str]] = [
    # ---------------------------------------------------------------- docs/REFERENCE.md
    (REF, "R1 header stamp", "## juniper-ml Technical Reference\n\n**Version:** 0.6.92\n", "## juniper-ml Technical Reference\n\n**Version:** 0.6.93\n"),
    (REF, "R2 footer stamp", "**Last Updated:** 2026-11-30\n**Version:** 0.6.92\n**Maintainer:** Paul Calnon", "**Last Updated:** 2026-11-30\n**Version:** 0.6.93\n**Maintainer:** Paul Calnon"),
    (
        REF,
        "R3 Shared Service-Core Contracts, the /ws/workers bullet",
        "`submit_result` rejects wrong-worker / unassigned / stale-round results before the protocol parse, and a new round's `submit_tasks` drops the previous round's tasks and releases each worker that still held an unfinished one; binary attachments",
        "`submit_result` rejects wrong-worker / unassigned / stale-round results before the protocol parse; `get_next_assignment` refuses a worker the registry has busy, leaving the task at the head of the queue; a new round's `submit_tasks` drops the previous round's tasks, and `cancel_round()` the current round's, each releasing every worker that still held an unfinished one; binary attachments",
    ),
    (
        REF,
        "R4 timeout table, second row's parenthesis",
        "(`get_next_assignment` ignores `assign_task`'s `False`, so a busy worker can be handed a second task and later read idle while it is still that task's assignee.)",
        "(juniper-service-core 0.7.2 and earlier ignore `assign_task`'s `False` in `get_next_assignment`, so there a busy worker can be handed a second task and later read idle while it is still that task's assignee. `main` refuses a busy worker; see the late-copy paragraph below.)",
    ),
    (
        REF,
        "R5 timeout section, the late-copy paragraph",
        "The release does not cancel the worker's compute: the released worker is idle, so its next heartbeat can hand it a task of the new round while it still computes the abandoned one, and the dispatch that follows the abandoned task's refused result can hand it a second (`get_next_assignment` ignores `assign_task`'s `False`; see the table above). It then holds two tasks of the new round, and the registry tracks one. juniper-cascor's `get_next_assignment` has refused a busy worker since its 0.6.0, so its copy hands out one. Before this (" + FLAG50 + "), `submit_tasks` kept",
        "The release does not cancel the worker's compute: the released worker is idle, so its next heartbeat can hand it a task of the new round while it still computes the abandoned one. The dispatch that follows the abandoned task's refused result hands it nothing more: `get_next_assignment` asks the registry first, refuses a worker it has busy, and leaves the task at the head of the queue for the next idle worker. The worker holds one task of the new round, as under juniper-cascor, whose `get_next_assignment` has refused a busy worker since its 0.6.0. `cancel_round()` releases the workers that hold its round's unfinished tasks the same way, so a worker whose round was canceled is handed work of the next one. Before those two ("
        + FLAG53
        + "), `get_next_assignment` ignored `assign_task`'s `False`, so that dispatch handed the worker a second task of the new round, which the registry did not track, and `cancel_round()` left each worker that held one of its tasks busy for a task nothing tracked (juniper-cascor's `cancel_round()` has released them since its 0.8.0). Before the round-boundary clear ("
        + FLAG50
        + "), `submit_tasks` kept",
    ),
    (
        REF,
        "R6 timeout section, the gate line",
        "`juniper-service-core/tests/test_coordinator_round_boundary.py` pins the round boundary: the previous round's tasks dropped, each holder released and an idle worker left alone, a late copy and a lingering task refused, and a pending count that stays the current round's.\n",
        "`juniper-service-core/tests/test_coordinator_round_boundary.py` pins the round boundary: the previous round's tasks dropped, each holder released and an idle worker left alone, a late copy and a lingering task refused, and a pending count that stays the current round's. `juniper-service-core/tests/test_coordinator_busy_refusal_and_cancel_release.py` pins the busy-worker refusal (the refused task keeps its place at the head of the queue, and nothing is built for it) and `cancel_round()`'s release (every holder, counted in `tasks_failed`; idle workers and finished tasks left alone), and drives the real `/ws/workers` handler on a scripted socket through a round boundary and through a `cancel_round()`: after each, a worker still computing the dropped task is handed one task of the next round.\n",
    ),
    (
        REF,
        "R7 /ws/workers contracts, a One task per worker bullet",
        "- **Result ownership.** `WorkerCoordinator.submit_result` rejects wrong-worker / unassigned / stale-round results before the protocol parse.\n",
        "- **Result ownership.** `WorkerCoordinator.submit_result` rejects wrong-worker / unassigned / stale-round results before the protocol parse.\n- **One task per worker.** `WorkerCoordinator.get_next_assignment` asks the registry first and refuses a worker it has busy: nothing is assigned, and the task stays at the head of the queue. A new round's `submit_tasks` and `cancel_round()` release each worker that held an unfinished task of the round they drop, so none stays busy for a task nothing tracks.\n",
    ),
    (
        REF,
        "R8 troubleshooting row, two task_assign frames",
        "Two things free a worker that is still computing, so its next heartbeat passes that guard: a timeout sweep (the row for another `task_assign` after a timeout warning) and a new round's `submit_tasks`, which releases each worker still holding an unfinished task of the previous round. After a round boundary the dispatch that follows the worker's late result (refused, `Result for unknown task`) can send a third, because `get_next_assignment` ignores `assign_task`'s `False`: the worker then holds two tasks of the new round, and the registry tracks one. |",
        "Three things free a worker that is still computing, so its next heartbeat passes that guard: a timeout sweep (the row for another `task_assign` after a timeout warning), a new round's `submit_tasks`, which releases each worker still holding an unfinished task of the previous round, and `cancel_round()`, which releases each worker holding an unfinished task of its round. The dispatch that follows the worker's late, refused result sends nothing while it holds the new task, since `get_next_assignment` refuses a worker the registry has busy. juniper-service-core 0.7.2 and earlier ignore `assign_task`'s `False` there and can send a third, leaving the worker two tasks of which the registry tracks one. |",
    ),
    (
        REF,
        "R9 heartbeat section, Liveness: get_next_assignment's condition",
        "It assigns while the registration still exists, so a worker aged exactly one timeout can still be handed tasks, one after each result it submits (only a heartbeat refreshes `last_heartbeat`), until that sweep removes it.",
        "It assigns while the registration still exists and the registry has the worker idle, so a worker aged exactly one timeout can still be handed tasks, one after each result that leaves it idle (only a heartbeat refreshes `last_heartbeat`), until that sweep removes it.",
    ),
    (
        REF,
        "R10 version history, the 0.6.93 row",
        "the troubleshooting row for two `task_assign` frames say so. The control channel's \"What the browser sees\", its edges table's HTTP 403 row and its HTTP 403 troubleshooting row say that uvicorn logs the close code only at `--log-level trace`. |\n",
        "the troubleshooting row for two `task_assign` frames say so. The control channel's \"What the browser sees\", its edges table's HTTP 403 row and its HTTP 403 troubleshooting row say that uvicorn logs the close code only at `--log-level trace`. |\n"
        "| 0.6.93  | 2026-11-30 | juniper-service-core's `WorkerCoordinator` refuses a worker the registry has busy, and `cancel_round()` releases the workers that held its unfinished tasks ("
        + FLAG53
        + "), as juniper-cascor's own coordinator has since its 0.6.0 and its 0.8.0. The timeout section's late-copy paragraph says so, replacing 0.6.92's statement that a worker released at a round boundary can be handed two tasks of the new round, and its gate line names `test_coordinator_busy_refusal_and_cancel_release.py`; that section's table keeps the second task for juniper-service-core 0.7.2 and earlier, as does the troubleshooting row for two `task_assign` frames, which also adds `cancel_round()`; § Shared Service-Core Contracts' `/ws/workers` bullet gains the refusal and `cancel_round()`'s release, and the `/ws/workers` contracts gain a One task per worker bullet; the Liveness paragraph of [A measured zero heartbeat overwrites](#a-measured-zero-heartbeat-overwrites) says `get_next_assignment` assigns only to a worker the registry has idle. |\n",
    ),
    # ---------------------------------------------------------------- juniper-service-core/CHANGELOG.md
    (
        SC_LOG,
        "S1 ruling 50's entry: the Unchanged and Not ported bullets",
        "  - **Unchanged.** `cancel_round()` still drops the round without releasing the workers that held its\n"
        "    tasks; juniper-cascor's copy releases them (also its 0.8.0). The duplicate check, the ownership\n"
        "    checks and their order are as before, with the round check between the task lookup and ownership,\n"
        "    where juniper-cascor has it.\n"
        "  - **Not ported.** juniper-cascor's `get_next_assignment` refuses a busy worker (its 0.6.0); this one still\n"
        "    ignores `assign_task`'s `False`. A worker released at a round boundary while still computing can therefore be\n"
        "    handed two tasks of the new round: one on its next heartbeat, and one by the dispatch that follows its late,\n"
        "    refused result.\n",
        "  - **Unchanged.** The duplicate check, the ownership checks and their order are as before, with the round\n"
        "    check between the task lookup and ownership, where juniper-cascor has it.\n"
        "  - **Ported afterwards, by ruling 53** (its entry below): juniper-cascor's `cancel_round()` release of the\n"
        "    workers that held its tasks (also its 0.8.0), and its `get_next_assignment` refusal of a busy worker (its\n"
        "    0.6.0). Without the refusal, a worker released at a round boundary while still computing was handed two\n"
        "    tasks of the new round: one on its next heartbeat, and one by the dispatch that follows its late, refused\n"
        "    result.\n",
    ),
    (
        SC_LOG,
        "S2 ruling 53's entry under [Unreleased] ### Fixed",
        "  reason for it. No code changed.\n\n## [0.7.2] - 2026-11-08\n",
        "  reason for it. No code changed.\n\n"
        "- **A busy worker is refused a second task, and `cancel_round()` releases the workers that held its tasks**\n"
        "  (ruling 53 in section 8 of `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`,\n"
        "  2026-11-30: \"Let's port cascor's cancel_round release together with its busy-worker refusal since the two only\n"
        "  make sense together\"; ruling 50's code lens had measured both). Two juniper-cascor fixes, ported together.\n"
        "  Every release that ships the coordinator lacks both, 0.2.0 through 0.7.2.\n"
        "  - **The busy-worker refusal** (juniper-cascor 0.6.0). `get_next_assignment` marked the task assigned and\n"
        "    then called `WorkerRegistry.assign_task`, ignoring its `False`, so a worker the registry had busy with one\n"
        "    task could be handed a second, which the registry never tracked. It now asks the registry first. On a\n"
        "    refusal the task goes back to the head of the queue untouched, nothing is built for it, and the call\n"
        "    returns `None`.\n"
        "  - **The `cancel_round()` release** (juniper-cascor 0.8.0). `cancel_round()`, and `shutdown()`, which calls\n"
        "    it, dropped the round's tasks but left each worker that held an unfinished one busy in the registry, for a\n"
        "    task nothing tracked. It now names those workers before the drop and releases them after, with\n"
        "    `complete_task(..., success=False)` (the task was abandoned, not completed), as a new round's\n"
        "    `submit_tasks` does since ruling 50.\n"
        "  - **Why together.** The refusal alone leaves a worker that `cancel_round()` left busy without work: its\n"
        "    registry slot still holds a task nothing tracks, so each dispatch refuses it (measured through the\n"
        "    `/ws/workers` handler: no task of the next round after its late result and two more heartbeats). The\n"
        "    release alone lets a worker released while it still computes the dropped task be handed two tasks of the\n"
        "    next round, one on its heartbeat and one by the dispatch after its late, refused result, of which the\n"
        "    registry tracks one (measured: two `task_assign` frames, after a round boundary and after a\n"
        "    `cancel_round()`). With both, it is handed one task of the next round in each.\n"
        "  - **Unchanged.** `websocket/worker_stream.py`: the heartbeat's idle guard stays, and the dispatch after a\n"
        "    result now gets `None` for a worker the registry has busy; juniper-cascor's stream has the same two\n"
        "    dispatch points. A worker released while it still computes can still be handed one task of the next round\n"
        "    before it finishes the dropped one, as under juniper-cascor.\n"
        "  - **Tests**: `tests/test_coordinator_busy_refusal_and_cancel_release.py` (8 tests). Four follow\n"
        "    juniper-cascor's own (the busy refusal, an unknown worker refused without consuming a task, a worker\n"
        "    that finished its task taking the next, and `cancel_round()` freeing its worker), two pin the release\n"
        "    further (every holder released, counted in `tasks_failed`; idle workers and finished tasks left alone),\n"
        "    and two drive the real `/ws/workers` handler on a scripted socket through a round boundary and through a\n"
        "    `cancel_round()`. Against the previous `coordinator.py` 5 of them fail; the other 3 are controls: an\n"
        "    unknown worker, a worker that finished its task, and idle workers and finished tasks at a cancel. With\n"
        "    the refusal alone 3 fail, and with the release alone 3; the `cancel_round()` scenario fails under each.\n"
        "    `tests/test_worker_stream_edges.py`'s docstring no longer says that without the idle guard a mid-task\n"
        "    heartbeat is handed a second task: the refusal now prevents that too.\n"
        "\n## [0.7.2] - 2026-11-08\n",
    ),
    # ---------------------------------------------------------------- CHANGELOG.md (root)
    (
        ROOT_LOG,
        "C1 ruling 50's entry: the Not changed / Not ported bullet",
        "  - Not changed: `cancel_round()` still drops the round without releasing the workers that held its tasks (juniper-cascor\n"
        "    0.8.0 releases them there too). Not ported: `get_next_assignment` still ignores the registry's busy refusal, which\n"
        "    juniper-cascor has honored since its 0.6.0, so a worker released at a round boundary while still computing can be\n"
        "    handed two tasks of the new round.\n",
        "  - Ported afterwards, by ruling 53 (its entry below): `cancel_round()`'s release of the workers that held its tasks\n"
        "    (juniper-cascor 0.8.0 releases them there too), and `get_next_assignment`'s refusal of a busy worker, which\n"
        "    juniper-cascor has honored since its 0.6.0 and without which a worker released at a round boundary while still\n"
        "    computing was handed two tasks of the new round.\n",
    ),
    (
        ROOT_LOG,
        "C2 ruling 53's entry under [Unreleased] ### Fixed",
        "    are in `juniper-service-core/CHANGELOG.md`; unreleased, first in the next juniper-service-core release, 0.8.0.\n\n## [0.11.5] - 2026-11-13\n",
        "    are in `juniper-service-core/CHANGELOG.md`; unreleased, first in the next juniper-service-core release, 0.8.0.\n\n"
        "- **`juniper-service-core`: a busy worker is refused a second task, and `cancel_round()` releases the workers that held\n"
        "  its tasks** (ruling 53 in section 8 of `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`: the\n"
        "  two \"only make sense together\"). `WorkerCoordinator.get_next_assignment` ignored `WorkerRegistry.assign_task`'s\n"
        "  `False`, so a worker the registry had busy could be handed a second task, which the registry never tracked; it now\n"
        "  asks the registry first and, on a refusal, leaves the task at the head of the queue, as juniper-cascor has since its\n"
        "  0.6.0. `cancel_round()` left each worker that still held one of its tasks busy for a task nothing tracked; it now\n"
        "  releases them with `complete_task(..., success=False)`, as juniper-cascor has since its 0.8.0. Either alone falls\n"
        "  short: the refusal alone leaves a worker that `cancel_round()` left busy without work, and the release alone lets a\n"
        "  worker released while it still computes be handed two tasks of the next round. Every service-core release from\n"
        "  0.2.0 to 0.7.2 lacks both; no Juniper consumer imports `juniper_service_core.workers`.\n"
        "  - Pinned by `juniper-service-core/tests/test_coordinator_busy_refusal_and_cancel_release.py` (8 tests): 5 fail without\n"
        "    this change, 3 are controls. Two drive the real `/ws/workers` handler on a scripted socket, and the `cancel_round()`\n"
        "    one fails with either fix alone. MUTANT_SENTENCE\n"
        "  - `docs/REFERENCE.md` (0.6.93) states what is now true. Details are in `juniper-service-core/CHANGELOG.md`; unreleased,\n"
        "    first in the next juniper-service-core release, 0.8.0.\n"
        "\n## [0.11.5] - 2026-11-13\n",
    ),
    # ---------------------------------------------------------------- tests/test_worker_stream_edges.py (docstring only)
    (
        EDGES,
        "T1 module docstring: the idle-guard bullet",
        "* Heartbeat while the worker is still busy must NOT call dispatch (the idle guard at\n  ``reg.idle``) — otherwise a mid-task heartbeat double-assigns and corrupts ``active_task_id``.\n",
        "* Heartbeat while the worker is still busy must NOT dispatch a second task. The idle guard at\n"
        "  ``reg.idle`` skips the dispatch, and ``get_next_assignment`` also refuses a worker the registry has busy\n"
        "  (ruling 53), so the test pins the outcome (one ``task_assign``), which either keeps; with neither, a\n"
        "  mid-task heartbeat double-assigns.\n",
    ),
]


def main() -> int:
    import sys

    mutant_sentence = sys.argv[1] if len(sys.argv) > 1 else "MUTANT_SENTENCE"
    texts: dict[str, str] = {}
    for rel, label, old, new in EDITS:
        if rel not in texts:
            texts[rel] = (R53 / "base" / rel).read_text(encoding="utf-8")
        count = texts[rel].count(old)
        if count != 1:
            raise SystemExit(f"{label}: anchor occurs {count} times in base/{rel}")
        texts[rel] = texts[rel].replace(old, new.replace("MUTANT_SENTENCE", mutant_sentence))
        print(f"ok  {rel:52} {label}")
    for rel, text in texts.items():
        out = R53 / "final" / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
