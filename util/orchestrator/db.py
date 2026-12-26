"""The orchestrator's state database: SQLite in WAL mode, forward-only migrations.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-17
Status:      permanent utility (phases O1 to O4)
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md (§3, §7.4);
             tests/test_orchestrator.py

The database lives at a fixed path under ~/.local/state/, not tmp/, because other processes (the worker and the
watchdog) must find it (Juniper AGENTS.md § Temporary files). JUNIPER_ORCH_DB or the CLI's --db overrides it;
tests point it into their own temporary directory.

MIGRATIONS is append-only: each entry moves the schema up one version, and a database newer than this code is
refused rather than guessed at. Phase O1 holds arcs, their tasks and every triage of each task; phase O2 adds each
task's gate spec, every local attempt with its gate verdicts, and every probe; phase O3 adds the Overtoad's
decisions, cloud sessions, every handoff sent to a session, and a session's reports (attempts of kind 'cloud');
phase O4 adds the work queue with its leases, each worker's heartbeat, every watchdog run, and sessions of kind
'external'. Certifications come later as a new migration.

The queue is a table, not a broker (§7.4): a worker leases a row inside one write transaction and renews the lease
while it works, and the watchdog returns an expired lease to the queue. A lease is held by a worker's name, and
every update to a leased row names its holder, so a worker that lost its lease records nothing over the next one.
"""

from __future__ import annotations

import fcntl
import json
import os
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_PATH = Path.home() / ".local" / "state" / "juniper" / "orchestrator" / "state.db"

