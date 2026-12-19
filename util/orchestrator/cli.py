#!/usr/bin/env python3
"""juniper-orch: take in work arcs, decompose them into tasks, triage each task, and report status.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-17
Status:      permanent utility (phases O1 to O3)
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md (§7.2, §9 row O1);
             conf/orchestrator/; tests/test_orchestrator.py

Usage:
  python3 util/orchestrator/cli.py arc add HANDOFF.md [--slug S] [--repo R ...] [--file F ...]
  python3 util/orchestrator/cli.py arc decompose ARC --file DECOMPOSITION.yaml
  python3 util/orchestrator/cli.py task add ARC --title T [--description D] [--file F ...] [--repo R ...]
                                   [--category C] [--check CMD] [--raise DIM=N:REASON ...] [--after SEQ ...]
  python3 util/orchestrator/cli.py task triage ARC [--seq N ...] [--all]
  python3 util/orchestrator/cli.py attempt ARC SEQ --model M [--base REV] [--memory-dir D] [--keep]
  python3 util/orchestrator/cli.py probe ARC SEQ [--model M ...] [--base REV] [--memory-dir D] [--keep]
  python3 util/orchestrator/cli.py dispatch ARC [--seq N] [--base REV] [--effort E] [--skip-permissions] [--dry-run]
  python3 util/orchestrator/cli.py follow-up SESSION [--seq N] [--note TEXT] [--skip-permissions] [--dry-run]
  python3 util/orchestrator/cli.py report SESSION --seq N --state progress|done|blocked|failed --note TEXT [--pr URL]
  python3 util/orchestrator/cli.py decision add ARC --text T [--seq N] [--source S]
  python3 util/orchestrator/cli.py decision set ID granted|refused   (the operator's; `add` records only waiting)
  python3 util/orchestrator/cli.py session set SESSION handed-off|closed
  python3 util/orchestrator/cli.py status [--arc ARC] [--json]

Global options --db PATH (default $JUNIPER_ORCH_DB or ~/.local/state/juniper/orchestrator/state.db) and
--config-dir DIR (default conf/orchestrator/) go before the subcommand.

`arc add` triages the arc as a whole and records its lead tier. `arc decompose` takes a hand-written (later, a
model-proposed) list of tasks; each task names its files, repositories, category, mechanical check, raises and
the earlier tasks it waits for. `task triage` scores tasks still untriaged (or --all again, after a config
change); every result keeps its reasons and the config hash it was made under.

`attempt` runs one local model on a task in a sandbox from REV and judges it with gates P3 to P7; `probe` runs
two or three models in turn and records a difficulty estimate (gates.yaml's probe caps and default models). Both
refuse a task that triage put under a hard exclusion. Nothing either does is pushed.

`dispatch` starts a cloud session on a task, or on the whole arc as its lead without --seq: a worktree from REV
(default origin/main), a full handoff that must pass the rubric's mechanical checks, and a headless launch through
scripts/wake_the_claude.bash. `follow-up` resumes the same Claude Code session with only what changed. A session
reports with `report` (an attempt of kind cloud); `decision` records what the Overtoad holds, and `status` lists
waiting decisions first. `session set` marks a session handed off or closed, after which it gets no follow-up.

Exit status: 0 on success (`attempt`: the attempt passed its gates; 1 when it did not; `dispatch` and `follow-up`: 1 when the
launcher failed); 2 on an invalid config, decomposition or argument, an unknown arc or session, or a refused dispatch.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import yaml  # noqa: E402

from orchestrator import cloud_dispatch, config, db, gates, handoff, local_attempt, probe  # noqa: E402
from orchestrator.config import DIMENSIONS  # noqa: E402
from orchestrator.triage import triage, triage_arc  # noqa: E402

TASK_KEYS = {"title", "description", "files", "repos", "category", "check", "raises", "after", "gates", "judged_by"}
SHORT = {"size": "S", "complexity": "X", "criticality": "C", "difficulty": "D", "creativity": "K"}


class UsageError(Exception):
    pass


def parse_raise(text: str) -> tuple[str, dict]:
    match = re.fullmatch(r"(\w+)=(\d):(.+)", text.strip(), flags=re.S)
    if not match:
        raise UsageError(f"--raise {text!r}: expected DIM=N:REASON")
    return match.group(1), {"score": int(match.group(2)), "reason": match.group(3).strip()}


def check_raises(raises: dict, where: str) -> dict:
    if not isinstance(raises, dict):
        raise UsageError(f"{where}: raises must be a mapping")
    for dim, value in raises.items():
        if dim not in DIMENSIONS:
            raise UsageError(f"{where}: raises.{dim}: not one of {', '.join(DIMENSIONS)}")
        if not (isinstance(value, dict) and set(value) == {"score", "reason"}):
            raise UsageError(f"{where}: raises.{dim}: must have exactly score and reason")
        if not (isinstance(value["score"], int) and not isinstance(value["score"], bool) and 0 <= value["score"] <= 3):
            raise UsageError(f"{where}: raises.{dim}.score: must be an integer from 0 to 3")
        if not (isinstance(value["reason"], str) and value["reason"].strip()):
            raise UsageError(f"{where}: raises.{dim}.reason: must be a non-empty string")
    return raises


def get_arc(conn, ref: str):
    row = db.get_arc(conn, ref)
    if row is None:
        raise UsageError(f"no arc {ref!r}")
    return row


def cmd_arc_add(conn, cfg, args) -> int:
    path = Path(args.handoff)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise UsageError(f"cannot read {path}: {exc}") from exc
    title = next((line[2:].strip() for line in text.splitlines() if line.startswith("# ")), "")
    if not title:
        raise UsageError(f"{path}: no '# ' title line")
    slug = args.slug or re.sub(r"^HANDOFF_", "", path.stem)
    if not db.SLUG.fullmatch(slug):
        raise UsageError(f"arc slug {slug!r} must match {db.SLUG.pattern}: it becomes a branch, a directory and a shell word")
    if db.get_arc(conn, slug):
        raise UsageError(f"arc {slug!r} already exists")
    arc_id = db.add_arc(conn, slug, title, text, str(path), hashlib.sha256(text.encode()).hexdigest(), args.repo, args.file)
    result = triage_arc({"title": title, "description": text, "files": args.file, "repos": args.repo}, cfg)
    db.set_arc_triage(conn, arc_id, result)
    print(f"arc {slug} (id {arc_id}): lead {result['lead_tier']} ({result['lead_effort']}), decomposer {result['decomposer_tier']}")
    print_reasons(result, indent="  ")
    return 0


def load_decomposition(path: Path) -> list[dict]:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise UsageError(f"cannot read {path}: {exc}") from exc
    items = data.get("tasks") if isinstance(data, dict) else None
    if not isinstance(items, list) or not items:
        raise UsageError(f"{path}: must be a mapping with a non-empty tasks list")
    for i, item in enumerate(items, 1):
        where = f"{path.name}: tasks[{i}]"
        if not isinstance(item, dict) or not isinstance(item.get("title"), str) or not item["title"].strip():
            raise UsageError(f"{where}: must be a mapping with a non-empty title")
        unknown = set(item) - TASK_KEYS
        if unknown:
            raise UsageError(f"{where}: unknown key(s) {sorted(unknown)}")
        for key in ("files", "repos", "after"):
            if not isinstance(item.get(key, []), list):
                raise UsageError(f"{where}: {key} must be a list")
        if any(not isinstance(n, int) or not 1 <= n < i for n in item.get("after", [])):
            raise UsageError(f"{where}: after must name earlier tasks by number (1 to {i - 1})")
        judge = item.get("judged_by")
        if judge is not None and (not isinstance(judge, int) or isinstance(judge, bool) or not i < judge <= len(items) or item.get("check") or not items[judge - 1].get("check")):
            raise UsageError(f"{where}: judged_by must name a later task that has a check, on a task without one")
        check_raises(item.get("raises", {}), where)
        try:
            gates.check_spec(item.get("gates", {}), where)
        except ValueError as exc:
            raise UsageError(str(exc)) from exc
    return items


def cmd_arc_decompose(conn, cfg, args) -> int:
    arc = get_arc(conn, args.arc)
    if db.tasks(conn, arc["id"]):
        raise UsageError(f"arc {arc['slug']} already has tasks; add more with `task add`")
    items = load_decomposition(Path(args.file))
    for item in items:
        task_id = db.add_task(conn, arc["id"], item["title"].strip(), item.get("description", ""), item.get("repos", []), item.get("files", []), item.get("category"), item.get("check"), item.get("raises", {}), item.get("after", []), item.get("judged_by"))
        if item.get("gates"):
            db.set_task_gates(conn, task_id, item["gates"])
    print(f"arc {arc['slug']}: {len(items)} task(s) added; run `task triage {arc['slug']}`")
    return 0


def cmd_task_add(conn, cfg, args) -> int:
    arc = get_arc(conn, args.arc)
    raises = check_raises(dict(parse_raise(r) for r in args.raise_), "--raise")
    try:
        task_id = db.add_task(conn, arc["id"], args.title, args.description, args.repo, args.file, args.category, args.check, raises, args.after)
    except ValueError as exc:
        raise UsageError(str(exc)) from exc
    seq = conn.execute("SELECT seq FROM tasks WHERE id = ?", (task_id,)).fetchone()[0]
    print(f"arc {arc['slug']}: task {seq} added")
    return 0


def cmd_task_triage(conn, cfg, args) -> int:
    arc = get_arc(conn, args.arc)
    rows = db.tasks(conn, arc["id"])
    if args.seq:
        unknown = sorted(set(args.seq) - {r["seq"] for r in rows})
        if unknown:
            raise UsageError(f"arc {arc['slug']} has no task(s) {unknown}")
        rows = [r for r in rows if r["seq"] in args.seq]
    elif not args.all:
        rows = [r for r in rows if r["state"] == "new"]
    for row in rows:
        result = triage(db.task_input(row), cfg)
        db.record_triage(conn, row["id"], result)
        print(f"#{row['seq']} {row['title']}: {describe(result)}")
    print(f"arc {arc['slug']}: {len(rows)} task(s) triaged")
    return 0


REPO = Path(__file__).resolve().parents[2]


def get_task(conn, arc, seq: int):
    row = conn.execute("SELECT * FROM tasks WHERE arc_id = ? AND seq = ?", (arc["id"], seq)).fetchone()
    if row is None:
        raise UsageError(f"arc {arc['slug']} has no task {seq}")
    return row


def attempt_kw(args) -> dict:
    primary = local_attempt.sandbox.primary_checkout(REPO)
    memory = Path(args.memory_dir) if args.memory_dir else Path.home() / ".claude" / "projects" / str(primary).replace("/", "-") / "memory"
    return {"repo": REPO, "juniper": primary.parent, "base": args.base, "memory_dir": memory, "keep": args.keep}


def print_attempt(r: dict) -> None:
    print(f"attempt {r['attempt_id']} {r['model']}: {r['state']}" + (f" ({r.get('model_seconds')} s in the model)" if r.get("model_seconds") is not None else ""))
    for name, v in (r.get("gates") or {}).items():
        print(f"  {name} {v['status']}: {v['reason']}")
    for key in ("malformed", "error", "note"):
        if r.get(key):
            print(f"  {key}: {r[key]}")
    print(f"  results: {r['results_dir']}")


def cmd_attempt(conn, cfg, args) -> int:
    task = get_task(conn, get_arc(conn, args.arc), args.seq)
    try:
        result = local_attempt.run(conn, cfg, task, args.model, **attempt_kw(args))
    except local_attempt.AttemptError as exc:
        raise UsageError(str(exc)) from exc
    print_attempt(result)
    return 0 if result["passed"] else 1


def cmd_probe(conn, cfg, args) -> int:
    task = get_task(conn, get_arc(conn, args.arc), args.seq)
    try:
        summary = probe.run(conn, cfg, task, args.model or cfg["gates"]["probe"]["models"], **attempt_kw(args))
    except probe.ProbeError as exc:
        raise UsageError(str(exc)) from exc
    for r in summary["attempts"]:
        print(f"attempt {r['attempt_id']} {r['model']}: {r['state']}" + "".join(f" {n}={v['status']}" for n, v in (r.get("gates") or {}).items()))
    if summary["skipped"]:
        print(f"skipped (time cap): {', '.join(summary['skipped'])}")
    print(f"probe {summary['probe_id']}: difficulty {summary['difficulty']} ({summary['reason']})")
    return 0


def get_session(conn, ref: int):
    row = db.get_session(conn, ref)
    if row is None:
        raise UsageError(f"no session {ref}")
    return row


def print_sent(r: dict) -> None:
    print(f"session {r['session_id']}: {r['state']}")
    print("  handoff: " + r["handoff"])
    print("  command: " + " ".join(r["command"]))
    if r.get("log"):
        print("  log: " + r["log"])
    if r["state"] == "failed":
        print("  " + (r.get("output") or "").strip().replace("\n", "\n  "))


def cmd_dispatch(conn, cfg, args) -> int:
    arc = get_arc(conn, args.arc)
    task = get_task(conn, arc, args.seq) if args.seq else None
    try:
        r = cloud_dispatch.dispatch(conn, cfg, arc, task, REPO, local_attempt.sandbox.primary_checkout(REPO).parent, base=args.base, effort=args.effort, skip_permissions=args.skip_permissions, dry_run=args.dry_run)
    except cloud_dispatch.DispatchError as exc:
        raise UsageError(str(exc)) from exc
    print(f"{r['tier']} {r['model']}/{r['effort']} on {r['branch']} at {r['base_sha'][:8]}; Claude Code session {r['claude_session_id']}")
    print_sent(r)
    return 0 if r["state"] in ("sent", "dry-run") else 1


def cmd_follow_up(conn, cfg, args) -> int:
    session = get_session(conn, args.session)
    task = None
    if args.seq:
        arc = conn.execute("SELECT * FROM arcs WHERE id = ?", (session["arc_id"],)).fetchone()
        task = get_task(conn, arc, args.seq)
    try:
        r = cloud_dispatch.follow_up(conn, session, task, args.note, skip_permissions=args.skip_permissions, dry_run=args.dry_run)
    except (cloud_dispatch.DispatchError, handoff.HandoffError) as exc:
        raise UsageError(str(exc)) from exc
    print_sent(r)
    return 0 if r["state"] in ("sent", "dry-run") else 1


def cmd_report(conn, cfg, args) -> int:
    session = get_session(conn, args.session)
    arc = conn.execute("SELECT * FROM arcs WHERE id = ?", (session["arc_id"],)).fetchone()
    task = get_task(conn, arc, args.seq)
    result = {"note": args.note, "pr": args.pr, "head_sha": local_attempt.subprocess_out(Path(session["cwd"]), "rev-parse", "HEAD").strip() if Path(session["cwd"]).is_dir() else None}
    attempt_id = db.add_report(conn, session, task["id"], args.state, result)
    print(f"arc {arc['slug']} task {task['seq']}: {args.state} (attempt {attempt_id})")
    return 0


def cmd_decision(conn, cfg, args) -> int:
    if args.action == "add":
        arc = get_arc(conn, args.arc)
        task_id = get_task(conn, arc, args.seq)["id"] if args.seq else None
        decision_id = db.add_decision(conn, arc["id"], args.text, "waiting", args.source, task_id)
        print(f"decision {decision_id}: waiting")
    else:
        if not conn.execute("SELECT 1 FROM decisions WHERE id = ?", (args.id,)).fetchone():
            raise UsageError(f"no decision {args.id}")
        db.decide(conn, args.id, args.state)
        print(f"decision {args.id}: {args.state}")
    return 0


def cmd_session(conn, cfg, args) -> int:
    get_session(conn, args.session)
    db.set_session_state(conn, args.session, args.state)
    print(f"session {args.session}: {args.state}")
    return 0


def describe(result: dict) -> str:
    scores = " ".join(f"{SHORT[d]}{result['scores'][d]}" for d in DIMENSIONS)
    route = f"{result['route_tier']} {result['model']}" + (f"/{result['effort']}" if result["effort"] else "")
    shadow = f", shadow {result['shadow_tier']}" if result["shadow_tier"] else ""
    return f"{result['tier']} -> {route}{shadow} [{scores} = {result['total']}]"


def print_reasons(result: dict, indent: str) -> None:
    for key in list(DIMENSIONS) + ["tier"]:
        for reason in result["reasons"][key]:
            print(f"{indent}{key}: {reason}")


def arc_report(conn, arc) -> dict:
    tasks = []
    for row in db.tasks(conn, arc["id"]):
        tasks.append({"seq": row["seq"], "title": row["title"], "state": row["state"], "category": row["category"], "after": json.loads(row["depends_on"]), "triage": db.latest_triage(conn, row["id"])})
    decisions = [{k: d[k] for k in ("id", "text", "state", "source", "created_at", "decided_at")} for d in db.decisions(conn, arc["id"])]
    sessions = [{k: s[k] for k in ("id", "tier", "model", "effort", "claude_session_id", "cwd", "branch", "state", "created_at")} for s in db.sessions(conn, arc["id"])]
    return {"slug": arc["slug"], "title": arc["title"], "state": arc["state"], "source_path": arc["source_path"], "source_sha256": arc["source_sha256"], "triage": json.loads(arc["triage"]) if arc["triage"] else None, "tasks": tasks, "decisions": decisions, "sessions": sessions}


def cmd_status(conn, cfg, args) -> int:
    arcs = [get_arc(conn, args.arc)] if args.arc else conn.execute("SELECT * FROM arcs ORDER BY id").fetchall()
    reports = [arc_report(conn, arc) for arc in arcs]
    if args.json:
        print(json.dumps({"config_hash": cfg["hash"], "arcs": reports}, indent=2))
        return 0
    if not reports:
        print("no arcs")
    waiting = [(rep["slug"], d) for rep in reports for d in rep["decisions"] if d["state"] == "waiting"]
    if waiting:
        print("waiting for the Overtoad:")
        for slug, d in waiting:
            print(f"  decision {d['id']} ({slug}): {d['text']}")
    for rep in reports:
        lead = rep["triage"] or {}
        untriaged = sum(1 for t in rep["tasks"] if t["triage"] is None)
        routes: dict[str, int] = {}
        for t in rep["tasks"]:
            if t["triage"]:
                key = t["triage"]["route_tier"] + (f" (shadow {t['triage']['shadow_tier']})" if t["triage"]["shadow_tier"] else "")
                routes[key] = routes.get(key, 0) + 1
        print(f"{rep['slug']} [{rep['state']}] lead {lead.get('lead_tier')} ({lead.get('lead_effort')}), decomposer {lead.get('decomposer_tier')}: {len(rep['tasks'])} task(s), {untriaged} untriaged")
        if routes:
            print("  routes: " + ", ".join(f"{k} x{v}" for k, v in sorted(routes.items())))
        for s in rep["sessions"]:
            if s["state"] != "dry-run":
                print(f"  session {s['id']} [{s['state']}] {s['tier']} {s['model']}/{s['effort']} {s['branch']} ({s['claude_session_id']})")
        if args.arc:
            print(f"  {rep['title']}")
            if lead:
                print_reasons(lead, indent="    arc ")
            for t in rep["tasks"]:
                after = ", ".join(f"#{n}" for n in t["after"]) or "-"
                head = describe(t["triage"]) if t["triage"] else "untriaged"
                print(f"  #{t['seq']} [{t['state']}] {t['title']}\n      {head}; after {after}")
                if t["triage"]:
                    print_reasons(t["triage"], indent="      ")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="juniper-orch", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--db")
    parser.add_argument("--config-dir")
    sub = parser.add_subparsers(dest="group", required=True)

    arc = sub.add_parser("arc").add_subparsers(dest="action", required=True)
    p = arc.add_parser("add")
    p.add_argument("handoff")
    p.add_argument("--slug")
    p.add_argument("--repo", action="append", default=[])
    p.add_argument("--file", action="append", default=[])
    p.set_defaults(func=cmd_arc_add)
    p = arc.add_parser("decompose")
    p.add_argument("arc")
    p.add_argument("--file", required=True)
    p.set_defaults(func=cmd_arc_decompose)

    task = sub.add_parser("task").add_subparsers(dest="action", required=True)
    p = task.add_parser("add")
    p.add_argument("arc")
    p.add_argument("--title", required=True)
    p.add_argument("--description", default="")
    p.add_argument("--file", action="append", default=[])
    p.add_argument("--repo", action="append", default=[])
    p.add_argument("--category")
    p.add_argument("--check")
    p.add_argument("--raise", dest="raise_", action="append", default=[])
    p.add_argument("--after", type=int, action="append", default=[])
    p.set_defaults(func=cmd_task_add)
    p = task.add_parser("triage")
    p.add_argument("arc")
    p.add_argument("--seq", type=int, action="append", default=[])
    p.add_argument("--all", action="store_true")
    p.set_defaults(func=cmd_task_triage)

    for name, func in (("attempt", cmd_attempt), ("probe", cmd_probe)):
        p = sub.add_parser(name)
        p.add_argument("arc")
        p.add_argument("seq", type=int)
        if name == "attempt":
            p.add_argument("--model", required=True)
        else:
            p.add_argument("--model", action="append", default=[])
        p.add_argument("--base", default="HEAD")
        p.add_argument("--memory-dir")
        p.add_argument("--keep", action="store_true")
        p.set_defaults(func=func)

    p = sub.add_parser("dispatch")
    p.add_argument("arc")
    p.add_argument("--seq", type=int)
    p.add_argument("--base", default="origin/main")
    p.add_argument("--effort", choices=config.EFFORTS)
    p.add_argument("--skip-permissions", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(func=cmd_dispatch)
    p = sub.add_parser("follow-up")
    p.add_argument("session", type=int)
    p.add_argument("--seq", type=int)
    p.add_argument("--note")
    p.add_argument("--skip-permissions", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(func=cmd_follow_up)
    p = sub.add_parser("report")
    p.add_argument("session", type=int)
    p.add_argument("--seq", type=int, required=True)
    p.add_argument("--state", choices=handoff.REPORT_STATES, required=True)
    p.add_argument("--note", required=True)
    p.add_argument("--pr")
    p.set_defaults(func=cmd_report)
    decision = sub.add_parser("decision").add_subparsers(dest="action", required=True)
    p = decision.add_parser("add")
    p.add_argument("arc")
    p.add_argument("--text", required=True)
    p.add_argument("--seq", type=int)
    p.add_argument("--source")
    p.set_defaults(func=cmd_decision)
    p = decision.add_parser("set")
    p.add_argument("id", type=int)
    p.add_argument("state", choices=("granted", "refused"))
    p.set_defaults(func=cmd_decision)
    session = sub.add_parser("session").add_subparsers(dest="action", required=True)
    p = session.add_parser("set")
    p.add_argument("session", type=int)
    p.add_argument("state", choices=("handed-off", "closed"))
    p.set_defaults(func=cmd_session)

    p = sub.add_parser("status")
    p.add_argument("--arc")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_status)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        cfg = config.load(args.config_dir)
        conn = db.connect(args.db)
    except (config.ConfigError, db.SchemaError, sqlite3.Error, OSError) as exc:
        print(f"juniper-orch: {exc}", file=sys.stderr)
        return 2
    try:
        return args.func(conn, cfg, args)
    except (UsageError, sqlite3.IntegrityError) as exc:
        print(f"juniper-orch: {exc}", file=sys.stderr)
        return 2
    finally:
        conn.close()


if __name__ == "__main__":
    sys.exit(main())
