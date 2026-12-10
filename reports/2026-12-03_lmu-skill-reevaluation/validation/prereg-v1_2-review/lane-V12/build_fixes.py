"""Lane V12: apply fixes.json, in order, to copies of its targets in this directory, and report each copy's sha256.

Each fix's old text must occur exactly once in its target as patched so far, or nothing is written. The originals are
read only. Copies: patched_preregistration_phase1_v1_2.md (first), patched_plan_v0_8.md, patched_log_row.txt,
patched_CHANGES.md (and patched_edit_scripts.py only if a fix targets it).
"""
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TARGETS = {
    "prereg": (ROOT / "tmp/reeval/v1_2/preregistration_phase1_v1_2_DRAFT.md", "patched_preregistration_phase1_v1_2.md"),
    "plan": (ROOT / "tmp/reeval/v1_2/plan_v0_8.md", "patched_plan_v0_8.md"),
    "log_row": (ROOT / "tmp/reeval/v1_2/log_row.txt", "patched_log_row.txt"),
    "edit_scripts": (ROOT / "tmp/reeval/s6/edit_scripts.py", "patched_edit_scripts.py"),
    "changes": (ROOT / "tmp/reeval/v1_2/CHANGES.md", "patched_CHANGES.md"),
}


def sha(data):
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def main():
    with open(HERE / "fixes.json", encoding="utf-8") as fh:
        fixes = json.load(fh)
    texts = {}
    for name, (path, _) in TARGETS.items():
        with open(path, encoding="utf-8") as fh:
            texts[name] = fh.read()
    originals = dict(texts)
    used = []
    for fix in fixes:
        name = fix["target"]
        if name not in TARGETS:
            sys.exit(f"{fix['id']}: unknown target {name}")
        count = texts[name].count(fix["old"])
        if count != 1:
            sys.exit(f"{fix['id']}: old occurs {count}x in {name}; nothing written")
        texts[name] = texts[name].replace(fix["old"], fix["new"], 1)
        if name not in used:
            used.append(name)
    order = ["prereg"] + [n for n in used if n != "prereg"]
    for name in order:
        _, copy_name = TARGETS[name]
        with open(HERE / copy_name, "w", encoding="utf-8") as fh:
            fh.write(texts[name])
        n_fixes = sum(1 for f in fixes if f["target"] == name)
        print(f"{copy_name} {sha(texts[name])} ({n_fixes} fixes; original {sha(originals[name])})")
    for name in TARGETS:
        if name not in used:
            print(f"{name}: no fix (original {sha(originals[name])})")


if __name__ == "__main__":
    main()
