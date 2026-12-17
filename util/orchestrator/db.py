"""The orchestrator's state database: SQLite in WAL mode, forward-only migrations.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-17
Status:      permanent utility (phases O1 and O2)
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md (§3, §7.4);
             tests/test_orchestrator.py

The database lives at a fixed path under ~/.local/state/, not tmp/, because other processes (the worker and the
watchdog of phase O4) must find it (Juniper AGENTS.md § Temporary files). JUNIPER_ORCH_DB or the CLI's --db
overrides it; tests point it into their own temporary directory.

MIGRATIONS is append-only: each entry moves the schema up one version, and a database newer than this code is
refused rather than guessed at. Phase O1 holds arcs, their tasks and every triage of each task; phase O2 adds each
task's gate spec, every local attempt with its gate verdicts, and every probe. Later phases add sessions,
certifications, decisions and the queue as new migrations.
"""

from __future__ import annotations

import json
import os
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
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    migrate(conn)
    return conn


def migrate(conn: sqlite3.Connection) -> int:
    version = conn.execute("PRAGMA user_version").fetchone()[0]
    if version > len(MIGRATIONS):
        raise SchemaError(f"database schema version {version} is newer than this code's {len(MIGRATIONS)}")
    for number in range(version, len(MIGRATIONS)):
        conn.executescript(f"BEGIN;\n{MIGRATIONS[number]}\nPRAGMA user_version = {number + 1};\nCOMMIT;")
    return len(MIGRATIONS)


def add_arc(conn, slug: str, title: str, description: str, source_path: str | None = None, source_sha256: str | None = None, repos=(), files=()) -> int:
    with conn:
        cur = conn.execute(
            "INSERT INTO arcs (slug, title, source_path, source_sha256, description, repos, files, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (slug, title, source_path, source_sha256, description, json.dumps(list(repos)), json.dumps(list(files)), now()),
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


def add_task(conn, arc_id: int, title: str, description: str = "", repos=(), files=(), category: str | None = None, check_cmd: str | None = None, raises: dict | None = None, depends_on=()) -> int:
    """Append a task to an arc; depends_on names earlier tasks of the same arc by seq."""
    seqs = {r[0] for r in conn.execute("SELECT seq FROM tasks WHERE arc_id = ?", (arc_id,))}
    missing = sorted(set(depends_on) - seqs)
    if missing:
        raise ValueError(f"depends on unknown task(s) {missing} of this arc")
    seq = max(seqs, default=0) + 1
    with conn:
        cur = conn.execute(
            "INSERT INTO tasks (arc_id, seq, title, description, repos, files, category, check_cmd, raises, depends_on, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (arc_id, seq, title, description, json.dumps(list(repos)), json.dumps(list(files)), category, check_cmd, json.dumps(raises or {}), json.dumps(sorted(set(depends_on))), now()),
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


def start_attempt(conn, task_id: int, kind: str, model: str, base_sha: str, sandbox: str | None, probe_id: int | None = None) -> int:
    with conn:
        cur = conn.execute(
            "INSERT INTO attempts (task_id, probe_id, kind, model, base_sha, sandbox, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (task_id, probe_id, kind, model, base_sha, sandbox, now()),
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


def attempts(conn, task_id: int) -> list[sqlite3.Row]:
    return conn.execute("SELECT * FROM attempts WHERE task_id = ? ORDER BY id", (task_id,)).fetchall()
