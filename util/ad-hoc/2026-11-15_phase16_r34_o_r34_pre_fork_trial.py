# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_pre_fork_trial.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34, pre-launch pass (the orchestrator's fork): try the fork's draft sources without touching a tracked file.

Fills every ``@@NAME@@`` of the drafts in ``tmp/phase16-round34/orch/fork_pre/`` from a trial values file, builds the
spec with ``r34_spec_build.py`` (the round's builder, unmoved), wraps the record by round 19's ``r19_wrap_items.py``
and the docstring by ``r34_wrap_q.py``, and applies the built ``EXACT`` blocks to COPIES of the four files, in
memory, each old text having to occur exactly once at its turn, as round 15's generated passes require; a block's
``{{+ R34_PRE_RECORD}}`` line appends the wrapped record. It runs neither round 15's generator nor a pass. Usage, from
the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_pre_fork_trial.py <values.json> [extra source ...]
An extra source (a path) is appended to the three sources, for a block set kept apart from them. Writes, under
``tmp/phase16-round34/orch/fork_pre/trial/``: the filled sources, ``spec_src.txt``, ``spec.txt``,
``record_wrapped.txt``, ``doc_wrapped.txt``, ``applied/<file name>`` and ``line_map_<CONST>.txt`` (for each block, its
old first and last line in the unchanged file, its new line count and the shift of every later line). Prints the
builder's lines, each file's block count, widest new line and new lines over its width, and the placeholders used.
"""

import json
import subprocess  # nosec B404 - runs repository scripts with fixed argv
import sys
from pathlib import Path

O = Path("tmp/phase16-round34/o")
FP = Path("tmp/phase16-round34/orch/fork_pre")
TRIAL = FP / "trial"
WRAP_ITEMS = Path("tmp/phase16-round19/o/r19_wrap_items.py")
D = "prompts/thread-handoff_automated-prompts"
FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "H_PARENT": f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
}
WIDTH = {"LEDGER": 119, "H_1025": 119, "PR_DRAFT": 512, "H_PARENT": 137}
SOURCES = ["pre_src_h1025.txt", "pre_src_ledger.txt", "pre_src_rest.txt"]
RECORD_CONST = "R34_PRE_RECORD"


def run(*argv, out=None):
    r = subprocess.run([sys.executable, "-B", *map(str, argv)], check=False, capture_output=True, text=True)  # nosec B603 - fixed argv, no shell
    if r.returncode:
        print(r.stdout)
        sys.exit(f"exit {r.returncode} from {argv[0]}: {r.stderr.strip()}")
    if out:
        Path(out).write_text(r.stdout, encoding="utf-8")
        return r.stderr.strip()
    return (r.stdout + r.stderr).strip()


def placeholders(text):
    return sorted(set(tok for tok in text.split("@@")[1::2] if tok and tok.replace("_", "").isalnum() and tok.isupper() and f"@@{tok}@@" in text))


def parse_spec(path):
    blocks, cur, mode = [], None, None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ EXACT "):
            head, _, comment = line[3:].partition(" | ")
            cur = {"const": head.split()[1], "comment": comment, "old": [], "new": [], "tail": None}
            blocks.append(cur)
            mode = None
        elif cur is not None and line == "<<<" and mode is None:
            mode = "old"
        elif cur is not None and line == ">>>" and mode == "old":
            mode = "new"
        elif cur is not None and mode == "new" and line.startswith("{{+ ") and line.endswith("}}"):
            cur["tail"] = line[4:-2]
        elif cur is not None and mode in ("old", "new"):
            cur[mode].append(line)
    for blk in blocks:
        while blk["new"] and blk["new"][-1] == "" and blk is blocks[-1]:
            blk["new"].pop()
    return blocks


def main():
    values = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    # The two figures the orchestrator's gate script measures and its builder adds; stand-ins here, for the trial only.
    values = dict(values, PRPATHS="2,197", LINKFILES="1,000")
    extra = sys.argv[2:]
    TRIAL.mkdir(parents=True, exist_ok=True)
    (TRIAL / "applied").mkdir(exist_ok=True)
    used = set()

    def fill(name, text):
        for key, val in values.items():
            if f"@@{key}@@" in text:
                used.add(key)
                text = text.replace(f"@@{key}@@", val)
        left = placeholders(text)
        if left:
            sys.exit(f"{name}: unfilled placeholders: {left}")
        return text

    spec_src = ""
    for name in SOURCES + extra:
        path = Path(name) if "/" in name else FP / name
        if not path.exists():
            print(f"(no {path}: skipped)")
            continue
        text = fill(path.name, path.read_text(encoding="utf-8"))
        (TRIAL / f"{path.stem}_filled.txt").write_text(text, encoding="utf-8")
        spec_src += text if text.endswith("\n") else text + "\n"
    (TRIAL / "spec_src.txt").write_text(spec_src, encoding="utf-8")
    print(run(O / "r34_spec_build.py", TRIAL / "spec_src.txt", TRIAL / "spec.txt", *[f"{c}={p}" for c, p in FILES.items()]))

    record = None
    parts = [FP / f"pre_record_part{n}.txt" for n in (1, 2)]
    if all(p.exists() for p in parts):
        tmpl = fill("record", "".join(p.read_text(encoding="utf-8") for p in parts))
        (TRIAL / "record_src_filled.txt").write_text(tmpl, encoding="utf-8")
        print("record:", run(WRAP_ITEMS, TRIAL / "record_src_filled.txt", 118, TRIAL / "record_wrapped.txt"))
        record = (TRIAL / "record_wrapped.txt").read_text(encoding="utf-8").rstrip("\n")
    else:
        print("(no record parts: a block's record constant is applied as one marker line)")
    doc = FP / "pre_doc_src.txt"
    if doc.exists():
        (TRIAL / "doc_src_filled.txt").write_text(fill("doc", doc.read_text(encoding="utf-8")), encoding="utf-8")
        print("docstring:", run(O / "r34_wrap_q.py", "--paras", TRIAL / "doc_src_filled.txt", 118, out=TRIAL / "doc_wrapped.txt"))

    texts = {c: Path(p).read_text(encoding="utf-8") for c, p in FILES.items()}
    orig = dict(texts)
    maps = {c: [] for c in FILES}
    stats = {c: [0, 0, []] for c in FILES}
    for n, blk in enumerate(parse_spec(TRIAL / "spec.txt"), 1):
        c = blk["const"]
        old, new = "\n".join(blk["old"]), "\n".join(blk["new"])
        if blk["tail"]:
            if blk["tail"] != RECORD_CONST:
                sys.exit(f"block {n}: unknown constant {blk['tail']}")
            new += "\n" + (record if record is not None else f"<<{RECORD_CONST}>>")
        if orig[c].count(old) != 1 or texts[c].count(old) != 1:
            sys.exit(f"block {n} ({c}): old text occurs {orig[c].count(old)} times before the pass and {texts[c].count(old)} at its turn: {blk['old'][0][:70]!r}")
        first = orig[c][: orig[c].index(old)].count("\n") + 1
        maps[c].append((first, first + len(blk["old"]) - 1, new.count("\n") + 1, blk["comment"]))
        texts[c] = texts[c].replace(old, new, 1)
        stats[c][0] += 1
        for ln in new.split("\n"):
            stats[c][1] = max(stats[c][1], len(ln))
            if len(ln) > WIDTH[c]:
                stats[c][2].append(len(ln))
    for c, p in FILES.items():
        (TRIAL / "applied" / Path(p).name).write_text(texts[c], encoding="utf-8")
        shift, rows = 0, []
        for first, last, n_new, comment in sorted(maps[c]):
            shift += n_new - (last - first + 1)
            rows.append(f"{first}\t{last}\t{n_new}\t{shift:+d}\t{comment[:100]}")
        (TRIAL / f"line_map_{c}.txt").write_text("old_first\told_last\tnew_lines\tshift_after\tcomment\n" + "\n".join(rows) + "\n", encoding="utf-8")
        was, now = orig[c].count("\n"), texts[c].count("\n")
        print(f"{c}: {stats[c][0]} blocks; lines {was} -> {now}; widest new line {stats[c][1]}; new lines over {WIDTH[c]}: {stats[c][2]}")
    print(f"placeholders used: {sorted(used)}; given but unused: {sorted(set(values) - used)}")


if __name__ == "__main__":
    main()