MIGRATIONS: list[str] = [
    """
    CREATE TABLE arcs (
        id INTEGER PRIMARY KEY,
        slug TEXT NOT NULL UNIQUE,
        title TEXT NOT NULL,
        source_path TEXT,
        source_sha256 TEXT,
        description TEXT NOT NULL,
        repos TEXT NOT NULL DEFAULT '[]',
        files TEXT NOT NULL DEFAULT '[]',
        state TEXT NOT NULL DEFAULT 'open',
        triage TEXT,
        created_at TEXT NOT NULL
    );
    CREATE TABLE tasks (
        id INTEGER PRIMARY KEY,
        arc_id INTEGER NOT NULL REFERENCES arcs(id),
        seq INTEGER NOT NULL,
        title TEXT NOT NULL,
        description TEXT NOT NULL DEFAULT '',
        repos TEXT NOT NULL DEFAULT '[]',
        files TEXT NOT NULL DEFAULT '[]',
        category TEXT,
        check_cmd TEXT,
        raises TEXT NOT NULL DEFAULT '{}',
        depends_on TEXT NOT NULL DEFAULT '[]',
        state TEXT NOT NULL DEFAULT 'new',
        created_at TEXT NOT NULL,
        UNIQUE (arc_id, seq)
    );
    CREATE TABLE triages (
        id INTEGER PRIMARY KEY,
        task_id INTEGER NOT NULL REFERENCES tasks(id),
        tier TEXT NOT NULL,
        route_tier TEXT NOT NULL,
        shadow_tier TEXT,
        effort TEXT,
        result TEXT NOT NULL,
        config_hash TEXT NOT NULL,
        created_at TEXT NOT NULL
    );
    """,
    # Phase O2: what each task's gates run, every local attempt with its gate verdicts, and every probe.
    """
    ALTER TABLE tasks ADD COLUMN gates TEXT NOT NULL DEFAULT '{}';
    CREATE TABLE probes (
        id INTEGER PRIMARY KEY,
        task_id INTEGER NOT NULL REFERENCES tasks(id),
        models TEXT NOT NULL,
        difficulty INTEGER,
        result TEXT,
        created_at TEXT NOT NULL,
        finished_at TEXT
    );
    CREATE TABLE attempts (
        id INTEGER PRIMARY KEY,
        task_id INTEGER NOT NULL REFERENCES tasks(id),
        probe_id INTEGER REFERENCES probes(id),
        kind TEXT NOT NULL,
        model TEXT NOT NULL,
        base_sha TEXT NOT NULL,
        sandbox TEXT,
        state TEXT NOT NULL DEFAULT 'running',
        passed INTEGER,
        result TEXT,
        results_dir TEXT,
        created_at TEXT NOT NULL,
        finished_at TEXT
    );
    """,
    # Phase O3: the Overtoad's decisions, cloud sessions, every handoff sent to one, a session's reports as attempts
    # of kind 'cloud', and the later task (by seq) whose check judges a task that has none of its own.
    """
    CREATE TABLE decisions (
        id INTEGER PRIMARY KEY,
        arc_id INTEGER NOT NULL REFERENCES arcs(id),
        task_id INTEGER REFERENCES tasks(id),
        text TEXT NOT NULL,
        state TEXT NOT NULL CHECK (state IN ('waiting', 'granted', 'refused')),
        source TEXT,
        created_at TEXT NOT NULL,
        decided_at TEXT
    );
    CREATE TABLE sessions (
        id INTEGER PRIMARY KEY,
        arc_id INTEGER NOT NULL REFERENCES arcs(id),
        task_id INTEGER REFERENCES tasks(id),
        tier TEXT NOT NULL,
        model TEXT NOT NULL,
        effort TEXT,
        claude_session_id TEXT NOT NULL UNIQUE,
        repo TEXT NOT NULL,
        cwd TEXT NOT NULL,
        branch TEXT,
        base_sha TEXT NOT NULL,
        skip_permissions INTEGER NOT NULL DEFAULT 0,
        state TEXT NOT NULL CHECK (state IN ('dry-run', 'active', 'failed', 'handed-off', 'closed')),
        results_dir TEXT NOT NULL,
        created_at TEXT NOT NULL,
        closed_at TEXT
    );
    CREATE TABLE messages (
        id INTEGER PRIMARY KEY,
        session_id INTEGER NOT NULL REFERENCES sessions(id),
        kind TEXT NOT NULL CHECK (kind IN ('full', 'follow-up')),
        path TEXT NOT NULL,
        sha256 TEXT NOT NULL,
        command TEXT NOT NULL,
        state TEXT NOT NULL CHECK (state IN ('dry-run', 'sent', 'failed')),
        output TEXT,
        attempt_mark INTEGER NOT NULL,
        decision_mark TEXT NOT NULL,
        created_at TEXT NOT NULL
    );
    ALTER TABLE attempts ADD COLUMN session_id INTEGER REFERENCES sessions(id);
    ALTER TABLE tasks ADD COLUMN judged_by INTEGER;
    """,
    # Phase O4: the work queue with leases (§7.4), each worker's heartbeat, every watchdog run (§7.5), and sessions
    # of kind 'external' for work done outside the orchestrator.
    """
    CREATE TABLE queue (
        id INTEGER PRIMARY KEY,
        task_id INTEGER NOT NULL REFERENCES tasks(id),
        kind TEXT NOT NULL CHECK (kind IN ('attempt', 'probe', 'verify')),
        tier TEXT,
        model TEXT,
        repo TEXT NOT NULL,
        base_sha TEXT,
        session_id INTEGER REFERENCES sessions(id),
        state TEXT NOT NULL CHECK (state IN ('queued', 'leased', 'done', 'failed')),
        leased_by TEXT,
        lease_expires TEXT,
        leases INTEGER NOT NULL DEFAULT 0,
        result TEXT,
        created_at TEXT NOT NULL,
        finished_at TEXT
    );
    CREATE TABLE workers (
        name TEXT PRIMARY KEY,
        pid INTEGER NOT NULL,
        started_at TEXT NOT NULL,
        heartbeat_at TEXT NOT NULL,
        state TEXT NOT NULL,
        detail TEXT
    );
    CREATE TABLE watchdog_runs (
        id INTEGER PRIMARY KEY,
        alerts INTEGER NOT NULL,
        findings TEXT NOT NULL,
        metrics TEXT NOT NULL,
        created_at TEXT NOT NULL
    );
    ALTER TABLE sessions ADD COLUMN kind TEXT NOT NULL DEFAULT 'cloud';
    """,
    # The repository an arc works on, its primary checkout a sibling of the orchestrator's own under the ecosystem
    # root (sandbox.target_checkout). Every arc before this one worked on juniper-ml (plan §9.9).
    """
    ALTER TABLE arcs ADD COLUMN target TEXT NOT NULL DEFAULT 'juniper-ml';
    """,
]


class SchemaError(Exception):
    pass


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def resolve_path(path: str | Path | None = None) -> Path:
    return Path(path or os.environ.get("JUNIPER_ORCH_DB") or DEFAULT_PATH)


