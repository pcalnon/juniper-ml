# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_fb_cite_check_9645.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's brief fork, rebuild on ``9645cbbc``: check the rebuilt briefs' line cites at ``9645cbbc``. Takes the first
build's cite list (``tmp/phase16-round35/orch/brief_build1/fb_cite_check.py``, its cites at ``57ab577a``), maps each
ledger and h1025 range by round 35's pre-launch pass's shifts (the ledger +6 from its old ``:17764`` and +128 from its
old ``:18182``; h1025 +1 from its old ``:402``; read from ``git diff -U0 57ab577a 9645cbbc``), drops the one cite of the
slip's old text, which that pass rewrote, adds the cites the rebuild adds, and checks each (file, first, last, phrase at
first, phrase in range) at ``9645cbbc``, printing OK or FAIL with the mapped range. Reads ``git show 9645cbbc:<path>``
only. Usage, from the worktree root:
    python3 -B tmp/phase16-round35/orch/fork_briefs/fb_cite_check_9645.py
"""

import subprocess  # nosec B404 - runs git show with fixed argv
from pathlib import Path

OLD = Path("tmp/phase16-round35/orch/brief_build1/fb_cite_check.py")
NS = {}
exec(compile(OLD.read_text(encoding="utf-8").split("\ndef main():")[0], str(OLD), "exec"), NS)  # nosec B102 - the first build's own cite list, a local file
F = dict(NS["F"])
F["r34brief"] = "reports/e2e-canopy-2026-09-02/drafts/lane16PR34_common_brief.md"
DROP = {("ledger", 17757, 17759)}


def shift(key, n):
    if key == "ledger":
        return n + 128 if n >= 18182 else n + 6 if n >= 17764 else n
    if key == "h1025":
        return n + 1 if n >= 402 else n
    return n


CITES = [(k, shift(k, a), shift(k, b), p, q, (a, b)) for k, a, b, p, q in NS["CITES"] if (k, a, b) not in DROP]
NEW = [
    ("ledger", 17757, 17769, "", "r34_ask_sweep{,_all_1107}_relaunch.txt"),
    ("ledger", 17759, 17765, "other arcs' matters, each answered; those runs' own outputs,", "lane16PR34_common_brief.md"),
    ("ledger", 18188, 18309, "- **Round 35's pre-launch pass (2026-11-15)**", "its lanes review this pass's freeze"),
    ("ledger", 18309, 18309, "", "its lanes review this pass's freeze"),
    ("ledger", 17896, 17896, "", "its lanes review this pass's freeze"),
    ("ledger", 18187, 18187, "", "requires round 35"),
    ("h1025", 386, 402, "", "5,419 on the"),
    ("h1025", 386, 402, "", "1,685,504 bytes on that tree (2,247,340"),
    ("h1025", 1007, 1012, "", "round 35's (its own record"),
    ("prbody", 70, 70, "", "round 35's pre-launch passes"),
    ("r34brief", 531, 537, "", "prints exactly what the pre-launch"),
]
CITES += [(k, a, b, p, q, None) for k, a, b, p, q in NEW]


def main():
    texts = {k: subprocess.run(["git", "show", f"9645cbbc:{v}"], capture_output=True, text=True, check=True).stdout.split("\n") for k, v in F.items()}
    bad = 0
    for key, a, b, first, inside, old in CITES:
        lines = texts[key]
        block = "\n".join(lines[a - 1 : b])
        ok_first = (not first) or lines[a - 1].lstrip().startswith(first.lstrip())
        ok_in = inside in block or inside in " ".join(ln.strip() for ln in lines[a - 1 : b])
        ok = ok_first and ok_in
        bad += not ok
        was = f" (was :{old[0]}-{old[1]})" if old and old != (a, b) else (" (new)" if old is None else "")
        print(f"{'OK  ' if ok else 'FAIL'} {key} :{a}-{b}{was} first={ok_first} inside={ok_in} | {lines[a - 1].strip()[:60]}")
    print(f"{len(CITES)} cites, {bad} failed")


if __name__ == "__main__":
    main()
