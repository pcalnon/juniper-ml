#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkG/g_rebuild_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A, fork G: rebuild each of round 33's 181 archived probes from its scratch source and check that the
archived file at 4963cb52 differs from "header + source" only by its recorded edits.

The chain round 33 ran (file times in tmp/phase16-round33/): archive -> CodeQL fixer -> G5 tool (15) -> hand edit
(a_reflogs). This script recomputes every link in memory and writes nothing but its report on stdout:

  E0 = shebang + archiver header + source body            (the archiver's own header() and write rule, imported)
  P  = the kept pre-fix copy (orch/pre_codeql/, orch/pre_codeql_o/)               must equal E0
  F  = the fixer's fix_file() on P, for the files its prescreen flags, else P     (fixer imported, never run)
  G  = the G5 tool's rewrite() on its kept before copy (g5_before/), which must equal F
  archived == G for the 15, == F for the rest; a_reflogs: g5_before_hand/ must equal F, and its diff to archived
  is printed for comparison with the recorded diff.

usage: g_rebuild_check.py <ref_4963 root> <tmp/phase16-round33 dir> <stage_tools dir>
"""
import ast
import difflib
import fnmatch
import importlib.util
import sys
from pathlib import Path

REF, R33, TOOLS = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
ADHOC = REF / "util" / "ad-hoc"
DATE, ROUND = "2026-11-09", 33


def load(name, fname):
    spec = importlib.util.spec_from_file_location(name, TOOLS / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


arch = load("arch", "2026-10-24_archive_phase16_lane_probes.py")
fx = load("fx", "2026-10-24_phase16_probes_codeql_fixes.py")
g5 = load("g5", "2026-10-24_phase16_home_path_literal_rewrite.py")


def lane_specs():
    """LANES and the exclude lists, read by ast from the archived driver (it runs a subprocess at import)."""
    src = (ADHOC / "2026-11-09_phase16_r33_o_r33_archive_lanes.py").read_text(encoding="utf-8")
    vals = {}
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ("LANES", "A_DIRS", "A_COPIES", "B_DIRS", "B_COPIES"):
            vals[node.targets[0].id] = ast.literal_eval(node.value)
    lanes = {}
    for spec in vals["LANES"]:
        name, d, label = spec.split("=", 2)
        lanes[name] = (R33 / d, label)
    ex = {"a": [f"{d}/*" for d in vals["A_DIRS"]] + vals["A_COPIES"], "b": [f"{d}/*" for d in vals["B_DIRS"]] + vals["B_COPIES"], "o": []}
    lanes["o"] = (R33 / "o", (R33 / "orch" / "r33_o_label.txt").read_text(encoding="utf-8").strip())
    return lanes, ex


def expected(text, lane, label, rel):
    body, shebang = text, ""
    if body.startswith("#!"):
        first, _, body = body.partition("\n")
        shebang = first + "\n"
    return shebang + arch.header(DATE, ROUND, lane, label, rel) + body


def listing(path):
    out = {}
    for ln in path.read_text(encoding="utf-8").splitlines():
        if ln.startswith(("ARCHIVE", "EXCLUDED", "COPY", "REFUSED")):
            kind = ln.split()[0]
            rest = ln[len("ARCHIVE          "):] if kind != "COPY" else ln[len("COPY (left out)  "):]
            lane, _, tail = rest.partition(": ")
            rel = tail.split(" -> ")[0]
            out[(lane, rel)] = (kind, tail.split(" -> ")[1] if " -> " in tail else None)
    return out


def main():
    lanes, ex = lane_specs()
    listed = listing(R33 / "r33_archive_run.txt")
    listed.update(listing(R33 / "o" / "r33_archive_run.txt"))
    plan, excluded, problems = [], [], []
    for lane, (root, label) in lanes.items():
        for f in sorted(root.rglob("*.py")):
            if "__pycache__" in f.parts:
                continue
            rel = f.relative_to(root).as_posix()
            if any(fnmatch.fnmatch(rel, g) for g in ex[lane]):
                excluded.append((lane, rel))
                if listed.get((lane, rel), ("?",))[0] != "EXCLUDED":
                    problems.append(f"LISTING: {lane}: {rel} excluded by the driver's globs but listed {listed.get((lane, rel))}")
                continue
            target = f"{DATE}_phase16_r{ROUND}_{lane}_{rel.replace('/', '_')}"
            plan.append((lane, label, rel, f, target))
            if listed.get((lane, rel)) != ("ARCHIVE", target):
                problems.append(f"LISTING: {lane}: {rel} to archive as {target} but listed {listed.get((lane, rel))}")
    for (lane, rel), (kind, _t) in listed.items():
        if kind == "ARCHIVE" and not any(p[0] == lane and p[2] == rel for p in plan):
            problems.append(f"LISTING: {lane}: {rel} listed ARCHIVE but not a source now")
    by_lane = {}
    for lane, *_ in plan:
        by_lane[lane] = by_lane.get(lane, 0) + 1
    print(f"sources: to archive {by_lane}, excluded {len(excluded)} (a {sum(1 for x in excluded if x[0] == 'a')}, b {sum(1 for x in excluded if x[0] == 'b')}); listing entries {len(listed)}")
    targets = [p[4] for p in plan]
    if len(set(targets)) != len(targets):
        problems.append("TARGET NAME COLLISION")
    archived_now = sorted(p.name for p in ADHOC.glob(f"{DATE}_phase16_r{ROUND}_*.py"))
    if archived_now != sorted(targets):
        problems.append(f"SET: archived {len(archived_now)} vs planned {len(targets)}: only archived {sorted(set(archived_now) - set(targets))[:5]}, only planned {sorted(set(targets) - set(archived_now))[:5]}")

    # link 1: header + source == kept pre-fix copy
    pre = {}
    l1_bad = 0
    for lane, label, rel, f, target in plan:
        e0 = expected(f.read_bytes().decode("utf-8", errors="replace"), lane, label, rel)
        kept = (R33 / "orch" / ("pre_codeql_o" if lane == "o" else "pre_codeql") / target)
        if not kept.is_file():
            problems.append(f"LINK1: no kept pre-fix copy for {target}")
            pre[target] = e0
            continue
        ptxt = kept.read_bytes().decode("utf-8")
        pre[target] = ptxt
        if ptxt != e0:
            l1_bad += 1
            d = list(difflib.unified_diff(e0.split("\n"), ptxt.split("\n"), "header+source", "pre-fix copy", lineterm="", n=0))
            problems.append(f"LINK1: {target}: pre-fix copy differs from header + source ({len(d)} diff lines): {d[2:8]}")
    print(f"link 1 (header + source == kept pre-fix copy): {len(plan) - l1_bad} of {len(plan)} equal")

    # link 2: the fixer, in memory, per lane group as it ran (lanes first, then lane o)
    fixed, n_alerts = {}, {}
    for group in (("a", "b"), ("o",)):
        files = [R33 / "orch" / ("pre_codeql_o" if g == "o" else "pre_codeql") / t for (g, _l, _r, _f, t) in plan if g in group]
        alerts = fx.prescreen(files)
        by_file = {}
        for a in alerts:
            by_file.setdefault(Path(a[0]).name, []).append(a)
        rules = {}
        for a in alerts:
            rules[a[2]] = rules.get(a[2], 0) + 1
        print(f"link 2 prescreen on pre-fix copies {group}: {len(alerts)} alert(s) in {len(by_file)} of {len(files)} file(s); by rule {rules}")
        for p in files:
            if p.name in by_file:
                fixed[p.name] = fx.fix_file(p, by_file[p.name])
                n_alerts[p.name] = len(by_file[p.name])
    g5_before = {p.name: p.read_bytes().decode("utf-8") for p in (R33 / "g5_before").glob("*.py")}
    hand_before = {p.name: p.read_bytes().decode("utf-8") for p in (R33 / "g5_before_hand").glob("*.py")}
    stats = {"plain": 0, "codeql": 0, "g5": 0, "codeql+g5": 0, "hand": 0, "codeql+hand": 0}
    bad = 0
    for lane, _label, rel, _f, target in plan:
        f_txt = fixed.get(target, pre[target])
        arch_txt = (ADHOC / target).read_bytes().decode("utf-8")
        kind = "codeql" if target in fixed else "plain"
        if target in g5_before:
            kind = "codeql+g5" if target in fixed else "g5"
            if g5_before[target] != f_txt:
                bad += 1
                problems.append(f"LINK2: {target}: g5_before copy != fixer output on the pre-fix copy")
            new, changes = g5.rewrite(g5_before[target])
            if new != arch_txt:
                bad += 1
                problems.append(f"LINK3: {target}: archived != G5 rewrite of its before copy")
            if g5.reverse(arch_txt) != g5_before[target]:
                bad += 1
                problems.append(f"LINK3: {target}: --reverse of archived != its before copy")
            print(f"   g5   {target}: {len(changes)} change(s) by the tool; reverse restores the before copy: {g5.reverse(arch_txt) == g5_before[target]}")
        elif target in hand_before:
            kind = "codeql+hand" if target in fixed else "hand"
            if hand_before[target] != f_txt:
                bad += 1
                problems.append(f"LINK2: {target}: g5_before_hand copy != fixer output on the pre-fix copy")
            d = list(difflib.unified_diff(hand_before[target].split("\n"), arch_txt.split("\n"), "before hand edit", "archived", lineterm="", n=0))
            print(f"   hand {target}: diff of its before copy with archived, {len(d)} lines:")
            for x in d:
                print("        " + x.replace("/home/" + "pcalnon", "<home>")[:200])
        else:
            if arch_txt != f_txt:
                bad += 1
                d = list(difflib.unified_diff(f_txt.split("\n"), arch_txt.split("\n"), "rebuilt", "archived", lineterm="", n=0))
                problems.append(f"LINK2: {target}: archived != rebuilt ({kind}); {len(d)} diff lines: {[x[:120] for x in d[2:8]]}")
        stats[kind] += 1
    print(f"classes: {stats}; files the fixer changed: {len(fixed)} with {sum(n_alerts.values())} alerts (lanes a,b: {sum(1 for t in fixed if '_r33_o_' not in t)} files, {sum(v for t, v in n_alerts.items() if '_r33_o_' not in t)} alerts; lane o: {sum(1 for t in fixed if '_r33_o_' in t)} files, {sum(v for t, v in n_alerts.items() if '_r33_o_' in t)} alerts)")
    print(f"links 2 and 3 mismatches: {bad}")
    extra_g5 = sorted(set(g5_before) - set(targets))
    extra_hand = sorted(set(hand_before) - set(targets))
    if extra_g5 or extra_hand:
        problems.append(f"kept before copies with no archived target: {extra_g5} {extra_hand}")
    print(f"PROBLEMS: {len(problems)}")
    for p in problems:
        print("  " + p[:900])
    with open(Path(__file__).resolve().parent / "g_excluded_sources.txt", "w", encoding="utf-8") as fh:
        for lane, rel in excluded:
            fh.write(f"{lane}: {rel}\n")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
