#!/usr/bin/env python3
"""
Inventory, then convert, British spellings in juniper-ml's tracked Markdown documents, by context.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-11-28
Status: ad-hoc — migration (`scan` is read-only; `apply` rewrites only the in-scope files it lists)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: juniper-ml#2692 (the three-document conversion this sweep extends to the whole repository)

The Overtoad's rulings for this sweep (2026-11-29, answering the request of 2026-11-28):
  * scope: every document written in this repository EXCEPT notes/releases/ (published release notes, which the
    Release-Train Archive Guard protects and which mirror the GitHub Release text) and papers/ (third-party copies);
  * "cancelled": converted in prose, kept wherever it is a literal value (GitHub Actions' status is "cancelled");
  * headings: converted, and every link to a moved anchor rewritten in the same change;
  * delivery: several PRs by area, each regenerated from current main just before upload.

Scope is chosen explicitly, as the Overtoad's 2026-10-26 ruling on counting scripts requires: the files are the
TRACKED Markdown files that `git ls-files` lists, so the gitignored tmp/ directory is excluded by construction, and
any path under tmp/ is refused by name as well. Tracked SYMLINKS are skipped (CLAUDE.md is a link to AGENTS.md, and
nine notes/legacy/ links dangle), so no text is counted twice and no link target is rewritten through a link.
Untracked files and sibling worktrees are never read or written.

The British-to-American word list is codespell's `en-GB_to_en-US` dictionary, read at run time from an installed
codespell (`--gb-dict`), plus EXTRA_WORDS: the forms that dictionary lacks and this repository uses, each one read in
context on 2026-11-28. Words are matched whole and case-insensitively, splitting on every non-letter, so
"re-synchronised" yields "synchronised" (codespell itself reads the hyphenated compound as one unknown word).
Replacements keep the original's case (behaviour/Behaviour/BEHAVIOUR -> behavior/Behavior/BEHAVIOR).

Every hit is classified by where it sits, because a blind substitution corrupts code, links and quotations:

  fence, frontmatter, code, url, html, identifier  -- EXCLUDED: never converted (code blocks and spans, link targets,
                                                      tags, YAML front matter, paths and identifiers)
  quoted                                            -- inside "..." on the line: converted unless it is a literal or
                                                      a verbatim quotation (decided per hit; see --decisions)
  heading                                           -- converted; its anchor moves, so links to it are rewritten
  word-review                                       -- a REVIEW_WORDS word: converted only by its rule
  prose                                             -- converted

Usage:
    python3 util/ad-hoc/2026-11-28_british_spelling_sweep.py scan  --gb-dict PATH --out DIR [--include P ...]
                                                                    [--sibling-root DIR ...]
    python3 util/ad-hoc/2026-11-28_british_spelling_sweep.py apply --gb-dict PATH --out DIR --include P [...]
                                                                    [--decisions TSV] [--dry-run]

`--include` takes path prefixes (`docs/`, `notes/`, `README.md`); a file is in scope when its path equals or starts
with one, and never when it is under ALWAYS_EXCLUDED. `apply` writes DIR/changes.tsv (every conversion),
DIR/review.tsv (every quoted and word-review hit with the decision taken and why), DIR/anchors.tsv (moved anchors and
the links rewritten), and DIR/manifest.tsv (sha256 of each changed file before and after). A --decisions TSV
(columns: path, line_key, word, occurrence, decision, reason; decision `convert` or `keep`) overrides the rule-based
decision for one hit. line_key hashes the line with every mapped word in its American form, and occurrence counts
both spellings, so a decision survives the line moving AND the sweep converting its other words (see decision_key);
scan's hits.tsv prints both for every hit. The decisions this sweep took are kept in
util/ad-hoc/2026-11-28_british_spelling_sweep_decisions.tsv. `verify` proves the working tree's diff against a base
holds nothing but mapped respellings.
Exit 0 on success; 1 when `apply` finds a link to a moved anchor in a file outside the scope (left unrewritten) or a
--decisions row that matches no hit (a stale keep would otherwise fall back to converting), or when `verify` finds an
unexplained change; 2 on a usage error.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

# Never converted, whatever --include says (the Overtoad's scope ruling of 2026-11-29).
ALWAYS_EXCLUDED = ("notes/releases/", "papers/")

# Forms the codespell en-GB_to_en-US dictionary does not carry and this repository uses (2026-11-28, codespell 2.4.1).
EXTRA_WORDS = {
    "programme": "program", "programmes": "programs", "whilst": "while", "learnt": "learned", "spelt": "spelled",
    "travelling": "traveling", "travelled": "traveled", "traveller": "traveler", "travellers": "travelers",
    "amongst": "among", "ageing": "aging", "orientated": "oriented",
    "synchronises": "synchronizes", "synchronising": "synchronizing", "synchronisation": "synchronization",
    "desynchronised": "desynchronized", "resynchronise": "resynchronize", "resynchronised": "resynchronized",
    "materialise": "materialize", "materialised": "materialized", "materialises": "materializes",
    "materialising": "materializing", "materialisation": "materialization",
    "mislabelled": "mislabeled", "mislabelling": "mislabeling", "unlabelled": "unlabeled",
    "relabelled": "relabeled", "relabelling": "relabeling", "unmodelled": "unmodeled",
    "equalled": "equaled", "tunnelling": "tunneling", "funnelled": "funneled", "portalled": "portaled",
    "uncancelled": "uncanceled",
    "unregularised": "unregularized", "normaliser": "normalizer", "unnormalised": "unnormalized",
    "memoise": "memoize", "memoised": "memoized", "memoisation": "memoization", "unmemoised": "unmemoized",
    "scrutinise": "scrutinize", "parenthesised": "parenthesized",
    "recolour": "recolor", "recolours": "recolors", "colourised": "colorized", "colourisation": "colorization",
    "canonicalise": "canonicalize", "canonicalised": "canonicalized", "canonicalises": "canonicalizes",
    "canonicalisation": "canonicalization",
    "quantisation": "quantization", "containerised": "containerized", "unstandardised": "unstandardized",
    "standardiser": "standardizer", "desensitises": "desensitizes", "desensitisation": "desensitization",
    "parametrised": "parametrized", "parametrises": "parametrizes", "parametrisation": "parametrization",
    "localiser": "localizer", "mischaracterised": "mischaracterized",
    "destabilised": "destabilized", "destabilising": "destabilizing", "stabilising": "stabilizing",
    "uncentralised": "uncentralized", "serialiser": "serializer", "deprioritised": "deprioritized",
    "operationalisation": "operationalization", "operationalised": "operationalized",
    "operationalising": "operationalizing", "operationalises": "operationalizes",
    "summarisation": "summarization", "summariser": "summarizer",
    "harbour": "harbor", "theorising": "theorizing", "theorised": "theorized", "popularised": "popularized",
    "pluralisation": "pluralization", "alphabetise": "alphabetize", "internalised": "internalized",
    "internalising": "internalizing", "categorisation": "categorization", "miscategorisation": "miscategorization",
    "rationalisations": "rationalizations", "disfavouring": "disfavoring", "anthropomorphised": "anthropomorphized",
    "featurised": "featurized", "initialiser": "initializer", "discretisation": "discretization",
    "tokenises": "tokenizes", "tokenised": "tokenized", "productisation": "productization",
    "unpenalised": "unpenalized", "overgeneralise": "overgeneralize", "overgeneralisation": "overgeneralization",
    "neutralised": "neutralized", "itemised": "itemized",
    # Found by the first area's independent review (2026-11-29): -isable forms and the British noun "dependant".
    "serialisable": "serializable", "unserialisable": "unserializable", "deserialisable": "deserializable",
    "dependant": "dependent", "dependants": "dependents",
}

# Words converted only by a rule (see review_decision); a hit with no rule is kept and listed.
REVIEW_WORDS = {
    "dialogue": "American English uses both dialogue (conversation) and dialog (a UI box)",
    "dialogues": "American English uses both dialogue (conversation) and dialog (a UI box)",
    "cancelled": "GitHub Actions reports the literal status value 'cancelled'",
    "cancelling": "GitHub Actions reports the literal status value 'cancelled'",
    "uncancelled": "GitHub Actions reports the literal status value 'cancelled'",
    "canceller": "GitHub Actions reports the literal status value 'cancelled'",
    "analogue": "American English also uses analogue for an analogous thing",
    "analogues": "American English also uses analogue for an analogous thing",
    "storey": "story is ambiguous in American English",
    "storeys": "story is ambiguous in American English",
    "analyses": "the plural noun is American too; only the verb (it analyses) becomes analyzes",
}
REVIEW_MAPPING = {"analyses": "analyzes", "canceller": "canceler"}
CANCEL_WORDS = {"cancelled", "cancelling", "uncancelled", "canceller"}

EXCLUDED = ("fence", "frontmatter", "code", "url", "html", "identifier")
REVIEW = ("quoted", "heading", "word-review")

FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s")
CODE_SPAN_RE = re.compile(r"(`+)(.+?)\1")
URL_RES = (re.compile(r"\]\([^)]*\)"), re.compile(r"<https?://[^>]+>"), re.compile(r"https?://[^\s)>\]]+"))
HTML_RE = re.compile(r"</?[A-Za-z][^>]*>")
QUOTED_RES = (re.compile(r'"[^"\n]*"'), re.compile("“[^”\n]*”"))
WORD_RE = re.compile(r"[A-Za-z]+")
IDENTIFIER_CHUNK_RE = re.compile(r"[_\\]|::|--|\.[A-Za-z0-9]{1,6}$|^--?[a-z]|[A-Za-z0-9]\.[A-Za-z_]|[A-Za-z][0-9]|[0-9][A-Za-z]")
# A slash makes a chunk a PATH only in these shapes (path_like); "normalisation/validation" and "train/val/test" are
# prose. Three separate patterns with no anchor inside an alternation: CodeQL flagged the combined form's `$` and `^`
# as unmatchable on juniper-ml#2698.
PATH_START_RE = re.compile(r"\.{0,2}/|~/")  # .match(): ./x, ../x, /x, ~/x
PATH_EXT_RE = re.compile(r"\.[A-Za-z0-9]{1,6}(?=[#/]|\Z)")  # .search(): a file extension at the end or before # or /
PATH_ROOT_RE = re.compile(r"(?:notes|docs|util|tests|reports|prompts|scripts|conf|src|papers|images|resources|tmp|juniper-[a-z-]+|\.github|\.claude)/")  # .match(): a top-level directory of this repository
TREE_GLYPHS = ("├", "└", "│")  # the box-drawing characters of a repository-tree diagram
LINK_TARGET_RE = re.compile(r"\]\(([^)#\s]*)#([^)\s]+)\)")
SUSPECT_RE = re.compile(r"^[a-z]+(?:is(?:e|es|ed|ing|ation|ations|er|ers)|ys(?:e|es|ed|ing)|our(?:s|ed|ing|ite|ites)?|ogues?|ll(?:ed|ing|er|ers))$")
SUSPECT_ALLOW = set(
    """otherwise promise promises promised rise rises raise raises raised raising arise arises arising wise precise
    imprecise concise exercise exercises exercised exercising unexercised expertise premise premises surprise surprises
    surprised surprising compromise compromises compromised compromising enterprise revise revises revised revising
    devise devised advise advises advised advising supervise supervised unsupervised supervising advertise advertises
    advertised advertising praise praises praised noise poise cruise franchise merchandise paradise disguise disguised
    televise despise excise comprise comprises comprised comprising improvise improvised improvising demise guise
    reprise treatise chastise incise apprise clockwise likewise anticlockwise counterclockwise denoise pairwise bitwise
    bytewise elementwise rising promising our ours hour hours four fours pour pours poured pouring your yours tour tours
    toured touring sour flour contour contours detour detours devour devoured amour velour scour scoured scouring dour
    called caller callers calling uncalled killed killer killers killing sigkilled filled filling filler fillers unfilled
    refilled prefilled overfilled backfilled backfilling fulfilling pulled puller pulling polled poller pollers polling
    rolled roller rolling unrolled unrolling installed installer installers installing reinstalled reinstalling
    reinstaller preinstalled uninstalled uninstalling spelled spelling spellings misspelled misspelling respelled stalled
    stalling smaller taller fuller spilled spilling drilled drilling billed billing unbilled skilled willed willing
    unwilling chilled thrilled tolled scrolled scroller scrolling controlled uncontrolled controller controllers
    controlling enrolled enrolling patrolled propelled propeller compelled compelling expelled dispelled excelled
    excelling rebelled repelled fulfilled distilled instilled recalled recalling falling faller seller sellers telling
    teller tellers yelled dwelling swelling smelling shelling selling walled paywalled eyeballed eyeballing trolled
    stroller milled miller grilled nulled analyse paralyse catalyse rogue rogues vogue league plague vague tongue
    intrigue fatigue epilogue unmarshaller goller folling executionpromise""".split()
)
# "analyses" is the verb (-> analyzes) only before an object and after a word that is not a determiner or adjective.
ANALYSES_OBJECT = {"it", "them", "the", "a", "an", "each", "every", "this", "that", "these", "those", "its", "their", "whether", "how", "what", "why", "which", "all", "both", "any", "one"}
ANALYSES_NOUN_PREV = {"the", "these", "those", "two", "three", "four", "five", "six", "several", "prior", "both", "all", "many", "some", "such", "our", "his", "her", "their", "its", "of", "and", "or", "other", "earlier", "previous", "independent", "separate", "follow-up", "root-cause", "cause", "dogfooding", "emphasized", "comprehensive", "remediation", "roadmap", "following", "own", "further", "detailed", "in-depth", "these", "no", "any", "more", "fewer", "those", "your", "my", "per", "four", "parallel"}


def area_of(path: str) -> str:
    parts = path.split("/")
    if len(parts) == 1:
        return path
    top = parts[0]
    if top in ("notes", "prompts", "reports") and len(parts) > 2:
        return f"{top}/{parts[1]}/"
    if top in ("notes", "prompts", "reports", "docs", "papers") and len(parts) == 2:
        return f"{top}/ (top level)"
    if top.startswith("juniper-"):
        return "juniper-*/ (sub-packages)"
    return f"{top}/"


def category_of(path: str) -> str:
    """Living documents versus records, for the scope decision."""
    if path.startswith(("prompts/thread-handoff_automated-prompts/", "prompts/manual/", "prompts/generated/")):
        return "record: archived session prompts and handoffs (prompts/)"
    if path.startswith("reports/"):
        return "record: per-run evidence (reports/)"
    if path.startswith("notes/releases/"):
        return "record: published release notes (notes/releases/, archive guard)"
    if path.startswith(("notes/legacy/", "notes/regressions/")):
        return "record: notes/legacy/ and notes/regressions/"
    if path.startswith("papers/"):
        return "third-party copies (papers/)"
    if path == "CHANGELOG.md":
        return "CHANGELOG.md"
    if path.startswith("notes/"):
        return "living: notes/ (design docs, plans, templates, requirements)"
    return "living: docs/, root files, sub-packages, .claude/, util/, prompt templates"


def load_mapping(gb_dict: Path) -> dict[str, str]:
    """Read codespell's `british->american` lines, then add EXTRA_WORDS and the review-only mappings."""
    mapping: dict[str, str] = {}
    with gb_dict.open(encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if "->" not in line or line.startswith("#"):
                continue
            british, american = line.split("->", 1)
            mapping[british.strip().lower()] = american.split(",")[0].strip()
    for british, american in {**EXTRA_WORDS, **REVIEW_MAPPING}.items():
        mapping.setdefault(british, american)
    return mapping


def tracked_markdown(repo: Path) -> tuple[list[str], list[str]]:
    """(regular files, symlinks) among the tracked Markdown; tmp/ is refused by name too."""
    out = subprocess.run(["git", "ls-files", "-s", "-z", "--", "*.md", "*.markdown"], cwd=repo, check=True, capture_output=True).stdout
    regular, links = [], []
    for entry in out.decode("utf-8").split("\0"):
        if not entry:
            continue
        meta, path = entry.split("\t", 1)
        if "tmp" in path.split("/")[:-1]:  # any directory component named tmp, the repo's own temp root included
            continue
        (links if meta.split(" ")[0] == "120000" else regular).append(path)
    return regular, links


def in_scope(path: str, includes: list[str]) -> bool:
    if any(path.startswith(x) for x in ALWAYS_EXCLUDED):
        return False
    return any(path == inc or path.startswith(inc.rstrip("/") + "/") for inc in includes)


def spans(line: str, regexes) -> list[tuple[int, int]]:
    found = []
    for rx in regexes:
        found.extend((m.start(), m.end()) for m in rx.finditer(line))
    return found


def inside(pos: int, ranges: list[tuple[int, int]]) -> bool:
    return any(a <= pos < b for a, b in ranges)


CHUNK_STOPS = set("[]()<>")


def chunk_at(line: str, start: int, end: int) -> str:
    """The chunk holding [start, end): bounded by whitespace or a bracket (so link text never joins its target),
    then stripped of surrounding punctuation, emphasis markers and a sentence-ending period."""
    a = start
    while a > 0 and not line[a - 1].isspace() and line[a - 1] not in CHUNK_STOPS:
        a -= 1
    b = end
    while b < len(line) and not line[b].isspace() and line[b] not in CHUNK_STOPS:
        b += 1
    return line[a:b].strip("{},;:!?*_.\"'`“”‘’")


def identifier_like(chunk: str) -> bool:
    """A code-shaped chunk: snake_case, a dotted name, a file name, a flag, a path, letters joined to digits."""
    if IDENTIFIER_CHUNK_RE.search(chunk):
        return True
    return "/" in chunk and path_like(chunk)


def path_like(chunk: str) -> bool:
    return bool(PATH_START_RE.match(chunk) or chunk.endswith("/") or PATH_EXT_RE.search(chunk) or PATH_ROOT_RE.match(chunk))


def match_case(template: str, word: str) -> str:
    if template.isupper() and len(template) > 1:
        return word.upper()
    if template[:1].isupper():
        return word[:1].upper() + word[1:]
    return word


CAPS_LABEL_RE = re.compile(r"[A-Z0-9]+(?:[-_][A-Z0-9]+)+")
# ALL-CAPS phrases that tools print verbatim, so a document quoting them must keep the British form:
#   "BEHAVIOUR CHANGE"  util/install_duplicati_service.bash:291 (asserted by tests/test_duplicati_wrapper_contract.py)
#   "NEW BEHAVIOUR"     util/ad-hoc/2026-09-10_screen_test_mutation_check.py:108
# Every other ALL-CAPS hit is emphasis: converted, and listed in review.tsv with whether code also uses the word.
KNOWN_CODE_PHRASES = ("BEHAVIOUR CHANGE", "NEW BEHAVIOUR")


def in_code_phrase(line: str, start: int, end: int) -> bool:
    for phrase in KNOWN_CODE_PHRASES:
        for m in re.finditer(re.escape(phrase), line):
            if m.start() <= start and end <= m.end():
                return True
    return False


def caps_candidates(texts, mapping: dict[str, str]) -> set[str]:
    """Every ALL-CAPS mapped word that appears in the given document texts."""
    found = set()
    for text in texts:
        for m in WORD_RE.finditer(text):
            w = m.group(0)
            if len(w) > 1 and w.isupper() and w.lower() in mapping:
                found.add(w)
    return found


def code_literals(repo: Path, candidates: set[str]) -> frozenset[str]:
    """The candidates that tracked NON-Markdown files use verbatim AND standalone (a tool prints or matches them).

    Standalone means not joined to other word characters by a hyphen or underscore: the BEHAVIOUR inside the
    CAUGHT-BY-BEHAVIOUR verdict is that label's business (CAPS_LABEL_RE), not a licence to keep every BEHAVIOUR."""
    if not candidates:
        return frozenset()
    alternation = "|".join(sorted(candidates))
    pattern = r"(^|[^A-Za-z0-9_-])(" + alternation + r")([^A-Za-z0-9_-]|$)"
    proc = subprocess.run(["git", "grep", "-I", "-h", "-o", "-E", pattern, "--", ".", ":(exclude)*.md", ":(exclude)*.markdown"], cwd=repo, capture_output=True, text=True)
    if proc.returncode not in (0, 1):
        raise SystemExit(f"ERROR: git grep failed: {proc.stderr.strip()}")
    return frozenset(m.group(0) for m in re.finditer(alternation, proc.stdout))


def classify_lines(lines: list[str], mapping: dict[str, str]):
    """Yield (idx, start, word, american, context) for every mapped word.

    An ALL-CAPS word is an `identifier` when it is part of a joined label (CAUGHT-BY-BEHAVIOUR, which
    util/ad-hoc/2026-09-23_f054_mutation_check.py prints) or of a phrase a tool prints (KNOWN_CODE_PHRASES)."""
    in_fence = None
    in_front = bool(lines) and lines[0].strip() == "---"
    for idx, line in enumerate(lines):
        context_all = None
        if in_front:
            if idx > 0 and line.strip() == "---":
                in_front = False
            context_all = "frontmatter"
        fence = FENCE_RE.match(line)
        if context_all is None and in_fence is not None:
            context_all = "fence"
            if fence and fence.group(1)[0] == in_fence[0] and len(fence.group(1)) >= len(in_fence):
                in_fence = None
        elif context_all is None and fence:
            in_fence = fence.group(1)
            context_all = "fence"
        # A repository-tree diagram inside a fence: the text after its "# " is a prose comment, not code.
        tree_comment_from = None
        if context_all == "fence" and any(g in line for g in TREE_GLYPHS) and " # " in line:
            tree_comment_from = line.index(" # ") + 3
        code = spans(line, (CODE_SPAN_RE,))
        urls = spans(line, URL_RES)
        html = spans(line, (HTML_RE,))
        quoted = spans(line, QUOTED_RES)
        heading = bool(HEADING_RE.match(line))
        for m in WORD_RE.finditer(line):
            word = m.group(0)
            american = mapping.get(word.lower())
            if american is None:
                continue
            if context_all and not (tree_comment_from is not None and m.start() >= tree_comment_from):
                ctx = context_all
            elif inside(m.start(), code):
                ctx = "code"
            elif inside(m.start(), urls):
                ctx = "url"
            elif inside(m.start(), html):
                ctx = "html"
            elif identifier_like(chunk_at(line, m.start(), m.end())):
                ctx = "identifier"
            elif tree_comment_from is not None:
                ctx = "tree-comment"
            elif len(word) > 1 and word.isupper() and (CAPS_LABEL_RE.fullmatch(chunk_at(line, m.start(), m.end())) or in_code_phrase(line, m.start(), m.end())):
                ctx = "identifier"
            elif inside(m.start(), quoted):
                ctx = "quoted"
            elif heading:
                ctx = "heading"
            elif word.lower() in REVIEW_WORDS:
                ctx = "word-review"
            else:
                ctx = "prose"
            yield idx, m.start(), word, match_case(word, american), ctx


def literal_cancel(line: str, start: int, word: str) -> bool:
    """A 'cancelled' that names GitHub's status value rather than describing an event."""
    if word.isupper() and len(word) > 1:
        return True
    before = line[max(0, start - 24):start].lower()
    if re.search(r"(conclusion|status|state|result|outcome)\s*(=|:|==|is|in|∈)?\s*[`'\"{(\[]?\s*$", before):
        return True
    near = line[max(0, start - 48):start + len(word) + 48].lower()
    if re.search(r"\b(failure|success|timed_out|startup_failure|skipped|neutral|action_required|stale)\b", near):
        return True  # listed beside other GitHub conclusion values: "a failure, cancelled, timed_out ... run"
    left_brace, right_brace = line.rfind("{", 0, start), line.find("}", start)
    if left_brace != -1 and right_brace != -1 and "}" not in line[left_brace:start]:
        return True  # a member of a value set such as {success, failure, cancelled}
    if line.lstrip().startswith("|"):
        cell_start = line.rfind("|", 0, start)
        cell_end = line.find("|", start)
        if cell_start != -1 and cell_end != -1 and line[cell_start + 1:cell_end].strip().strip("*`").lower() == word.lower():
            return True  # a table cell that holds the status value alone
    return False


def analyses_role(line: str, start: int, end: int) -> str:
    """'verb', 'noun' or 'unsure' for one "analyses"; 'unsure' is kept and listed for a reader."""
    prev = re.findall(r"[A-Za-z-]+", line[:start])
    nxt = re.findall(r"[A-Za-z]+", line[end:])
    p = prev[-1].lower() if prev else ""
    n = nxt[0].lower() if nxt else ""
    if p in ("and", "or"):
        return "unsure"  # "produces, modifies or analyses repository content" is a verb; "notes and analyses" a noun
    if n in ANALYSES_OBJECT and p not in ANALYSES_NOUN_PREV:
        return "verb"
    return "noun"


def rule_decision(ctx: str, word: str, line: str, start: int) -> tuple[str, str]:
    """('convert' | 'keep', reason) from the rules, before any --decisions override."""
    w = word.lower()
    if ctx in EXCLUDED:
        return "keep", f"excluded: {ctx}"
    if w in CANCEL_WORDS:
        if ctx == "quoted":
            return "keep", "cancel word inside quotation marks: treated as a literal unless decided otherwise"
        if literal_cancel(line, start, word):
            return "keep", "literal status value (the Overtoad's ruling: keep literals)"
        return "convert", "prose (the Overtoad's ruling: convert prose)"
    if w == "analyses":
        role = analyses_role(line, start, start + len(word))
        if role == "verb":
            return "convert", "verb before an object"
        if role == "unsure":
            return "keep", "UNSURE: after and/or; read it and decide (--decisions)"
        return "keep", "plural noun (American too)"
    if w in ("analogue", "analogues"):
        return "convert", "analog is the American spelling"
    if w in REVIEW_WORDS:
        return "keep", f"review word without a rule: {REVIEW_WORDS[w]}"
    if ctx == "quoted":
        return "convert", "inside quotation marks, not a literal (override with --decisions to keep a verbatim quotation)"
    return "convert", ctx


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def americanized(line: str, mapping: dict[str, str]) -> str:
    return WORD_RE.sub(lambda m: match_case(m.group(0), mapping[m.group(0).lower()]) if m.group(0).lower() in mapping else m.group(0), line)


def decision_key(path: str, line: str, start: int, word: str, mapping: dict[str, str]) -> tuple[str, str, str, int]:
    """(path, line_key, word, occurrence) that identifies one hit before AND after the sweep converts its line.

    line_key hashes the line with every mapped word in its American form, and the occurrence counts both spellings,
    so converting the line's other words moves neither. An unrelated edit to the line does change the key, and
    `apply` then fails on the unmatched decision instead of falling back to the default."""
    british, american = word.lower(), mapping[word.lower()].lower()
    occurrence = sum(1 for m in WORD_RE.finditer(line) if m.start() <= start and m.group(0).lower() in (british, american))
    return path, sha(americanized(line, mapping)), british, occurrence


def heading_anchors(lines: list[str]) -> list[tuple[int, str]]:
    """(line index, GitHub anchor) for each heading outside fences, with GitHub's -1, -2 suffixes for repeats."""
    seen: collections.Counter = collections.Counter()
    out = []
    in_fence = None
    for idx, line in enumerate(lines):
        fence = FENCE_RE.match(line)
        if in_fence is not None:
            if fence and fence.group(1)[0] == in_fence[0] and len(fence.group(1)) >= len(in_fence):
                in_fence = None
            continue
        if fence:
            in_fence = fence.group(1)
            continue
        if HEADING_RE.match(line):
            base = slug(line)
            n = seen[base]
            seen[base] += 1
            out.append((idx, base if n == 0 else f"{base}-{n}"))
    return out


def slug(heading_line: str) -> str:
    """GitHub's heading anchor: lowercase, drop punctuation except hyphens and underscores, spaces to hyphens."""
    text = re.sub(r"^\s{0,3}#{1,6}\s+", "", heading_line).strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def load_decisions(path: Path | None) -> dict[tuple[str, str, str, int], tuple[str, str]]:
    if path is None:
        return {}
    decisions = {}
    with path.open(encoding="utf-8") as fh:
        for raw in fh:
            if not raw.strip() or raw.startswith("path\t") or raw.startswith("#"):
                continue
            cols = raw.rstrip("\n").split("\t")
            if len(cols) < 5 or cols[4] not in ("convert", "keep"):
                raise SystemExit(f"ERROR: bad decisions row: {raw!r}")
            decisions[(cols[0], cols[1], cols[2].lower(), int(cols[3]))] = (cols[4], cols[5] if len(cols) > 5 else "")
    return decisions


def apply(repo: Path, gb_dict: Path, out: Path, includes: list[str], decisions_path: Path | None, dry_run: bool) -> int:
    mapping = load_mapping(gb_dict)
    decisions = load_decisions(decisions_path)
    used = set()
    files, _links = tracked_markdown(repo)
    scope = [p for p in files if in_scope(p, includes)]
    originals: dict[str, str] = {}
    for path in scope:
        with (repo / path).open(encoding="utf-8", newline="") as fh:
            originals[path] = fh.read()
    literals = code_literals(repo, caps_candidates(originals.values(), mapping))
    changes, reviews, manifest, moved = [], [], [], {}
    new_texts: dict[str, str] = {}
    for path in scope:
        text = originals[path]
        lines = text.split("\n")
        new_lines = list(lines)
        per_line: dict[int, list] = collections.defaultdict(list)
        for idx, start, word, american, ctx in classify_lines(lines, mapping):
            key = decision_key(path, lines[idx], start, word, mapping)
            key_line = key[1]
            decision, reason = rule_decision(ctx, word, lines[idx], start)
            if key in decisions:
                decision, reason = decisions[key][0], f"decided: {decisions[key][1]}"
                used.add(key)
            caps = len(word) > 1 and word.isupper() and ctx not in EXCLUDED
            if caps and decision == "convert":
                reason = f"{reason}; ALL-CAPS ({'code also uses ' + word if word in literals else 'not in code'})"
            if caps or ctx in ("quoted", "word-review") or (word.lower() in REVIEW_WORDS and ctx not in EXCLUDED):
                reviews.append((path, idx + 1, key_line, word, key[3], american, ctx, decision, reason, lines[idx].strip()[:240]))
            if decision == "convert":
                per_line[idx].append((start, word, american, ctx))
        for idx, hits in per_line.items():
            line = new_lines[idx]
            for start, word, american, ctx in sorted(hits, reverse=True):
                assert line[start:start + len(word)] == word, (path, idx, word)
                line = line[:start] + american + line[start + len(word):]
                changes.append((path, idx + 1, start + 1, word, american, ctx))
            new_lines[idx] = line
        if per_line:
            old_anchors = heading_anchors(lines)
            new_anchors = heading_anchors(new_lines)
            for (i_old, a_old), (i_new, a_new) in zip(old_anchors, new_anchors):
                if a_old != a_new:
                    moved[(path, a_old)] = a_new
            new_texts[path] = "\n".join(new_lines)
            manifest.append((path, sha(text), sha(new_texts[path]), len([c for c in changes if c[0] == path])))

    # Rewrite links that name a moved anchor: same-file (#a) and cross-file (path.md#a), in every in-scope file.
    link_rows, outside = [], []
    if moved:
        for path in files:
            src = new_texts.get(path)
            if src is None:
                with (repo / path).open(encoding="utf-8", newline="") as fh:
                    src = fh.read()

            def fix(m, _path=path):
                target, anchor = m.group(1), m.group(2)
                resolved = _path if target == "" else os.path.normpath(os.path.join(os.path.dirname(_path), target))
                new = moved.get((resolved, anchor))
                if new is None:
                    return m.group(0)
                link_rows.append((_path, resolved, anchor, new, "rewritten" if in_scope(_path, includes) else "OUTSIDE SCOPE: left as is"))
                if not in_scope(_path, includes):
                    outside.append(_path)
                    return m.group(0)
                return f"]({target}#{new})"

            fixed = LINK_TARGET_RE.sub(fix, src)
            if fixed != src:
                if path not in new_texts:
                    with (repo / path).open(encoding="utf-8", newline="") as fh:
                        before = fh.read()
                    manifest.append((path, sha(before), sha(fixed), 0))
                else:
                    manifest = [(p, b, sha(fixed) if p == path else a, n) for p, b, a, n in manifest]
                new_texts[path] = fixed

    out.mkdir(parents=True, exist_ok=True)
    with (out / "changes.tsv").open("w", encoding="utf-8") as fh:
        fh.write("path\tline\tcol\tbritish\tamerican\tcontext\n")
        for row in changes:
            fh.write("\t".join(str(c) for c in row) + "\n")
    with (out / "review.tsv").open("w", encoding="utf-8") as fh:
        fh.write("path\tline\tline_sha\tword\toccurrence\tamerican\tcontext\tdecision\treason\ttext\n")
        for row in reviews:
            fh.write("\t".join(str(c) for c in row) + "\n")
    with (out / "anchors.tsv").open("w", encoding="utf-8") as fh:
        fh.write("file\told_anchor\tnew_anchor\n")
        for (p, a), n in sorted(moved.items()):
            fh.write(f"{p}\t{a}\t{n}\n")
        fh.write("\nlinking_file\ttarget_file\told_anchor\tnew_anchor\tstatus\n")
        for row in link_rows:
            fh.write("\t".join(row) + "\n")
    with (out / "manifest.tsv").open("w", encoding="utf-8") as fh:
        fh.write("path\tsha256_before\tsha256_after\tconversions\n")
        for row in sorted(manifest):
            fh.write("\t".join(str(c) for c in row) + "\n")
    unused = [k for k in decisions if k not in used]
    if not dry_run:
        for path, text in new_texts.items():
            with (repo / path).open("w", encoding="utf-8", newline="") as fh:
                fh.write(text)
    by_ctx = collections.Counter(c[5] for c in changes)
    kept = collections.Counter(r[6] for r in reviews if r[7] == "keep")
    print(f"{'DRY RUN: ' if dry_run else ''}in-scope files {len(scope)}; files changed {len(new_texts)}; conversions {len(changes)} {dict(by_ctx)}")
    print(f"review hits {len(reviews)}: converted {sum(1 for r in reviews if r[7] == 'convert')}, kept {sum(1 for r in reviews if r[7] == 'keep')} {dict(kept)}")
    print(f"anchors moved {len(moved)}; links rewritten {sum(1 for r in link_rows if r[4] == 'rewritten')}; links outside the scope {len(outside)}")
    print(f"ALL-CAPS words that code also uses (kept only inside a joined label or KNOWN_CODE_PHRASES): {sorted(literals) or 'none'}")
    if unused:
        # A keep decision that no longer matches would silently fall back to its default (convert), so this fails.
        print(f"ERROR: {len(unused)} --decisions row(s) matched no hit (stale or mistyped): {unused[:5]}", file=sys.stderr)
    return 1 if outside or unused else 0


def suspects_in(text: str, mapping: dict[str, str]) -> collections.Counter:
    """British-looking words outside fences, code spans and URLs that neither the mapping nor SUSPECT_ALLOW covers."""
    found: collections.Counter = collections.Counter()
    in_fence = False
    for line in text.split("\n"):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        clean = CODE_SPAN_RE.sub(" ", line)
        for rx in URL_RES:
            clean = rx.sub(" ", clean)
        for m in WORD_RE.finditer(clean):
            w = m.group(0).lower()
            if w in mapping or w in SUSPECT_ALLOW or len(w) < 5:
                continue
            if SUSPECT_RE.match(w):
                found[w] += 1
    return found


def markdown_texts_under(root: Path):
    """(path, text) for each Markdown file under a sibling checkout, read-only, skipping VCS and temp trees."""
    skip = {".git", "node_modules", "tmp", "worktrees", ".venv", "venv", "__pycache__"}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in skip]
        for name in filenames:
            if name.endswith(".md"):
                p = Path(dirpath) / name
                if p.is_symlink():
                    continue
                try:
                    with p.open(encoding="utf-8") as fh:
                        yield p, fh.read()
                except (OSError, UnicodeDecodeError):
                    continue


