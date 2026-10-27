#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11A (replay and re-derivation of round 10's pass, records, probes and docstring change) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p11_rebuild_r10.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R11A probe 11: round 10's 21 archived probes compile, the prescreen is silent on them and on rounds 1 to
9's archived probes, and each rebuilds from its lane source under the archiver's header, with only the CodeQL fixer's
edits and, for lane b's p09, the hand edit its header line describes.

Inputs: ``tars/scope_6a098df8.tar`` (the freeze's util/), round 10's lane sources (read-only) and ``tools/`` (copies of
the freeze's archiver, fixer and prescreen under their own names, so that their ``__file__``-derived names and the
fixer's prescreen path resolve). Writes only under this lane's ``arch_p16/`` and ``rebuild_r10/``.
"""

import difflib
import re
import subprocess
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE / "tools"
R10 = HERE.parent.parent / "phase16-round10"
LANES = {"a": R10 / "lane16PR10A", "b": R10 / "lane16PR10B"}
ARCH = HERE / "arch_p16"
REB = HERE / "rebuild_r10"
NAME = re.compile(r"^util/ad-hoc/(2026-10-2\d)_phase16_r(\d+)_([a-z])_(.+\.py)$")


def load_ns(fname):
    p = TOOLS / fname
    ns = {"__name__": "x", "__file__": str(p)}
    exec(compile(p.read_text(encoding="utf-8"), str(p), "exec"), ns)
    return ns


def prescreen(files):
    r = subprocess.run([sys.executable, "-B", str(TOOLS / "2026-10-05_codeql_python_prescreen.py"), *map(str, files)], capture_output=True, text=True, check=False)
    return r.stdout.strip().splitlines(), r.returncode


def main():
    ARCH.mkdir(exist_ok=True)
    REB.mkdir(exist_ok=True)
    per_round = {}
    with tarfile.open(HERE / "tars" / "scope_6a098df8.tar") as tf:
        for m in tf.getmembers():
            g = NAME.match(m.name)
            if m.isfile() and g:
                data = tf.extractfile(m).read()
                out = ARCH / m.name.rsplit("/", 1)[-1]
                out.write_bytes(data)
                per_round.setdefault(int(g.group(2)), []).append(out)
    print("archived Phase 16 probes per round:", {k: len(v) for k, v in sorted(per_round.items())})
    r1_9 = [p for k, v in per_round.items() if k <= 9 for p in v]
    r10 = sorted(per_round.get(10, []))
    print(f"rounds 1-9: {len(r1_9)} files; round 10: {len(r10)} files")
    bad = []
    for p in r1_9 + r10:
        try:
            compile(p.read_text(encoding="utf-8"), str(p), "exec")
        except SyntaxError as exc:
            bad.append((p.name, str(exc)))
    print("compile failures:", bad)
    out, rc = prescreen(r10)
    print("prescreen round 10:", out[-1] if out else out, "rc", rc)
    for ln in out[:-1]:
        print("   ", ln)
    out, rc = prescreen(sorted(r1_9))
    print("prescreen rounds 1-9:", out[-1] if out else out, "rc", rc)
    for ln in out[:-1]:
        print("   ", ln)

    arch_ns = load_ns("2026-10-24_archive_phase16_lane_probes.py")
    fix_ns = load_ns("2026-10-24_phase16_probes_codeql_fixes.py")
    header = arch_ns["header"]
    rebuilt = {}
    for p in r10:
        text = p.read_text(encoding="utf-8")
        lines = text.split("\n")
        i0 = 1 if lines[0].startswith("#!") else 0
        h1 = re.match(r"^# Archived (\S+): Phase 16 review, round (\d+), (.+) \(lane '([ab])'\)\.$", lines[i0])
        h2 = re.match(r"^# Its own probe, copied from the lane's scratch path '(.+)'; content unchanged below this header\.$", lines[i0 + 1])
        date, rnd, label, lane = h1.groups()
        rel = h2.group(1)
        src = LANES[lane] / rel
        body = src.read_text(encoding="utf-8")
        shebang = ""
        if body.startswith("#!"):
            first, _, body = body.partition("\n")
            shebang = first + "\n"
        pure = shebang + header(date, int(rnd), lane, label, rel) + body
        q = REB / p.name
        q.write_text(pure, encoding="utf-8")
        rebuilt[p] = (q, pure, src)
    # The fixer's alerts on the pure rebuilds, then its edits.
    out, _rc = prescreen([q for q, _t, _s in rebuilt.values()])
    alerts = {}
    for ln in out:
        m = fix_ns["ALERT"].match(ln)
        if m:
            alerts.setdefault(Path(m["file"]).resolve(), []).append((m["file"], int(m["line"]), m["rule"], m["msg"]))
    print(f"\nprescreen on the pure rebuilds: {out[-1] if out else out}")
    by_rule = {}
    for al in alerts.values():
        for a in al:
            by_rule[a[2]] = by_rule.get(a[2], 0) + 1
    print("   by rule:", by_rule, "files:", len(alerts))
    n_equal = n_fixed = 0
    for p, (q, pure, src) in rebuilt.items():
        arch = p.read_text(encoding="utf-8")
        if pure == arch:
            n_equal += 1
            print(f"EQUAL-PURE   {p.name}")
            continue
        al = alerts.get(q.resolve(), [])
        handled = [a for a in al if a[2] in ("open-not-closed", "unused-import", "unused-global", "unused-local")]
        other = [a for a in al if a not in handled]
        try:
            fixed = fix_ns["fix_file"](q, handled) if handled else pure
        except ValueError as exc:
            fixed = None
            print(f"FIXER-REFUSED {p.name}: {exc}")
        if fixed == arch:
            n_fixed += 1
            print(f"EQUAL-FIXED  {p.name}  ({', '.join(a[2] for a in handled)})")
            continue
        print(f"DIFFERS      {p.name}  handled={[(a[1], a[2]) for a in handled]} other={[(a[1], a[2]) for a in other]}")
        base = fixed if fixed is not None else pure
        for d in difflib.unified_diff(base.split("\n"), arch.split("\n"), "rebuilt+fixer", "archived", n=0, lineterm=""):
            print("      " + d[:230])
    print(f"\nround 10: {len(rebuilt)} rebuilt; {n_equal} equal to the pure archive form, {n_fixed} equal after the fixer, {len(rebuilt) - n_equal - n_fixed} otherwise")
    return 0


if __name__ == "__main__":
    sys.exit(main())
