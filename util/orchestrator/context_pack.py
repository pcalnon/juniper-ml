"""Build a task's context pack: the rules a local model must see, within a token budget.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-17
Status:      permanent utility (phase O2)
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md (§2.1, §5.2, §6.1 P1 and P2);
             tests/test_orchestrator.py

The AGENTS.md chain and the memory index run to about 23,000 tokens for a juniper-ml task (§2.1), so a local
model gets a compiled pack instead, in this order:

1. a role preamble: the model's tier and what it may not do;
2. every hazard section of the applicable AGENTS.md files, verbatim (HAZARDS below). Never summarized;
3. the conventions that apply (CONVENTIONS below);
4. the task: title, description, files in scope, its mechanical check, and excerpts of the files in scope;
5. the memory entries whose names and descriptions share the most words with the task, while the budget lasts.

Parts 1 to 4's text is required: if it does not fit the budget, or a hazard section cannot be found, the pack
fails and so does the dispatch. File excerpts and memory entries are trimmed to fit. A coverage check confirms
every hazard section appears whole in the finished pack.

Tokens are estimated at 3.5 bytes each, which overstates them for English prose (Ollama's own count for the
prompt is recorded with each attempt, so the ratio can be tuned). The pack is cached by the hash of every input.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path

BYTES_PER_TOKEN = 3.5
# Hashed into the cache key: a pack cached by an earlier version of this module's selection is not served after it
# changes. Bump it with any change to what build() or excerpt() select.
PACK_VERSION = 2

# (label, file relative to the Juniper directory, heading line that opens the section). A section runs to the
# next heading of the same or a higher level. The parent file applies to every repository.
HAZARDS: dict[str, list[tuple[str, str, str]]] = {
    "*": [("Juniper/AGENTS.md: Cross-Project Conventions", "AGENTS.md", "## Cross-Project Conventions")],
    "juniper-ml": [
        ("juniper-ml/AGENTS.md: Hazards", "juniper-ml/AGENTS.md", "## Hazards (resident — do not relocate)"),
        ("juniper-ml/AGENTS.md: Script placement", "juniper-ml/AGENTS.md", "### Script placement (mandatory)"),
        ("juniper-ml/AGENTS.md: Temporary files", "juniper-ml/AGENTS.md", "### Temporary files: `tmp/`, never `/tmp` (mandatory)"),  # tmp-path-literal: allow -- a heading searched for, not a path
    ],
}
CONVENTIONS: dict[str, list[tuple[str, str, str]]] = {
    "juniper-ml": [("juniper-ml/AGENTS.md: Conventions", "juniper-ml/AGENTS.md", "## Conventions")],
}

STOPWORDS = frozenset("about after also and are before but can does each file files for from has have into its make more must not one only that the their them then this those when where which while will with without".split())
EXCERPT_CONTEXT = 6
EXCERPT_HEAD = 12
WHOLE_FILE_BYTES = 6000
MEMORY_HEADER = "\n# Memory\n"
EXCERPT_HEADER = "\n# File excerpts (numbered lines; `...` marks omitted lines)\n"


class PackError(Exception):
    pass


def tokens(text: str) -> int:
    return math.ceil(len(text.encode("utf-8")) / BYTES_PER_TOKEN)


def section(text: str, heading: str) -> str | None:
    """The section that `heading` opens, up to the next heading of the same or a higher level; None if absent."""
    lines = text.splitlines(keepends=True)
    level = len(heading) - len(heading.lstrip("#"))
    for i, line in enumerate(lines):
        if line.rstrip("\n") == heading:
            end = next((j for j in range(i + 1, len(lines)) if re.match(rf"#{{1,{level}}} ", lines[j])), len(lines))
            return "".join(lines[i:end]).rstrip() + "\n"
    return None


def _sections(spec, juniper: Path, required: bool) -> list[tuple[str, str]]:
    found = []
    for label, rel, heading in spec:
        path = juniper / rel
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            if required:
                raise PackError(f"hazard source {path}: {exc}") from exc
            continue
        body = section(text, heading)
        if body is None:
            if required:
                raise PackError(f"hazard section missing: {heading!r} in {path}")
            continue
        found.append((label, body))
    return found


def words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z][a-z0-9_]{3,}", text.lower()) if w not in STOPWORDS}


def memory_entries(memory_dir: Path | None) -> list[dict]:
    """Every memory file with its frontmatter name and description; MEMORY.md (the index) is skipped."""
    entries = []
    if not memory_dir or not Path(memory_dir).is_dir():
        return entries
    for path in sorted(Path(memory_dir).glob("*.md")):
        if path.name == "MEMORY.md":
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        name = re.search(r"^name:\s*(.+)$", text, flags=re.M)
        desc = re.search(r"^description:\s*(.+)$", text, flags=re.M)
        entries.append({"file": path.name, "name": (name.group(1) if name else path.stem).strip().strip("\"'"), "description": (desc.group(1) if desc else "").strip().strip("\"'"), "text": text})
    return entries


def excerpt(text: str, keys: set[str], budget: int) -> str:
    """A file whole when small, else its head plus numbered windows around lines naming the task's key terms."""
    if len(text.encode("utf-8")) <= min(WHOLE_FILE_BYTES, budget * BYTES_PER_TOKEN):
        return text
    lines = text.splitlines()
    keep = set(range(min(EXCERPT_HEAD, len(lines))))
    # Identifiers (a `_`, `.` or digit in them, a call name `f(`, a quoted phrase, or quoted in backticks) say far
    # more than prose words, so a line naming one ranks above any line that only shares prose with the task. Dotted
    # names, call names and phrases are matched as substrings, because words() splits them.
    specific = {k for k in keys if re.search(r"[_.\d( ]", k)}
    rank = {i: (len(specific & words(line)) + sum(k in line.lower() for k in specific if "." in k or " " in k or k.endswith("(")), len(keys & words(line))) for i, line in enumerate(lines)}
    # When no line names an identifier (a phrase a line wrap splits), the prose matches are all there is to show.
    hits = [i for i in rank if rank[i][0]] or [i for i in rank if rank[i][1]]
    hits.sort(key=lambda i: (-rank[i][0], -rank[i][1], i))
    out = ""
    for i in hits:
        # Long lines (a REFERENCE.md entry runs to 900 bytes) make a wide window too big, so narrow it before
        # giving up on the hit.
        for context in (EXCERPT_CONTEXT, 2, 0):
            trial = keep | set(range(max(0, i - context), min(len(lines), i + context + 1)))
            candidate = _render(lines, trial)
            if tokens(candidate) <= budget:
                keep, out = trial, candidate
                break
    return out or _render(lines, keep)