def scan(repo: Path, gb_dict: Path, out: Path, includes: list[str], sibling_roots: list[Path], decisions_path: Path | None = None) -> int:
    mapping = load_mapping(gb_dict)
    decisions = load_decisions(decisions_path)
    files, links = tracked_markdown(repo)
    if includes:
        files = [p for p in files if in_scope(p, includes)]
    texts: dict[str, str] = {}
    rows = []
    suspects: collections.Counter = collections.Counter()
    suspect_files: dict[str, set] = collections.defaultdict(set)
    for path in files:
        try:
            with (repo / path).open(encoding="utf-8") as fh:
                texts[path] = fh.read()
        except (OSError, UnicodeDecodeError) as exc:
            print(f"WARN unreadable {path}: {exc}", file=sys.stderr)
    for path, text in texts.items():
        lines = text.split("\n")
        for idx, start, word, american, ctx in classify_lines(lines, mapping):
            key = decision_key(path, lines[idx], start, word, mapping)
            decision = decisions[key][0] if key in decisions else rule_decision(ctx, word, lines[idx], start)[0]
            rows.append((path, idx + 1, start + 1, word, american, ctx, decision, lines[idx], key[1], key[3]))
        s = suspects_in(text, mapping)
        suspects.update(s)
        for w in s:
            suspect_files[w].add(path)

    anchors = {}
    for path, text in texts.items():
        lines = text.split("\n")
        conv = [re.sub(r"[A-Za-z]+", lambda m: match_case(m.group(0), mapping[m.group(0).lower()]) if m.group(0).lower() in mapping else m.group(0), ln) if HEADING_RE.match(ln) else ln for ln in lines]
        for (i, a_old), (_j, a_new) in zip(heading_anchors(lines), heading_anchors(conv)):
            if a_old != a_new:
                anchors[(path, a_old)] = (a_new, i + 1)
    inbound: dict[tuple[str, str], list[str]] = collections.defaultdict(list)
    if anchors:
        all_files, _ = tracked_markdown(repo)
        for path in all_files:
            try:
                with (repo / path).open(encoding="utf-8") as fh:
                    text = fh.read()
            except (OSError, UnicodeDecodeError):
                continue
            for m in LINK_TARGET_RE.finditer(text):
                target, anchor = m.group(1), m.group(2)
                resolved = path if target == "" else os.path.normpath(os.path.join(os.path.dirname(path), target))
                if (resolved, anchor) in anchors:
                    inbound[(resolved, anchor)].append(f"juniper-ml:{path}")
        for root in sibling_roots:
            for p, text in markdown_texts_under(root):
                for m in LINK_TARGET_RE.finditer(text):
                    target, anchor = m.group(1), m.group(2)
                    if "juniper-ml" not in target:
                        continue
                    tail = target.split("juniper-ml/", 1)[-1].split("/blob/main/", 1)[-1]
                    if (tail, anchor) in anchors:
                        inbound[(tail, anchor)].append(f"{root.name}:{p.relative_to(root)}")

    out.mkdir(parents=True, exist_ok=True)
    with (out / "hits.tsv").open("w", encoding="utf-8") as fh:
        fh.write("path\tline\tcol\tword\tamerican\tcontext\tdecision\tcategory\tline_key\toccurrence\ttext\n")
        for path, n, col, word, american, ctx, decision, line, line_key, occurrence in rows:
            fh.write(f"{path}\t{n}\t{col}\t{word}\t{american}\t{ctx}\t{decision}\t{category_of(path)}\t{line_key}\t{occurrence}\t{line.strip()[:300]}\n")
    with (out / "suspects.tsv").open("w", encoding="utf-8") as fh:
        fh.write("word\tcount\tfiles\texample_file\n")
        for w, c in suspects.most_common():
            fh.write(f"{w}\t{c}\t{len(suspect_files[w])}\t{sorted(suspect_files[w])[0]}\n")
    with (out / "anchors.tsv").open("w", encoding="utf-8") as fh:
        fh.write("path\tline\told_anchor\tnew_anchor\tlinks\tlinked_from\n")
        for (path, a_old), (a_new, n) in sorted(anchors.items()):
            refs = inbound.get((path, a_old), [])
            fh.write(f"{path}\t{n}\t{a_old}\t{a_new}\t{len(refs)}\t{' '.join(sorted(set(refs)))}\n")

    def kind(ctx: str) -> str:
        return "excluded" if ctx in EXCLUDED else ("review" if ctx in REVIEW else "convertible")

    by_ctx = collections.Counter(r[5] for r in rows)
    by_cat: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    files_by_cat: dict[str, set] = collections.defaultdict(set)
    tracked_by_cat = collections.Counter(category_of(p) for p in files)
    for r in rows:
        by_cat[category_of(r[0])][kind(r[5])] += 1
        files_by_cat[category_of(r[0])].add(r[0])
    by_decision = collections.Counter(r[6] for r in rows)
    review_words = collections.Counter(r[3].lower() for r in rows if r[5] == "word-review")
    by_word = collections.Counter(r[3].lower() for r in rows if r[5] not in EXCLUDED)
    linked = {k: v for k, v in inbound.items() if v}
    sib_links = sum(1 for v in inbound.values() for ref in v if not ref.startswith("juniper-ml:"))

    lines_out = [
        "# British-spelling inventory",
        "",
        f"Tracked Markdown files scanned: {len(files)} (tracked symlinks skipped: {len(links)}); files with at least one hit: {len({r[0] for r in rows})}; hits: {len(rows)}.",
        f"Rule-based decisions: {dict(by_decision)}.",
        "",
        "## Hits by context",
        "",
        "| Context | Class | Hits |",
        "|---|---|---|",
    ]
    lines_out += [f"| {ctx} | {kind(ctx)} | {c} |" for ctx, c in by_ctx.most_common()]
    lines_out += ["", "## Hits by category", "", "| Category | Files (with hits / tracked) | Convertible | Review | Excluded |", "|---|---|---|---|---|"]
    for c in sorted(by_cat, key=lambda k: -sum(by_cat[k].values())):
        v = by_cat[c]
        lines_out.append(f"| {c} | {len(files_by_cat[c])} / {tracked_by_cat[c]} | {v['convertible']} | {v['review']} | {v['excluded']} |")
    lines_out += ["", "## Review words", "", ", ".join(f"{w} {c}" for w, c in review_words.most_common())]
    lines_out += ["", "## Words (convertible + review), most frequent", "", ", ".join(f"{w} {c}" for w, c in by_word.most_common(60))]
    lines_out += ["", f"## Anchors a heading conversion would move: {len(anchors)}; linked: {len(linked)}; links from sibling checkouts: {sib_links}", ""]
    for (path, a_old), refs in sorted(linked.items()):
        lines_out.append(f"- {path} #{a_old} -> #{anchors[(path, a_old)][0]} ({len(refs)} link(s): {', '.join(sorted(set(refs)))[:300]})")
    lines_out += ["", f"## Suspects the word list does not cover ({len(suspects)} distinct)", "", ", ".join(f"{w} {c}" for w, c in suspects.most_common(80))]
    summary = "\n".join(lines_out) + "\n"
    with (out / "summary.md").open("w", encoding="utf-8") as fh:
        fh.write(summary)
    print(summary)
    return 0


