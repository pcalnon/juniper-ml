#!/usr/bin/env python3
# =============================================================================
# Project:       Juniper
# Sub-Project:   juniper-ml (workstation backup infrastructure, host yamaguchi)
# Application:   Option-3 trial read-only check (run as pcalnon)
# Author:        Paul Calnon (drafted by Amp)
# Version:       0.2.0
# License:       MIT License
# Created:       2026-12-19
# =============================================================================
"""Read-only snapshot of the option-3 trial, taken as pcalnon between the Overtoad's steps.

Ad-hoc: serves only the trials of
notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_BACKUP-OPTION-3-TRIAL-RUNBOOK.md.

It reads, and changes nothing:
  - every trial folder and canary under /mnt/Backups/Trial/Dropbox/{Backups,T5,T5-renamed}
    (pcalnon can traverse the client's Dropbox folder but not list it, so the trees are named): inode, mode,
    owner, size, sha256 (where pcalnon can read it), `getfacl` and the names of its xattrs
    (never their values);
  - the transient units' state and the client's /proc status (uid, groups, NoNewPrivs);
  - the client unit's journal since the previous snapshot, with every line holding a URL
    dropped and only counted (the link URL must never be printed), and every system journal
    line naming pkexec since then (trial T-6);
  - the exporter's file /var/lib/dbxtrial-export/status.txt and its age;
  - the TCP and UDP listeners whose owner is the trial uid (`ss -e` shows the uid).

It writes one JSON snapshot under the primary checkout's tmp/backup-option3-trials/ and prints
what changed since the previous snapshot, or since the newest snapshot carrying the label
given with --against. Exit 0, or 2 for an unknown --against label.
"""

import argparse
import datetime
import hashlib
import json
import os
import pwd
import re
import subprocess
import sys
from pathlib import Path

TRIAL_HOME = Path("/mnt/Backups/Trial")
TREES = tuple(TRIAL_HOME / "Dropbox" / name for name in ("Backups", "T5", "T5-renamed"))
EXPORT = Path("/var/lib/dbxtrial-export/status.txt")
CLIENT_UNIT = "dbxtrial-dropbox.service"
UNITS = (CLIENT_UNIT, "dbxtrial-export.timer", "dbxtrial-export.service")
TRIAL_USER = "dbxtrial"
URL = re.compile(r"https?://", re.IGNORECASE)
# A fixed path under the primary checkout's tmp/, so that every snapshot lands in one place whichever
# checkout runs the script, and outlives any worktree.
DEFAULT_OUT = Path.home() / "Development" / "python" / "Juniper" / "juniper-ml" / "tmp" / "backup-option3-trials"


def run(argv):
    proc = subprocess.run(argv, capture_output=True, text=True, check=False)
    return proc.returncode, proc.stdout, proc.stderr.strip()


def sha256(path):
    try:
        digest = hashlib.sha256()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                digest.update(chunk)
        return digest.hexdigest()
    except OSError as exc:
        return f"unreadable ({exc.strerror})"


def entry(path):
    try:
        st = os.lstat(path)
    except OSError as exc:
        return {"error": exc.strerror}
    item = {
        "ino": st.st_ino,
        "mode": oct(st.st_mode & 0o7777),
        "owner": f"{st.st_uid}:{st.st_gid}",
        "size": st.st_size,
        "mtime": datetime.datetime.fromtimestamp(st.st_mtime, datetime.UTC).isoformat(timespec="seconds"),
        "ctime": datetime.datetime.fromtimestamp(st.st_ctime, datetime.UTC).isoformat(timespec="seconds"),
    }
    _, acl, err = run(["getfacl", "-cp", str(path)])
    item["acl"] = acl.split() if acl else [f"error: {err}"]
    try:
        item["xattrs"] = sorted(os.listxattr(path, follow_symlinks=False))
    except OSError as exc:
        item["xattrs"] = [f"error: {exc.strerror}"]
    if os.path.isfile(path):
        item["sha256"] = sha256(path)
    return item


def tree():
    found = {}
    for path in (TRIAL_HOME, TRIAL_HOME / "Dropbox", *TREES):
        found[str(path)] = entry(path)
    for tree_root in TREES:
        if not tree_root.is_dir():
            continue
        try:
            def walk_error(exc):
                found[f"walk-error {exc.filename}"] = {"error": exc.strerror}

            for dirpath, dirnames, filenames in os.walk(tree_root, onerror=walk_error):
                for name in sorted(dirnames + filenames):
                    path = Path(dirpath) / name
                    found[str(path)] = entry(path)
        except OSError as exc:
            found["walk"] = {"error": exc.strerror}
    return found


def units():
    state = {}
    for unit in UNITS:
        _, out, _ = run(["systemctl", "show", unit, "--no-pager", "-p", "ActiveState", "-p", "SubState", "-p", "MainPID", "-p", "NRestarts", "-p", "ExecMainStartTimestamp", "-p", "Result", "-p", "CPUUsageNSec"])
        state[unit] = dict(line.split("=", 1) for line in out.splitlines() if "=" in line)
    pid = state[CLIENT_UNIT].get("MainPID", "0")
    proc = {}
    if pid not in ("", "0"):
        try:
            for line in Path(f"/proc/{pid}/status").read_text().splitlines():
                key = line.split(":", 1)[0]
                if key in ("Name", "Uid", "Gid", "Groups", "NoNewPrivs"):
                    proc[key] = line.split(":", 1)[1].split()
        except OSError as exc:
            proc["error"] = exc.strerror
    state["client_proc"] = proc
    return state