def _render(lines: list[str], keep: set[int]) -> str:
    out, last = [], -1
    for i in sorted(keep):
        if i != last + 1:
            out.append("...")
        out.append(f"{i + 1}: {lines[i]}")
        last = i
    return "\n".join(out) + "\n"


def preamble(tier: str, model: str) -> str:
    return (
        f"You are a local model ({model}, orchestrator tier {tier}) attempting one task in a disposable sandbox of a Juniper repository.\n"
        "The rules below come from the project's AGENTS.md files and bind you. You may not push, merge, sign, release, run commands, "
        "or write memory files; you may propose a memory entry in a note. Change only the files the task names.\n"
    )


def build(task: dict, repo: str, juniper: Path, checkout: Path, budget: int, tier: str, model: str, memory_dir: Path | None = None, cache_dir: Path | None = None) -> dict:
    """Return {"text", "tokens", "budget", "key", "hazards", "memory", "excerpts", "cached"}; raise PackError."""
    hazards = _sections(HAZARDS["*"] + HAZARDS.get(repo, []), juniper, required=True)
    if repo not in HAZARDS:
        raise PackError(f"no hazard map for repository {repo!r}: add its AGENTS.md hazard sections to HAZARDS")
    conventions = _sections(CONVENTIONS.get(repo, []), juniper, required=False)
    files = list(task.get("files") or [])
    contents = {}
    for rel in files:
        path = Path(checkout) / rel
        contents[rel] = path.read_text(encoding="utf-8", errors="replace") if path.is_file() else None
    memories = memory_entries(memory_dir)

    key_src = json.dumps({"pack_version": PACK_VERSION, "task": task, "repo": repo, "budget": budget, "tier": tier, "model": model, "hazards": hazards, "conventions": conventions, "files": contents, "memory": [(m["file"], hashlib.sha256(m["text"].encode()).hexdigest()) for m in memories]}, sort_keys=True)
    key = hashlib.sha256(key_src.encode()).hexdigest()[:20]
    cache = Path(cache_dir) / f"{key}.json" if cache_dir else None
    if cache and cache.is_file():
        return {**json.loads(cache.read_text(encoding="utf-8")), "cached": True}

    head = preamble(tier, model) + "\n# Rules (verbatim)\n\n" + "\n".join(body for _, body in hazards)
    if conventions:
        head += "\n# Conventions\n\n" + "\n".join(body for _, body in conventions)
    task_text = f"\n# Task\n\n## {task.get('title', '')}\n\n{task.get('description') or ''}\n\nFiles in scope: {', '.join(files) or '(none named)'}\n"
    if task.get("check"):
        task_text += f"Mechanical check run on your change: `{task['check']}`\n"
    # The two part headers, and a token of rounding slack per block, are reserved up front.
    required = tokens(head + task_text + MEMORY_HEADER + EXCERPT_HEADER) + 2 * (len(files) + len(memories) // 50 + 8)
    if required > budget:
        raise PackError(f"the rules and the task alone need about {required} tokens, over the budget of {budget}")

    prose = f"{task.get('title', '')} {task.get('description') or ''}"
    keys = words(prose) | {t.lower() for t in re.findall(r"`([^`\s]+)`", prose)} | {t.lower() for t in re.findall(r"\b[\w-]+\.(?:bash|py|ya?ml|toml|json|sh)\b", prose)}
    # "Add a curate() call": the lines to copy are the calls, `curate(`. Without this a call name is a prose word,
    # and no line naming only it is excerpted while the task names any identifier (attempts 45 to 49 and 68 to 72, §9.6).
    keys |= {f"{t.lower()}(" for t in re.findall(r"\b([A-Za-z_]\w*)\(\)", prose)}
    # "the sentence "Later moves are not reflected."": a quoted phrase is the text to change, so the line holding it
    # must be shown. Matched whole, as a substring; one that a line wrap splits matches neither line (attempt 39).
    keys |= {p.lower() for p in re.findall(r'"([^"\n]+)"', prose) if " " in p.strip() and len(p.strip()) >= 8}
    keys -= {w for f in files for w in words(f)}  # a file's own path says nothing about where in it to look
    left = budget - required
    excerpt_text, excerpt_files = "", []
    share = (left * 3 // 4) // max(1, len(files))
    for rel in files:
        text = contents[rel]
        body = "(new file: does not exist yet)\n" if text is None else excerpt(text, keys, max(0, share - 30))
        block = f"\n## {rel}\n\n```\n{body}```\n"
        if tokens(block) > left:
            raise PackError(f"no room for an excerpt of {rel}")
        excerpt_text += block
        left -= tokens(block)
        excerpt_files.append(rel)

    scored = sorted(((len(keys & words(f"{m['name']} {m['description']}")), m) for m in memories), key=lambda sm: (-sm[0], sm[1]["file"]))
    memory_text, used = "", []
    for score_, m in scored:
        if score_ == 0:
            break
        block = f"\n## memory: {m['file']}\n\n{m['text'].rstrip()}\n"
        if tokens(block) <= left:
            memory_text += block
            left -= tokens(block)
            used.append(m["file"])

    text = head + (MEMORY_HEADER + memory_text if memory_text else "") + task_text + (EXCERPT_HEADER + excerpt_text if excerpt_text else "")
    missing = [label for label, body in hazards if body not in text]
    if missing or tokens(text) > budget:
        raise PackError(f"coverage check failed: missing {missing}, {tokens(text)} of {budget} tokens")
    pack = {"text": text, "tokens": tokens(text), "budget": budget, "key": key, "hazards": [label for label, _ in hazards], "memory": used, "excerpts": excerpt_files, "cached": False}
    if cache:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(pack), encoding="utf-8")
    return pack