def verify(repo: Path, gb_dict: Path, base: str) -> int:
    """Prove the working tree's diff against BASE is nothing but mapped respellings (anchors included).

    Reads `git diff --word-diff=porcelain` and pairs each removed run with the added run that follows it. Both runs
    are split into words; they must have the same words in the same order except where a British word became its
    mapped American form with the same case. Anything else (a deleted word, an unmapped change, a changed number) is
    printed and fails the check."""
    mapping = load_mapping(gb_dict)
    proc = subprocess.run(["git", "diff", "--word-diff=porcelain", "--word-diff-regex=[A-Za-z0-9_#-]+", base, "--", "*.md", "*.markdown"], cwd=repo, capture_output=True, text=True, check=True)
    pairs: collections.Counter = collections.Counter()
    bad = []
    removed: list[str] = []
    added: list[str] = []
    path = "?"

    def flush():
        if not removed and not added:
            return
        r_words, a_words = WORD_RE.findall(" ".join(removed)), WORD_RE.findall(" ".join(added))
        r_rest, a_rest = re.sub(r"[A-Za-z]+", "", " ".join(removed)), re.sub(r"[A-Za-z]+", "", " ".join(added))
        ok = len(r_words) == len(a_words) and r_rest == a_rest
        if ok:
            for rw, aw in zip(r_words, a_words):
                if rw == aw:
                    continue
                if rw.lower() in mapping and aw == match_case(rw, mapping[rw.lower()]):
                    pairs[(rw, aw)] += 1
                else:
                    ok = False
        if not ok:
            bad.append((path, " ".join(removed), " ".join(added)))
        removed.clear()
        added.clear()

    for line in proc.stdout.split("\n"):
        if line.startswith("+++ b/"):
            flush()
            path = line[6:]
        elif line.startswith(("---", "+++", "diff ", "index ", "@@")):
            flush()
        elif line.startswith("-"):
            if added:
                flush()
            removed.append(line[1:])
        elif line.startswith("+"):
            added.append(line[1:])
        else:
            flush()
    flush()
    total = sum(pairs.values())
    print(f"mapped respellings in the diff: {total} ({len(pairs)} distinct pairs); unexplained changes: {len(bad)}")
    for p, r, a in bad[:40]:
        print(f"  UNEXPLAINED {p}: -[{r[:120]}] +[{a[:120]}]")
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    sub = parser.add_subparsers(dest="verb", required=True)
    p_verify = sub.add_parser("verify", help="prove the working tree's diff is only mapped respellings")
    p_verify.add_argument("--gb-dict", type=Path, required=True, help="codespell's dictionary_en-GB_to_en-US.txt")
    p_verify.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2], help="checkout to check")
    p_verify.add_argument("--base", default="HEAD", help="what the diff is taken against (default: HEAD)")
    for name in ("scan", "apply"):
        p = sub.add_parser(name)
        p.add_argument("--gb-dict", type=Path, required=True, help="codespell's dictionary_en-GB_to_en-US.txt")
        p.add_argument("--out", type=Path, required=True, help="report directory (under the repo's tmp/)")
        p.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2], help="checkout to work on")
        p.add_argument("--include", action="append", default=[], help="path prefix in scope (repeatable)")
        p.add_argument("--decisions", type=Path, help="TSV of per-hit overrides (path, line_key, word, occurrence, decision, reason)")
        if name == "scan":
            p.add_argument("--sibling-root", type=Path, action="append", default=[], help="another checkout to search, read-only, for links to moved anchors")
        else:
            p.add_argument("--dry-run", action="store_true", help="write the reports, change no document")
    args = parser.parse_args(argv)
    if not args.gb_dict.is_file():
        print(f"ERROR: no dictionary at {args.gb_dict}", file=sys.stderr)
        return 2
    if args.verb == "verify":
        return verify(args.repo.resolve(), args.gb_dict, args.base)
    if args.verb == "scan":
        return scan(args.repo.resolve(), args.gb_dict, args.out, args.include, [p.resolve() for p in args.sibling_root], args.decisions)
    if not args.include:
        print("ERROR: apply needs at least one --include", file=sys.stderr)
        return 2
    return apply(args.repo.resolve(), args.gb_dict, args.out, args.include, args.decisions, args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
