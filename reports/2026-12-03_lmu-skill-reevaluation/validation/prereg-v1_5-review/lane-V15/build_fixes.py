#!/usr/bin/env python3
"""Lane V15: apply fixes.json to copies of its targets in this directory and report each copy's sha256.

Each target is read from the file the review read (its sha256 must equal the one recorded in sha256_at_start.txt, or
the builder stops: a copy must derive from the reviewed bytes). The fixes apply in order; each old must occur exactly
once in its target as patched so far. A copy is written only for a target a fix touches, named as the run-3 addendum
asks: patched_preregistration_phase1_v1_5.md first, then patched_<the target's file name>. Also writes
my_v1_4_to_patched.diff (v1.4 against the patched pre-registration). Prints, and writes to build_fixes.out, every
copy's sha256. Never writes outside this directory. Written 2026-12-13; run from the worktree root:
    PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B tmp/reeval-v1_5-review/build_fixes.py
"""
import difflib
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path.cwd()
HERE = Path(__file__).resolve().parent
V14 = ROOT / "reports" / "2026-12-03_lmu-skill-reevaluation" / "preregistration_phase1.md"
V14_SHA = "03cfac6505d317ad080b85c3726694509e43f56f7d5bafd4e8f21ff0239414ed"
TARGETS = {
    "prereg": ("tmp/reeval/v1_5/preregistration_phase1_v1_5_DRAFT.md", "patched_preregistration_phase1_v1_5.md"),
    "plan": ("tmp/reeval/v1_5/plan_v0_11.md", "patched_plan_v0_11.md"),
    "log_row": ("tmp/reeval/v1_5/log_row.txt", "patched_log_row.txt"),
    "changes": ("tmp/reeval/v1_5/CHANGES.md", "patched_CHANGES.md"),
    "version_mentions": ("tmp/reeval/v1_5/version_mentions.txt", "patched_version_mentions.txt"),
    "script_constants": ("tmp/reeval/v1_5/script_constants.txt", "patched_script_constants.txt"),
    "edit_scripts": ("tmp/reeval/s9/edit_scripts.py", "patched_edit_scripts.py"),
    "note_pin_edits": ("tmp/reeval/s9c/note_pin_edits.py", "patched_note_pin_edits.py"),
    "readme_edits": ("tmp/reeval/s9c/readme_edits.py", "patched_readme_edits.py"),
    "log_row_py": ("tmp/reeval/s9c/log_row.py", "patched_log_row.py"),
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def start_hashes() -> dict:
    out = {}
    for line in (HERE / "sha256_at_start.txt").read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) == 2 and len(parts[0]) == 64:
            out[parts[1]] = parts[0]
    return out


def main() -> int:
    fixes = json.loads((HERE / "fixes.json").read_text(encoding="utf-8"))
    recorded = start_hashes()
    texts = {}
    for f in fixes:
        tgt = f["target"]
        if tgt not in TARGETS:
            sys.exit(f"{f['id']}: unknown target {tgt}")
        if tgt not in texts:
            src = TARGETS[tgt][0]
            data = (ROOT / src).read_bytes()
            if src in recorded and sha(data) != recorded[src]:
                sys.exit(f"{src} changed since the review started ({sha(data)[:16]} != {recorded[src][:16]})")
            if src not in recorded:
                sys.exit(f"{src}: no sha256 recorded at the start")
            texts[tgt] = data.decode("utf-8")
        k = texts[tgt].count(f["old"])
        if k != 1:
            sys.exit(f"{f['id']}: {k} occurrences of its old text in {tgt} as patched so far")
        texts[tgt] = texts[tgt].replace(f["old"], f["new"])
    if sha(V14.read_bytes()) != V14_SHA:
        sys.exit("v1.4 is not the live pre-registration")
    order = ["prereg"] + [t for t in TARGETS if t != "prereg"]
    lines = [f"lane V15 build_fixes.py: {len(fixes)} fixes from fixes.json (sha256 {sha((HERE / 'fixes.json').read_bytes())})"]
    for tgt in order:
        if tgt not in texts:
            continue
        name = TARGETS[tgt][1]
        data = texts[tgt].encode("utf-8")
        (HERE / name).write_bytes(data)
        n = sum(1 for f in fixes if f["target"] == tgt)
        lines.append(f"{sha(data)}  {name}  ({n} fix{'es' if n != 1 else ''} to {TARGETS[tgt][0]})")
    if "prereg" in texts:
        diff = difflib.unified_diff(V14.read_text(encoding="utf-8").splitlines(keepends=True),
                                    texts["prereg"].splitlines(keepends=True),
                                    fromfile="preregistration_phase1.md (v1.4, sha256 03cfac65...)",
                                    tofile="patched_preregistration_phase1_v1_5.md")
        (HERE / "my_v1_4_to_patched.diff").write_text("".join(diff), encoding="utf-8")
        lines.append(f"{sha((HERE / 'my_v1_4_to_patched.diff').read_bytes())}  my_v1_4_to_patched.diff")
    untouched = [TARGETS[t][1] for t in TARGETS if t not in texts]
    lines.append("no copy (no fix): " + ", ".join(untouched))
    (HERE / "build_fixes.out").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