def connect(path: str | Path | None = None) -> sqlite3.Connection:
    """Open (creating if needed) the database and migrate it to the current schema version."""
    target = resolve_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(target)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    # Processes that open the database together (the deploy starts the worker and the watchdog at once) must not
    # both read the old version and both migrate, and switching a new file to WAL fails while another connection
    # holds it. executescript commits any open transaction before it runs, so SQLite's own lock cannot span the
    # version read and the migration; a file lock beside the database serializes the whole setup.
    with open(target.with_name(target.name + ".migrate.lock"), "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        conn.execute("PRAGMA journal_mode=WAL")
        migrate(conn)
    return conn


def migrate(conn: sqlite3.Connection) -> int:
    version = conn.execute("PRAGMA user_version").fetchone()[0]
    if version > len(MIGRATIONS):
        raise SchemaError(f"database schema version {version} is newer than this code's {len(MIGRATIONS)}")
    for number in range(version, len(MIGRATIONS)):
        conn.executescript(f"BEGIN;\n{MIGRATIONS[number]}\nPRAGMA user_version = {number + 1};\nCOMMIT;")
    return len(MIGRATIONS)


SLUG = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


def add_arc(conn, slug: str, title: str, description: str, source_path: str | None = None, source_sha256: str | None = None, repos=(), files=(), target: str = "juniper-ml") -> int:
    if not SLUG.fullmatch(slug):
        raise ValueError(f"arc slug {slug!r} does not match {SLUG.pattern}")
    with conn:
        cur = conn.execute(
            "INSERT INTO arcs (slug, title, source_path, source_sha256, description, repos, files, target, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (slug, title, source_path, source_sha256, description, json.dumps(list(repos)), json.dumps(list(files)), target, now()),
        )
    return cur.lastrowid


def set_arc_triage(conn, arc_id: int, result: dict) -> None:
    with conn:
        conn.execute("UPDATE arcs SET triage = ? WHERE id = ?", (json.dumps(result), arc_id))


def get_arc(conn, ref: str) -> sqlite3.Row | None:
    """An arc by slug or numeric id."""
    row = conn.execute("SELECT * FROM arcs WHERE slug = ?", (ref,)).fetchone()
    if row is None and str(ref).isdigit():
        row = conn.execute("SELECT * FROM arcs WHERE id = ?", (int(ref),)).fetchone()
    return row


def add_task(conn, arc_id: int, title: str, description: str = "", repos=(), files=(), category: str | None = None, check_cmd: str | None = None, raises: dict | None = None, depends_on=(), judged_by: int | None = None) -> int:
    """Append a task to an arc; depends_on names earlier tasks of the same arc by seq, judged_by a later one."""
    seqs = {r[0] for r in conn.execute("SELECT seq FROM tasks WHERE arc_id = ?", (arc_id,))}
    missing = sorted(set(depends_on) - seqs)
    if missing:
        raise ValueError(f"depends on unknown task(s) {missing} of this arc")
    seq = max(seqs, default=0) + 1
    with conn:
        cur = conn.execute(
            "INSERT INTO tasks (arc_id, seq, title, description, repos, files, category, check_cmd, raises, depends_on, judged_by, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (arc_id, seq, title, description, json.dumps(list(repos)), json.dumps(list(files)), category, check_cmd, json.dumps(raises or {}), json.dumps(sorted(set(depends_on))), judged_by, now()),
        )
    return cur.lastrowid


def tasks(conn, arc_id: int) -> list[sqlite3.Row]:
    return conn.execute("SELECT * FROM tasks WHERE arc_id = ? ORDER BY seq", (arc_id,)).fetchall()


def task_input(row: sqlite3.Row) -> dict:
    """A task row as triage.triage() takes it."""
    return {
        "title": row["title"],
        "description": row["description"],
        "files": json.loads(row["files"]),
        "repos": json.loads(row["repos"]),
        "category": row["category"],
        "check": row["check_cmd"],
        "raises": json.loads(row["raises"]),
    }


def record_triage(conn, task_id: int, result: dict) -> None:
    with conn:
        conn.execute(
            "INSERT INTO triages (task_id, tier, route_tier, shadow_tier, effort, result, config_hash, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (task_id, result["tier"], result["route_tier"], result["shadow_tier"], result["effort"], json.dumps(result), result["config_hash"], now()),
        )
        conn.execute("UPDATE tasks SET state = 'triaged' WHERE id = ? AND state = 'new'", (task_id,))


def latest_triage(conn, task_id: int) -> dict | None:
    row = conn.execute("SELECT result FROM triages WHERE task_id = ? ORDER BY id DESC LIMIT 1", (task_id,)).fetchone()
    return json.loads(row[0]) if row else None


def set_task_gates(conn, task_id: int, gates: dict) -> None:
    with conn:
        conn.execute("UPDATE tasks SET gates = ? WHERE id = ?", (json.dumps(gates), task_id))


def start_attempt(conn, task_id: int, kind: str, model: str, base_sha: str, sandbox: str | None, probe_id: int | None = None, session_id: int | None = None) -> int:
    with conn:
        cur = conn.execute(
            "INSERT INTO attempts (task_id, probe_id, kind, model, base_sha, sandbox, session_id, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (task_id, probe_id, kind, model, base_sha, sandbox, session_id, now()),
        )
    return cur.lastrowid


def finish_attempt(conn, attempt_id: int, state: str, passed: bool | None, result: dict, results_dir: str | None) -> None:
    with conn:
        conn.execute(
            "UPDATE attempts SET state = ?, passed = ?, result = ?, results_dir = ?, finished_at = ? WHERE id = ?",
            (state, None if passed is None else int(passed), json.dumps(result), results_dir, now(), attempt_id),
        )


def start_probe(conn, task_id: int, models: list[str]) -> int:
    with conn:
        cur = conn.execute("INSERT INTO probes (task_id, models, created_at) VALUES (?, ?, ?)", (task_id, json.dumps(models), now()))
    return cur.lastrowid


def finish_probe(conn, probe_id: int, difficulty: int, result: dict) -> None:
    with conn:
        conn.execute("UPDATE probes SET difficulty = ?, result = ?, finished_at = ? WHERE id = ?", (difficulty, json.dumps(result), now(), probe_id))


def live_record(conn, model: str, category: str, since: str, limit: int = 10) -> list[bool]:
    """A certified model's last `limit` live verdicts in a category, newest first, from attempts started on or after
    `since` (YYYY-MM-DD). An 'error' attempt (Ollama down, a pack or sandbox fault) is not the model's and does not
    count; neither does one still running (phase O6, §6.3)."""
    rows = conn.execute(
        "SELECT a.passed FROM attempts a JOIN tasks t ON t.id = a.task_id WHERE a.kind = 'live' AND a.model = ? AND t.category = ?"
        " AND a.state IN ('passed', 'failed', 'malformed') AND a.created_at >= ? ORDER BY a.id DESC LIMIT ?",
        (model, category, since, limit),
    ).fetchall()
    return [bool(r[0]) for r in rows]


def set_task_state(conn, task_id: int, state: str) -> None:
    with conn:
        conn.execute("UPDATE tasks SET state = ? WHERE id = ?", (state, task_id))


def attempts(conn, task_id: int) -> list[sqlite3.Row]:
    return conn.execute("SELECT * FROM attempts WHERE task_id = ? ORDER BY id", (task_id,)).fetchall()


def add_decision(conn, arc_id: int, text: str, state: str, source: str | None = None, task_id: int | None = None) -> int:
    with conn:
        cur = conn.execute(
            "INSERT INTO decisions (arc_id, task_id, text, state, source, created_at, decided_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (arc_id, task_id, text, state, source, now(), None if state == "waiting" else now()),
        )
    return cur.lastrowid


def decide(conn, decision_id: int, state: str) -> None:
    with conn:
        conn.execute("UPDATE decisions SET state = ?, decided_at = ? WHERE id = ?", (state, now(), decision_id))


def decisions(conn, arc_id: int | None = None, state: str | None = None) -> list[sqlite3.Row]:
    sql, args = "SELECT * FROM decisions WHERE 1 = 1", []
    if arc_id is not None:
        sql, args = sql + " AND arc_id = ?", args + [arc_id]
    if state is not None:
        sql, args = sql + " AND state = ?", args + [state]
    return conn.execute(sql + " ORDER BY id", args).fetchall()


SESSION_KEYS = ("arc_id", "task_id", "tier", "model", "effort", "claude_session_id", "repo", "cwd", "branch", "base_sha", "skip_permissions", "state", "results_dir", "kind")


def add_session(conn, **values) -> int:
    """A session row; kind is 'cloud' (dispatched) unless given as 'external' (work done outside the orchestrator)."""
    values.setdefault("kind", "cloud")
    with conn:
        cur = conn.execute(f"INSERT INTO sessions ({', '.join(SESSION_KEYS)}, created_at) VALUES ({', '.join('?' * (len(SESSION_KEYS) + 1))})", [values[k] for k in SESSION_KEYS] + [now()])
    return cur.lastrowid


def get_session(conn, session_id: int) -> sqlite3.Row | None:
    return conn.execute("SELECT * FROM sessions WHERE id = ?", (session_id,)).fetchone()


def sessions(conn, arc_id: int | None = None) -> list[sqlite3.Row]:
    if arc_id is None:
        return conn.execute("SELECT * FROM sessions ORDER BY id").fetchall()
    return conn.execute("SELECT * FROM sessions WHERE arc_id = ? ORDER BY id", (arc_id,)).fetchall()


def set_session_state(conn, session_id: int, state: str) -> None:
    closed = now() if state in ("handed-off", "closed", "failed") else None
    with conn:
        conn.execute("UPDATE sessions SET state = ?, closed_at = ? WHERE id = ?", (state, closed, session_id))


def add_message(conn, session_id: int, kind: str, path: str, sha256: str, command: list[str], state: str, output: str | None) -> int:
    """Record a message with a watermark of the state it reported: the last attempt id and every decision's state,
    so a follow-up lists exactly what came after it. Timestamps have whole seconds and would miss a same-second change."""
    mark = conn.execute("SELECT COALESCE(MAX(id), 0) FROM attempts").fetchone()[0]
    decided = json.dumps({str(r[0]): r[1] for r in conn.execute("SELECT id, state FROM decisions")})
    with conn:
        cur = conn.execute(
            "INSERT INTO messages (session_id, kind, path, sha256, command, state, output, attempt_mark, decision_mark, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (session_id, kind, path, sha256, json.dumps(command), state, output, mark, decided, now()),
        )
    return cur.lastrowid


def messages(conn, session_id: int) -> list[sqlite3.Row]:
    return conn.execute("SELECT * FROM messages WHERE session_id = ? ORDER BY id", (session_id,)).fetchall()


def add_report(conn, session: sqlite3.Row, task_id: int, state: str, result: dict, verify: bool = False) -> int:
    """A session's report on a task: an attempt of kind 'cloud' (§5.3). done and failed finish the task, except that
    a done under `verify` leaves it 'verifying', unproven, until the worker's run of its check decides (phase O4)."""
    passed = None if verify else {"done": True, "failed": False}.get(state)
    task_state = "verifying" if verify and state == "done" else state
    with conn:
        cur = conn.execute(
            "INSERT INTO attempts (task_id, kind, model, base_sha, sandbox, state, passed, result, session_id, created_at, finished_at) VALUES (?, 'cloud', ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (task_id, session["model"], session["base_sha"], session["cwd"], state, None if passed is None else int(passed), json.dumps(result), session["id"], now(), now()),
        )
        if state in ("done", "blocked", "failed"):
            conn.execute("UPDATE tasks SET state = ? WHERE id = ?", (task_state, task_id))
    return cur.lastrowid


def stamp(offset_seconds: float = 0) -> str:
    """now(), moved by offset_seconds: a lease's expiry. The fixed format compares correctly as text."""
    return datetime.fromtimestamp(datetime.now(timezone.utc).timestamp() + offset_seconds, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def age_seconds(text: str) -> float:
    return datetime.now(timezone.utc).timestamp() - datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()


def enqueue(conn, task_id: int, kind: str, repo: str, base_sha: str | None = None, model: str | None = None, tier: str | None = None, session_id: int | None = None) -> int:
    with conn:
        cur = conn.execute(
            "INSERT INTO queue (task_id, kind, tier, model, repo, base_sha, session_id, state, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, 'queued', ?)",
            (task_id, kind, tier, model, repo, base_sha, session_id, now()),
        )
    return cur.lastrowid


def lease(conn, worker: str, seconds: int, local_ok: bool = True, prefer_model: str | None = None) -> sqlite3.Row | None:
    """Lease the next queued job to `worker` in one write transaction, so two workers never hold one job. A verify
    job comes first (it holds no model); then a local job for the model Ollama has loaded, to spare a reload (§7.4).
    Without `local_ok` (the GPU is busy) only verify jobs are leased."""
    kinds = ("attempt", "probe", "verify") if local_ok else ("verify",)
    conn.execute("BEGIN IMMEDIATE")
    try:
        row = conn.execute(
            f"SELECT id FROM queue WHERE state = 'queued' AND kind IN ({', '.join('?' * len(kinds))}) ORDER BY kind != 'verify', COALESCE(model, '') != ?, id LIMIT 1",
            (*kinds, prefer_model or ""),
        ).fetchone()
        if row:
            conn.execute("UPDATE queue SET state = 'leased', leased_by = ?, lease_expires = ?, leases = leases + 1 WHERE id = ?", (worker, stamp(seconds), row[0]))
        conn.commit()
    except BaseException:
        conn.rollback()
        raise
    return conn.execute("SELECT * FROM queue WHERE id = ?", (row[0],)).fetchone() if row else None


def renew(conn, job_id: int, worker: str, seconds: int) -> bool:
    """Extend a lease; False when `worker` no longer holds it (the watchdog took it back)."""
    with conn:
        return conn.execute("UPDATE queue SET lease_expires = ? WHERE id = ? AND state = 'leased' AND leased_by = ?", (stamp(seconds), job_id, worker)).rowcount == 1


def finish_job(conn, job_id: int, worker: str, state: str, result: dict) -> bool:
    """Record a leased job's end; False, recording nothing, when `worker` no longer holds the lease."""
    with conn:
        return conn.execute("UPDATE queue SET state = ?, result = ?, finished_at = ?, lease_expires = NULL WHERE id = ? AND state = 'leased' AND leased_by = ?", (state, json.dumps(result), now(), job_id, worker)).rowcount == 1


def release_job(conn, job_id: int, worker: str) -> bool:
    """Give a job back unfinished on a clean stop; the lease it used does not count toward max_leases."""
    with conn:
        return conn.execute("UPDATE queue SET state = 'queued', leased_by = NULL, lease_expires = NULL, leases = leases - 1 WHERE id = ? AND state = 'leased' AND leased_by = ?", (job_id, worker)).rowcount == 1


def expire_leases(conn, max_leases: int) -> list[dict]:
    """Return every expired lease to the queue, or fail its job once it has expired max_leases times."""
    out = []
    with conn:
        for row in conn.execute("SELECT * FROM queue WHERE state = 'leased' AND lease_expires < ?", (now(),)).fetchall():
            if row["leases"] >= max_leases:
                conn.execute("UPDATE queue SET state = 'failed', result = ?, finished_at = ?, lease_expires = NULL WHERE id = ?", (json.dumps({"error": f"lease held by {row['leased_by']} expired {row['leases']} time(s)"}), now(), row["id"]))
                out.append({"job": row["id"], "worker": row["leased_by"], "state": "failed"})
            else:
                conn.execute("UPDATE queue SET state = 'queued', leased_by = NULL, lease_expires = NULL WHERE id = ?", (row["id"],))
                out.append({"job": row["id"], "worker": row["leased_by"], "state": "queued"})
    return out


def queue_rows(conn, state: str | None = None) -> list[sqlite3.Row]:
    if state is None:
        return conn.execute("SELECT * FROM queue ORDER BY id").fetchall()
    return conn.execute("SELECT * FROM queue WHERE state = ? ORDER BY id", (state,)).fetchall()


def heartbeat(conn, name: str, pid: int, state: str, detail: str | None = None) -> None:
    """Record that worker `name` is alive; started_at resets when another process takes the name."""
    with conn:
        conn.execute(
            "INSERT INTO workers (name, pid, started_at, heartbeat_at, state, detail) VALUES (?, ?, ?, ?, ?, ?) "
            "ON CONFLICT (name) DO UPDATE SET started_at = CASE WHEN workers.pid = excluded.pid THEN workers.started_at ELSE excluded.started_at END, "
            "pid = excluded.pid, heartbeat_at = excluded.heartbeat_at, state = excluded.state, detail = excluded.detail",
            (name, pid, now(), now(), state, detail),
        )


def workers(conn) -> list[sqlite3.Row]:
    return conn.execute("SELECT * FROM workers ORDER BY name").fetchall()


def add_watchdog_run(conn, findings: list[dict], metrics: dict) -> int:
    alerts = sum(1 for f in findings if f["severity"] == "alert")
    with conn:
        cur = conn.execute("INSERT INTO watchdog_runs (alerts, findings, metrics, created_at) VALUES (?, ?, ?, ?)", (alerts, json.dumps(findings), json.dumps(metrics), now()))
    return cur.lastrowid


def last_watchdog_run(conn) -> sqlite3.Row | None:
    return conn.execute("SELECT * FROM watchdog_runs ORDER BY id DESC LIMIT 1").fetchone()
