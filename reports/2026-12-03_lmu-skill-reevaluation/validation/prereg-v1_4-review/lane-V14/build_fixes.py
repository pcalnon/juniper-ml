#!/usr/bin/env python3
"""Lane V14: apply fixes.json to copies of its targets, prove each step, and report each copy's sha256.

Project: juniper-ml; Sub-Project: LMU skill-study reevaluation, lane V14 (fidelity review of v1.4's draft)
Author: Paul Calnon; Created: 2026-12-12; Status: review scratch; Retire when: RETAINED; Related: PREREG_V1_4_FIDELITY.md

Run from the checkout root. Reads the targets read-only and writes only under tmp/reeval-v1_4-review/:
patched_preregistration_phase1_v1_4.md (first), patched_plan_v0_10.md, patched_log_row.txt, patched_CHANGES.md and
patched_note_pin_edits.py, plus my_v1_3_to_patched.diff. Checks: every old occurs exactly once in its target as it
stands at its step and in no other target; no fix's old lies inside text an earlier fix inserted (OVERLAP); undoing
the fixes in reverse gives every target back byte for byte; the patched pre-registration's changed lines are at most
120 characters; the patched plan change list still applies to plan v0.9 (each old once); the patched
note_pin_edits.py compiles and its L2 and L3 edits each find their old text exactly once in the notes (with the
scripts' current sha256 standing in for the moved ones).
"""
import difflib
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path.cwd()
HERE = ROOT / "tmp" / "reeval-v1_4-review"
TARGETS = {
    "prereg": ("tmp/reeval/v1_4/preregistration_phase1_v1_4_DRAFT.md", "patched_preregistration_phase1_v1_4.md"),
    "plan": ("tmp/reeval/v1_4/plan_v0_10.md", "patched_plan_v0_10.md"),
    "log_row": ("tmp/reeval/v1_4/log_row.txt", "patched_log_row.txt"),
    "changes": ("tmp/reeval/v1_4/CHANGES.md", "patched_CHANGES.md"),
    "note_pin_edits": ("tmp/reeval/s8/note_pin_edits.py", "patched_note_pin_edits.py"),
    "edit_scripts": ("tmp/reeval/s8/edit_scripts.py", None),
    "version_mentions": ("tmp/reeval/v1_4/version_mentions.txt", None),
}
V13 = "reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md"
PLAN = "notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md"


def read(rel):
    with open(ROOT / rel, encoding="utf-8") as fh:
        return fh.read()


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def apply_all(fixes, originals):
    texts = dict(originals)
    inserted = {k: [] for k in texts}
    fails = 0
    for fx in fixes:
        tgt, old, new = fx["target"], fx["old"], fx["new"]
        n = texts[tgt].count(old)
        others = [k for k, t in originals.items() if k != tgt and old in t]
        start = texts[tgt].find(old)
        overlap = any(start < e and start + len(old) > s for s, e in inserted[tgt])
        status = "APPLIED" if n == 1 and not others and not overlap else "FAIL"
        if status == "FAIL":
            fails += 1
        print(f"  {fx['id']:<22} {tgt:<15} occurs {n}, in other targets {others or 0}, overlap {overlap}: {status}")
        if n != 1:
            continue
        delta = len(new) - len(old)
        inserted[tgt] = [(s + delta if s > start else s, e + delta if s > start else e) for s, e in inserted[tgt]]
        inserted[tgt].append((start, start + len(new)))
        texts[tgt] = texts[tgt][:start] + new + texts[tgt][start + len(old):]
    return texts, fails


def main():
    with open(HERE / "fixes.json", encoding="utf-8") as fh:
        fixes = json.load(fh)
    originals = {k: read(v[0]) for k, v in TARGETS.items()}
    print(f"fixes: {len(fixes)}")
    texts, fails = apply_all(fixes, originals)
    back = dict(texts)
    for fx in reversed(fixes):
        t = back[fx["target"]]
        i = t.find(fx["new"])
        back[fx["target"]] = t[:i] + fx["old"] + t[i + len(fx["new"]):]
    inversion = all(back[k] == originals[k] for k in originals)
    print(f"inversion gives every target back: {inversion}")
    if fails or not inversion:
        sys.exit("a fix failed: no copy written")
    for key, pair in TARGETS.items():
        if pair[1] is None:
            print(f"  {key}: no fix, no copy (unchanged {sha(originals[key])})")
    order = ["prereg", "plan", "log_row", "changes", "note_pin_edits"]
    for key in order:
        dst = TARGETS[key][1]
        with open(HERE / dst, "w", encoding="utf-8") as fh:
            fh.write(texts[key])
        print(f"{dst} sha256 {sha(texts[key])}")

    # The patched pre-registration against v1.3: changed lines' widths and the diff.
    v13 = read(V13).split("\n")
    pat = texts["prereg"].split("\n")
    diff = list(difflib.unified_diff(v13, pat, "preregistration_phase1.md (v1.3)", "patched_preregistration_phase1_v1_4.md", lineterm="", n=1))
    with open(HERE / "my_v1_3_to_patched.diff", "w", encoding="utf-8") as fh:
        fh.write("\n".join(diff) + "\n")
    added = [ln[1:] for ln in diff if ln.startswith("+") and not ln.startswith("+++")]
    body_long = [len(a) for a in added[3:] if len(a) > 120]
    print(f"patched v1.4: {len(pat)} lines; {len(added)} added lines; body lines over 120 characters: {body_long or 0}")

    # The patched plan change list still applies to plan v0.9.
    plan = read(PLAN)
    md = texts["plan"]
    parts = re.split(r"\n## (P0\d) -- [^\n]*\n", md)
    cur = plan
    for i in range(1, len(parts), 2):
        blocks = re.findall(r"```text\n(.*?)\n```", parts[i + 1], flags=re.S)
        n = cur.count(blocks[0])
        print(f"  patched plan list {parts[i]}: old occurs {n} in the plan as it stands")
        cur = cur.replace(blocks[0], blocks[1], 1)
    with open(HERE / "patched_plan_v0_10_APPLIED.md", "w", encoding="utf-8") as fh:
        fh.write(cur)
    long_plan = [len(x) for x in md.split("\n") if len(x) > 120 and not x.startswith(("Why:", "**", "  ")) and "`" not in x]
    print(f"patched_plan_v0_10_APPLIED.md sha256 {sha(cur)}; plan-list prose lines over 120 (outside Why/code): {long_plan or 0}")

    # The patched note-pin editor: compiles, and its L2/L3 olds each occur once in the notes.
    compile(texts["note_pin_edits"], "patched_note_pin_edits.py", "exec")
    spec = importlib.util.spec_from_file_location("v14_patched_note_pins", HERE / "patched_note_pin_edits.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    def stand_in(name):
        with open(mod.AD / name, "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest()

    mod.sha_of = stand_in
    for label, path, pairs in (("L2", mod.L2, mod.l2_edits(False)), ("L3", mod.L3, mod.l3_edits())):
        with open(path, encoding="utf-8") as fh:
            note = fh.read()
        for old, new in pairs:
            n = note.count(old)
            print(f"  patched note_pin_edits {label}: old occurs {n}: {old[:70]!r}")
            note = note.replace(old, new, 1)
        if label == "L2":
            for ln in note.split("\n"):
                if "v1.4 replaces v1.3 there" in ln or "before v1.4 (sha256" in ln:
                    k = ln.find("v1.3 replaces v1.2") if "v1.4 replaces v1.3 there" in ln else ln.find("before v1.1")
                    print(f"    L2 result: ...{ln[max(0, k - 160):k + 330]}...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