def journal(since):
    argv = ["journalctl", "-u", CLIENT_UNIT, "-o", "short-iso", "--no-pager"]
    argv += ["--since", since] if since else ["-n", "200"]
    _, out, err = run(argv)
    kept, dropped = [], 0
    for line in out.splitlines():
        if URL.search(line):
            dropped += 1
        else:
            kept.append(line)
    return {"lines": kept[-200:], "kept": len(kept), "dropped_url_lines": dropped, "error": err}


def pkexec(since):
    # Every system journal line naming pkexec, from any unit or uid (pcalnon reads it through adm). journalctl
    # exits 1 when --grep matches nothing, which is the expected case.
    argv = ["journalctl", "--grep=pkexec", "--case-sensitive=false", "-o", "short-iso", "--no-pager", "--since", since or "-24h"]
    code, out, err = run(argv)
    lines = [line for line in out.splitlines() if line.strip() and not line.startswith("-- ") and not URL.search(line)]
    return {"lines": lines[-50:], "count": len(lines), "error": err if code not in (0, 1) else ""}


def exporter(now):
    try:
        st = EXPORT.stat()
        text = EXPORT.read_text()
    except OSError as exc:
        return {"error": exc.strerror}
    lines = [line for line in text.splitlines() if not URL.search(line)]
    return {"age_s": int(now.timestamp() - st.st_mtime), "lines": lines}


def listeners():
    try:
        uid = pwd.getpwnam(TRIAL_USER).pw_uid
    except KeyError:
        return ["no such user"]
    _, out, _ = run(["ss", "-Hltune"])
    return [" ".join(line.split()[:5]) for line in out.splitlines() if re.search(rf"\buid:{uid}\b", line)]


def changes(prev, cur):
    lines = []
    old, new = prev.get("tree", {}), cur["tree"]
    for path in sorted(set(old) | set(new)):
        a, b = old.get(path), new.get(path)
        if a is None:
            lines.append(f"NEW      {path}")
        elif b is None:
            lines.append(f"GONE     {path}")
        elif "error" in a and "error" not in b:
            lines.append(f"PRESENT  {path} (was: {a['error']})")
        elif "error" in b and "error" not in a:
            lines.append(f"MISSING  {path}: {b['error']}")
        elif "error" in a:
            continue
        else:
            for key, label in (("ino", "INODE"), ("sha256", "CONTENT"), ("acl", "ACL"), ("xattrs", "XATTRS"), ("mode", "MODE"), ("owner", "OWNER")):
                if a.get(key) != b.get(key):
                    lines.append(f"{label:<8} {path}: {a.get(key)} -> {b.get(key)}")
    return lines or ["no change in the tree"]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("label", help="the runbook step this snapshot follows, e.g. T1-baseline")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--against", metavar="LABEL", help="compare with the newest snapshot carrying this label instead of the previous one")
    args = parser.parse_args()

    now = datetime.datetime.now(datetime.UTC)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    previous = sorted(args.out_dir.glob("check_*.json"), key=lambda path: path.stat().st_mtime_ns)
    last = json.loads(previous[-1].read_text()) if previous else {}
    since = last.get("time")
    prev, against = last, previous[-1].name if previous else "none"
    if args.against:
        named = [path for path in previous if json.loads(path.read_text()).get("label") == args.against]
        if not named:
            parser.error(f"no snapshot labelled {args.against!r} in {args.out_dir}")
        prev, against = json.loads(named[-1].read_text()), named[-1].name
    if since:
        since = datetime.datetime.fromisoformat(since).astimezone().strftime("%Y-%m-%d %H:%M:%S")

    cur = {"time": now.isoformat(timespec="seconds"), "label": args.label, "tree": tree(), "units": units(), "journal": journal(since), "pkexec": pkexec(since), "exporter": exporter(now), "listeners": listeners()}
    target = args.out_dir / f"check_{now.strftime('%Y%m%dT%H%M%S.%fZ')}_{re.sub(r'[^A-Za-z0-9_.-]', '_', args.label)}.json"
    target.write_text(json.dumps(cur, indent=1, sort_keys=True) + "\n")

    print(f"snapshot {target.name} (compared with: {against})")
    for line in changes(prev, cur):
        print(line)
    client = cur["units"][CLIENT_UNIT]
    print(f"client {client.get('ActiveState')}/{client.get('SubState')} NRestarts={client.get('NRestarts')} CPUUsageNSec={client.get('CPUUsageNSec')} proc={cur['units']['client_proc']}")
    print(f"journal: {cur['journal']['kept']} lines kept, {cur['journal']['dropped_url_lines']} URL lines dropped")
    for line in cur["journal"]["lines"][-15:]:
        print(f"  {line[:200]}")
    pk = cur["pkexec"]
    print(f"pkexec lines in the system journal: {pk['count']}{' (error: ' + pk['error'] + ')' if pk['error'] else ''}")
    for line in pk["lines"][-10:]:
        print(f"  {line[:200]}")
    exp = cur["exporter"]
    print(f"exporter: {exp.get('error') or str(exp['age_s']) + ' s old'}")
    for line in exp.get("lines", []):
        print(f"  {line[:200]}")
    print(f"listeners as {TRIAL_USER}: {cur['listeners'] or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
