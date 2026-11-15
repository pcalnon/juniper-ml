# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_rd_text_trials.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's drafting fork: trial-fill and trial-wrap the drafts the spec builder does not build, as the round's
build tool and banner tool would, writing only under ``fork_rd/``: the record (``orch/r35_record_part{1,2}.txt``
joined) and the archive section (``orch/r35_archive_src_tmpl.txt``) filled with one values file's figures and stand-in
builder figures, then wrapped at 118 by round 19's ``r19_wrap_items.py``; the pass's docstring
(``orch/template_doc_src.txt``) wrapped at 118 by ``o/r35_wrap_q.py --paras``; and the two banner sources wrapped
at 117 by round 34's ``r34_banners.py``'s own ``wrap()`` (its code round 35's tool's, its builder round 34's). For
each output it prints its lines, its widest line, any line over its width, any ``@@`` left, and, for the texts that go
into the pass's Python strings, any backslash or triple quote. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_rd/rd_text_trials.py <values.json> <tag>
"""

import importlib.util
import json
import re
import subprocess  # nosec B404 - runs the round's wrap tools with fixed argv
import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round35/orch")
D = ORCH / "fork_rd"
BUILDER_STANDINS = {"PRPATHS": "9,999", "LINKFILES": "9,999", "ONUM": "999", "OEXCL": "0"}
PLACEHOLDER = re.compile(r"@@([A-Z][A-Z0-9_]*)@@")


def fill(text, values, name):
    for key, val in values.items():
        text = text.replace(f"@@{key}@@", val)
    left = sorted(set(PLACEHOLDER.findall(text)))
    if left:
        sys.exit(f"{name}: unfilled {left}")
    return text


def report(name, path, width, pystring):
    lines = path.read_text(encoding="utf-8").splitlines()
    over = [(n, len(ln)) for n, ln in enumerate(lines, 1) if len(ln) > width]
    bad = [n for n, ln in enumerate(lines, 1) if pystring and ("\\" in ln or '"""' in ln)]
    print(f"{name}: {len(lines)} lines, widest {max(map(len, lines))}, over {width}: {over or 'none'}, '@@' left: {sum('@@' in ln for ln in lines)}" + (f", backslash or triple quote at {bad or 'none'}" if pystring else ""))


def main():
    values = dict(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), **BUILDER_STANDINS)
    tag = sys.argv[2]
    record = "".join((ORCH / f"r35_record_part{n}.txt").read_text(encoding="utf-8") for n in (1, 2))
    for name, text in (("record", record), ("archive", (ORCH / "r35_archive_src_tmpl.txt").read_text(encoding="utf-8"))):
        filled = D / f"rd_{name}_{tag}_filled.txt"
        filled.write_text(fill(text, values, name), encoding="utf-8")
        out = D / f"rd_{name}_{tag}_wrapped.txt"
        r = subprocess.run([sys.executable, "-B", "tmp/phase16-round19/o/r19_wrap_items.py", str(filled), "118", str(out)], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
        print(f"{name}: wrap exit {r.returncode} {r.stdout.strip()[:200]} {r.stderr.strip()[:200]}")
        report(name, out, 118, True)
    doc = D / f"rd_doc_{tag}_filled.txt"
    doc.write_text(fill((ORCH / "template_doc_src.txt").read_text(encoding="utf-8"), values, "doc"), encoding="utf-8")
    r = subprocess.run([sys.executable, "-B", "tmp/phase16-round35/o/r35_wrap_q.py", "--paras", str(doc), "118"], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    (D / f"rd_doc_{tag}_wrapped.txt").write_text(r.stdout, encoding="utf-8")
    print(f"doc: wrap exit {r.returncode} {r.stderr.strip()[:200]}")
    report("doc", D / f"rd_doc_{tag}_wrapped.txt", 118, False)
    spec = importlib.util.spec_from_file_location("b34banners", Path("tmp/phase16-round34/o/r34_banners.py"))
    banners = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(banners)
    for key in ("h1115f", "h1115r"):
        text = fill((ORCH / f"banner_{key}_src.txt").read_text(encoding="utf-8").strip(), values, key)
        width, lines = banners.wrap(text)
        out = D / f"rd_banner_{key}_{tag}_q.txt"
        out.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"{key}: wrapped at {width}")
        report(key, out, 119, False)


if __name__ == "__main__":
    main()
