#!/usr/bin/env python3
"""
Inventory, then convert, British spellings in juniper-ml's tracked Markdown documents, by context.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-11-28
Status: ad-hoc — migration (`scan` is read-only; `apply` rewrites the in-scope files it lists, and a link to a moved
        anchor in any other tracked Markdown file outside notes/releases/ and papers/)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: juniper-ml#2692 (the three-document conversion this sweep extends to the whole repository); juniper-ml#2698
         (part 1 of 4, which added this tool); the holes closed on 2026-11-29 (listed at the end of this docstring)

The Overtoad's rulings for this sweep (2026-11-29, answering the request of 2026-11-28):
  * scope: every document written in this repository EXCEPT notes/releases/ (published release notes, which the
    Release-Train Archive Guard protects and which mirror the GitHub Release text) and papers/ (third-party copies);
  * "cancelled": converted in prose, kept wherever it is a literal value (GitHub Actions' status is "cancelled");
  * headings: converted, and every link to a moved anchor rewritten in the same change;
  * delivery: several PRs by area, each regenerated from current main just before upload.
Later the same day, answering part 3's reviews:
  * pinned documents, whose exact bytes another record pins (a SHA256SUMS file, an archive script's pin table, a
    sha256 a report quotes as what it read), stay byte-identical (--pinned names them:
    util/ad-hoc/2026-11-29_british_spelling_sweep_pinned.tsv; apply refuses to change a hash-pinned file it omits);
  * agent findings saved as .txt are documents too (--plain-text names each);
  * verbatim archives of agents' messages convert, as any document written in this repository does;
  * quotations: keep only a verbatim quotation of code (never its comments or docstrings), of a paper, or of a
    GitHub title; convert every other one, another repository's documents included.

Scope is chosen explicitly, as the Overtoad's 2026-10-26 ruling on counting scripts requires: the files are the
TRACKED Markdown files that `git ls-files` lists (and each tracked text file --plain-text names), so the
gitignored tmp/ directory is excluded by construction, and
any path under tmp/ is refused by name as well. Tracked SYMLINKS are skipped (CLAUDE.md is a link to AGENTS.md, and
nine notes/legacy/ links dangle), so no text is counted twice and no link target is rewritten through a link.
Untracked files and sibling worktrees are never written; a --sibling-root checkout is only read.

The British-to-American word list is codespell's `en-GB_to_en-US` dictionary, read at run time from an installed
codespell (`--gb-dict`), plus EXTRA_WORDS: the forms that dictionary lacks and this repository uses, each one read in
context. Words are matched whole and case-insensitively, splitting on every non-letter, so "re-synchronised" yields
"synchronised" (codespell itself reads the hyphenated compound as one unknown word). Replacements keep the original's
case (behaviour/Behaviour/BEHAVIOUR -> behavior/Behavior/BEHAVIOR).

Each file is first laid out the way CommonMark reads it (layout_of): YAML front matter (a first line of `---`, YAML,
then `---` or `...`; anything else is a thematic break), blockquotes, list items (each tracked by its content
indent), fenced code inside either (a closing fence carries no info string and sits at most 3 spaces in from its
container), indented code blocks (inside list items too), HTML comments (one opened inside a paragraph must close in
it) and <pre> blocks that span lines, ATX and setext headings (inside list items too), and the paragraph-like blocks
over which code spans, quotations and printed phrases are found, so that one wrapping a line is still seen.
util/ad-hoc/2026-11-29_british_spelling_sweep_layout_oracle.py compares that layout with markdown-it-py's, line by
line. Every hit is then classified by where it sits, because a blind substitution corrupts code, links and
quotations:

  fence, indented, frontmatter, code, url,  -- EXCLUDED: never converted (fenced and indented code, code spans and
  html, identifier, name                       <code>/<pre> content, link targets, tags and HTML comments, YAML front
                                               matter, paths, identifiers, slugs and code literals, proper names)
  quoted       -- inside "...", “...”, '...' or ‘...’: KEPT until decided, and every one is UNDECIDED until a
                  --decisions row keeps or converts it. A quotation whose text a code file holds verbatim
                  (juniper-ml's tracked non-Markdown files and every --sibling-root checkout, none of their util/ad-hoc/
                  scripts) names that file; weaker evidence (verbatim only in Markdown, or a string literal) is a hint.
                  Only code itself keeps, never a comment or docstring, so only a reader can settle it
  heading      -- converted; its anchor moves, so links to it are rewritten
  word-review  -- a REVIEW_WORDS word, or a NAME_PRONE word capitalized mid-sentence: converted only by its rule;
                  a hit no rule decides is UNDECIDED
  prose        -- converted

Usage:
    python3 util/ad-hoc/2026-11-28_british_spelling_sweep.py scan   --gb-dict PATH --out DIR [--include P ...]
                                             [--decisions TSV] [--sibling-root DIR ...] [--pinned TSV]
                                             [--plain-text PATH ...]
    python3 util/ad-hoc/2026-11-28_british_spelling_sweep.py apply  --gb-dict PATH --out DIR --include P [...]
                                             [--decisions TSV] [--sibling-root DIR ...] [--pinned TSV]
                                             [--plain-text PATH ...] [--dry-run] [--require-decided]
    python3 util/ad-hoc/2026-11-28_british_spelling_sweep.py verify --gb-dict PATH [--base REF]
    python3 util/ad-hoc/2026-11-28_british_spelling_sweep.py decide --review DIR/review.tsv --picks TSV --decisions TSV

`--include` takes path prefixes (`docs/`, `notes/`, `README.md`); a file is in scope when its path equals or starts
with one, and never when it is under ALWAYS_EXCLUDED. `apply` writes DIR/changes.tsv (every conversion),
DIR/review.tsv (every hit a reader must check: quoted, word-review, ALL-CAPS, names, slugs, indented and fenced code
(a fence's comments and docstrings are prose, and a prose fence may hold juniper-ml prose), HTML comments, with the
decision taken, why, and the quotation or note), DIR/pinned.tsv (each pinned document, left as it is),
DIR/anchors.tsv (moved anchors, and every link to
one with what was done to it), and DIR/manifest.tsv (sha256 of each changed file before and after). A --decisions TSV
(columns: path, line_key, word, occurrence, decision, reason; decision `convert` or `keep`) overrides the rule-based
decision for one hit. line_key hashes the line with every mapped word in its American form, and occurrence counts
both spellings, so a decision survives the line moving AND the sweep converting its other words (see decision_key);
scan's hits.tsv prints both for every hit. The decisions this sweep took are kept in
util/ad-hoc/2026-11-28_british_spelling_sweep_decisions.tsv. `verify` proves the working tree's diff against a base
holds nothing but mapped respellings.
Exit 0 on success; 1 when `apply` finds a link to a moved anchor it may not rewrite (in notes/releases/, papers/ or a
pinned document, or in a tracked non-Markdown file), a --decisions row for an in-scope file that matches no hit (a
stale keep would otherwise fall back to its default), a file it would change whose sha256 another tracked file
records and --pinned does not name, or, with --require-decided, an UNDECIDED hit (and then it writes nothing); or
when `verify` finds an unexplained change; 2 on a usage error.

Holes closed on 2026-11-29, found by part 1's second reviewer (each one's real instances are listed in
prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_american-spelling-sweep-part-1-landed-tool-holes-and-parts-2-4-next.md):
code spans and quotations that wrap a line (block_spans); a quotation converting by default, and single-quoted
literals not seen at all (Corpus, the quoted rule); ALL-CAPS code literals (KNOWN_CODE_WORDS); fences inside list
items and blockquotes, a closing fence carrying an info string, indented code blocks, and HTML comments and <pre>
read as prose (layout_of); reference definitions, titled links, <a href> and absolute GitHub links to a moved anchor
(LINK_REF_RES); setext headings, and slug() on a heading with a link, HTML or emphasis (heading_text); front matter
that is unclosed or a thematic break (front_matter_end); lowercase slugs (slug_note); literal_cancel keeping prose
that merely sits near a status word; analyses_role reading one line and across a sentence end. Also: PROPER_NAMES,
NAME_PRONE, and the -isable, -tre, -bre, -ant and -ence endings of the suspects pass (counterpart_suspects).

Holes closed later on 2026-11-29, found by part 2's misses review (listed in
prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_american-spelling-sweep-part-2-landed-parts-3-4-next.md),
each pinned by util/ad-hoc/2026-11-29_british_spelling_sweep_hole_checks.py: indented code inside list items read as
prose; a fence opened on a list-marker line missed, its closer opening a phantom fence; a closing fence 4 or more
spaces in from its container closing the fence; a mid-line `<!--` closed by any later `-->` in the file (a mermaid
arrow); footnote definitions read as link definitions (URL_RES, LINK_REF_RES); headings inside list items, and a
setext heading after a list, never anchored; scan predicting an anchor move from a code span that apply leaves; fence
hits listed nowhere (prose_fence). Replacing the list heuristic with list items' content indents also fixed: a fence
opener 4 or more spaces in from its item during a paragraph (continuation text, so an inline code span), a line
outdented from its item (it ends the item's fence), a `> ```` line inside an unquoted fence (fence text), and
indented code after an HTML block. Still open: weak identifier signals (a typed `--` dash, L2-regularised,
here.Behaviour) keep prose, with no instance in any area on 2026-11-29; and notes/requirements/id_assignments.yaml
keeps "catalogue" and "catalogued" where its Markdown views now read "catalog" and "cataloged" (data; the Overtoad ruled
on 2026-11-29 that it be fixed, which the sweep's closing rescan does).

Closed after part 3's two reviews (2026-11-29), with the rulings above: pinned documents left byte-identical, and a
hash-pinned one --pinned omits refused (load_pinned, hash_pins); .txt documents (--plain-text); a code file's copy of
a quotation no longer keeps it, since only code itself keeps and a comment or docstring converts; literal_cancel
reading a whole list (value_list), so a list with a member that is no conclusion value ("cancelled, skipped, or
died", the Overtoad's own example of prose), a plain list of English state words, or a field word used as English
("as a result") is prose; every fence hit listed for a reader, JSON fences marked as holding prose; and apply writing
nothing when the run fails. After part 3's third review: hash_pins reads a pin of 8 or more hex digits in either case
("brief cb99a4a6") and four digest forms (pin_digests: an archiver may pin read_text()[:-1]), which found two pinned
reports and two pinned handoffs the 12-digit search missed; a --pinned row naming no tracked file fails the run, and
verify --pinned fails when a pinned file changed; an ALL-CAPS CANCELLED is a reader's (GitHub's GraphQL state, or
emphasis in prose); match_case carries a mixed case letter by letter (UNinitialised -> UNinitialized). Still open from
that review, and changing no decision in any area on 2026-11-29 (a census of each shape's candidates found every one
read right): a list walk that crosses into a neighboring clause holding success, failure or neutral ("After a failure,
cancelled jobs ..." keeps), "status" or "conclusion" used as an English noun before the word, and tallies written
"cancelled: 3", "cancelled=3" or "cancelled (3)", which convert; a --plain-text document is laid out as Markdown, so a
"| claim:" line reads as a table row (six hits sit on such lines in part 3's findings files, each the noun or a path
"analyses", kept either way); and agent-written .json and .txt files under reports/ count as code sources, so a hint
may say "verbatim in code" of one.

After part 3 merged (2026-11-30): the Overtoad ruled that the 21 pinned one-artifact .txt copies convert and their
recorded sha256 values are updated, and that comments inside fenced code blocks in Markdown convert (part 3 had).
apply --repin PATH converts a pinned file despite its pins and names each holder in pinned.tsv (REPIN rows); a --repin
path the run does not change, finds no pin of, or --pinned also names fails the run. A convert row whose conversion
the file already holds (converted_already) is done, not stale, so a re-run over a converted area is clean.

Still open after part 4 (juniper-ml#2762, 2026-12-03), from its two reviews; none changed a decision in any area on
2026-12-03. apply never lists a code-span hit for a reader (part 4's misses lens read all 136 code keeps in parts 1 to
3's areas: none quotes a comment or prose). The inline reading departs from CommonMark in three ways: backticks are
paired across a table row, HTML_RE takes `<the colour, if any>` for a tag, and an unspaced ellipsis reads as an
identifier. Contexts GitHub renders as prose are excluded: front matter values, link titles, HTML attribute values,
<kbd>/<samp>/<tt> text, and a bare URL that swallows a word. A conversion that echoes a code string without quote
marks is never flagged (part 4's false-conversion reviewer checked each with a script of its own). analyses_role reads
the word after a comma, or "that", as an object (a census of every "analyzes" outside prompts/ found 9, all verbs).
REVIEW_WORDS' note on analogue said American English also uses it, while rule_decision converts every one; every part
applied the rule, and the note now says so.

The closing rescan (2026-12-03) ran every area at once, with --plain-text for every tracked .txt document that holds
agent findings, a review or a decisions record (tool output keeps: transcripts, probes, rendered page text and
byte-for-byte captures of `git log`; .json data files stay data, and the rescan kept the notes column of the e2e
statuses.tsv files as data too, a reading the Overtoad reversed on 2026-12-04, below). It also named, the same way,
one Markdown template the tool's *.md pattern cannot see: util/ad-hoc/2026-10-04_backup-phase-b-round3/RECORD_HEADER.md.in,
the header a script reassembles the Phase B record from, which part 2's conversion of the record had left behind. It added
EXTRA_WORDS' last seven forms, corrected six decision rows that parts 1 and 2 kept under the earlier reading of
quotations (a docstring, a comment or another repository's document now converts), converted the comments and
docstrings in parts 1 and 2's code fences, and added the documents later records pin to --pinned.
notes/requirements/id_assignments.yaml, which this tool does not read, was corrected by hand.

Still open after the closing rescan's two reviews (2026-12-03), with the instances each found. A quotation hint names
only the first file holding the text, so a program's string in a sibling hid behind a YAML comment holding the same
words (one instance, now kept by its decision row). A decision row's reason is never checked against the source it
names (three named the wrong file, now corrected). With no instance in any area: analyses_role reads a verb as the
plural noun when its object has no determiner ("the probe analyses 14 runs"); WORD_RE splits a word at an invisible
character (a soft hyphen, a zero-width space) or a ligature, so no hit is found; and a word inside math
(`$\\text{...}$`) reads as an identifier.

The Overtoad's rulings of 2026-12-04, answering the closing rescan's three stated readings and one question:
  * a verbatim quotation of a pinned juniper-ml document converts, like any juniper-ml document, while the pinned
    document itself stays byte-identical;
  * a planned PR title a design wrote in a code span converts, and so does a row quoting it: a --decisions row
    overrides the code-span context (the CAN-015GH design's three);
  * the agent-written notes column of reports/e2e/<run>/statuses.tsv converts (--plain-text names each file);
  * agent prose inside .json files stays data ("Only the .tsv notes").
The follow-up that applied them (2026-12-04) also converted the LMU reevaluation's documents written after the
closing rescan, named its eleven new lane-findings and decisions .txt files, and added to --pinned the sixteen of its
records that later records pin. A --plain-text file is laid out as Markdown whatever its type, so a TSV's rows form one
block and a double quote pairs across rows (four hits in one statuses.tsv, settled by decision rows); and verify reads
only .md, .markdown and .txt files, so util/ad-hoc/2026-12-04_british_spelling_sweep_tsv_column_check.py checks the
TSVs instead, field by field, proving every conversion sits in the notes column.

Still open after the follow-up's two reviews (2026-12-04). One shape had an instance: a bare identifier written after
its module's file name ("common.py normalise", in the L1 review's lane F findings) reads as prose; its decision row
keeps it. With no instance in any area: a backslash escape beside a word (an escaped bracket or asterisk) leaves the
backslash in the chunk, so the word reads as an identifier; any ALL-CAPS hyphen- or underscore-joined compound reads
as a printed label, with no check that code prints it; a table cell holding "cancelled" alone reads as GitHub's literal
whatever its column means; KNOWN_CODE_PHRASES match anywhere, a prose heading included; in a --plain-text TSV a lone
backtick pairs across rows and hides a row's notes in a code span, a silent twin of the cross-row quote pairing, since
apply never lists a code-span hit; and a reference-style link's label converts where the link is used while its
definition stays masked, which would break the link.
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
    # Found by the suspects pass's -isable and -tre endings over notes/, reports/ and prompts/ (2026-11-29).
    "generalisable": "generalizable", "synthesisable": "synthesizable", "parallelisable": "parallelizable",
    "initialisable": "initializable", "theatre": "theater", "theatres": "theaters", "datacentre": "datacenter",
    # Found by part 2's independent review (2026-11-29): a dictionary cross-check of every prose word in notes/.
    "catalogued": "cataloged", "cataloguing": "cataloging", "uncatalogued": "uncataloged", "greying": "graying",
    "behaviourally": "behaviorally", "neighbourhood": "neighborhood", "favourably": "favorably",
    "centrepiece": "centerpiece", "scepticism": "skepticism", "misspelt": "misspelled", "maths": "math",
    "randomisation": "randomization", "cancellable": "cancelable", "uncancellable": "uncancelable",
    # Found by the closing rescan's suspects pass (2026-12-03), in documents written after their area's part landed
    # (the LMU reevaluation plan of juniper-ml#2758) and in tracked .txt files (recoloured: e2e driver transcripts).
    "diagonalisation": "diagonalization", "discretise": "discretize", "discretised": "discretized",
    "discretises": "discretizes", "computerised": "computerized", "recoloured": "recolored",
    # Found by the closing rescan's misses review: SUSPECT_ALLOW hid it (a generic JSON unmarshaller in notes/legacy/;
    # codespell maps marshalled and marshalling the same way). paralyse and catalyse left SUSPECT_ALLOW with it.
    "unmarshaller": "unmarshaler",
    # Found by the follow-up's suspects pass (2026-12-04), in the LMU reevaluation's Phase-1 notes, records and lane
    # findings; maximiser and initialisers sit only in pinned records, which keep them.
    "annualised": "annualized", "maximiser": "maximizer", "initialisers": "initializers",
    "overparametrised": "overparametrized", "operationalisations": "operationalizations",
}
# Entries of codespell's dictionary that are wrong, applied over it (EXTRA_WORDS only fills gaps).
MAPPING_OVERRIDES = {"practises": "practices"}  # codespell 2.4.1 maps it to "practiced"

# Words converted only by a rule (see rule_decision); a hit with no rule is kept and listed as UNDECIDED.
REVIEW_WORDS = {
    "dialogue": "American English uses both dialogue (conversation) and dialog (a UI box)",
    "dialogues": "American English uses both dialogue (conversation) and dialog (a UI box)",
    "cancelled": "GitHub Actions reports the literal status value 'cancelled'",
    "cancelling": "GitHub Actions reports the literal status value 'cancelled'",
    "uncancelled": "GitHub Actions reports the literal status value 'cancelled'",
    "canceller": "GitHub Actions reports the literal status value 'cancelled'",
    # Never shown: rule_decision converts every analogue (analog is the American spelling), as every part did; the
    # word stays here so review.tsv lists each conversion for a reader.
    "analogue": "analog is the American spelling; rule_decision converts every one",
    "analogues": "analog is the American spelling; rule_decision converts every one",
    "storey": "story is ambiguous in American English",
    "storeys": "story is ambiguous in American English",
    "analyses": "the plural noun is American too; only the verb (it analyses) becomes analyzes",
}
REVIEW_MAPPING = {"analyses": "analyzes", "canceller": "canceler"}
CANCEL_WORDS = {"cancelled", "cancelling", "uncancelled", "canceller"}

# A British spelling inside a proper name stays as the name is spelled (codespell would turn MITRE into MITER).
PROPER_NAMES = ("MITRE", "Security Centre", "Ministry of Defence")
# Words a British proper name often carries (the surname Grey, a Centre, Defence, Labour, an Organisation, a
# Programme, a Theatre): capitalized mid-sentence they are kept as UNDECIDED; anywhere else they convert.
NAME_PRONE = {
    "centre", "centres", "defence", "defences", "grey", "greys", "mitre", "mitres", "labour", "organisation",
    "organisations", "programme", "programmes", "theatre", "theatres",
}
# ALL-CAPS British words that code uses verbatim as a value, so a document naming the value keeps them:
#   EQUALISE  a bucket name in util/ad-hoc/2026-08-16_h2h_wide_nrot3.yaml
KNOWN_CODE_WORDS = {"EQUALISE"}

EXCLUDED = ("fence", "indented", "frontmatter", "code", "url", "html", "identifier", "name")
REVIEW = ("quoted", "heading", "word-review")
UNDECIDED = "UNDECIDED"
# A fence whose info string names no language, or names prose, may hold juniper-ml's own writing (a handoff's
# paste-ready goal, replacement text a review proposed, an annotation): its hits stay excluded, but review.tsv lists
# them so a reader decides each one (a --decisions row converts it), as part 2 did for four such blocks in notes/. A
# JSON fence counts too: an agent's verdict, archived as JSON, is prose in its string values (part 3's review).
PROSE_FENCE_INFOS = frozenset({"", "text", "txt", "plain", "plaintext", "markdown", "md", "none", "json", "jsonc"})

BQ_PREFIX_RE = re.compile(r"^(?:[ ]{0,3}>[ ]?)+")
BQ_ONE_RE = re.compile(r"[ ]{0,3}>[ ]?")  # .match(): one blockquote marker
FENCE_RE = re.compile(r"^(\s*)(`{3,}|~{3,})(.*)")  # an opening fence, at any indentation (a list item indents one)
FENCE_CLOSE_RE = re.compile(r"^\s*(`{3,}|~{3,})\s*$")  # a closing fence carries no info string
HEADING_RE = re.compile(r"^\s{0,3}#{1,6}(?!\S)")
SETEXT_RE = re.compile(r"^\s{0,3}(?:=+|-+)\s*$")
THEMATIC_RE = re.compile(r"^\s{0,3}(?:(?:-[ \t]*){3,}|(?:\*[ \t]*){3,}|(?:_[ \t]*){3,})$")
LIST_MARKER_RE = re.compile(r"^\s*(?:[-*+]|\d{1,9}[.)])(?!\S)")
LIST_MARKER_ONLY_RE = re.compile(r"(?:[-*+]|\d{1,9}[.)])")  # .fullmatch(): a list marker and nothing else
# Matched on a line's block text: what follows its container's indentation (layout_of, block_start).
LIST_ITEM_RE = re.compile(r"([-*+]|\d{1,9}[.)])(?=[ \t]|\Z)")  # .match(): a list marker
FENCE_OPEN_RE = re.compile(r"(`{3,}|~{3,})(.*)")  # .match(): an opening fence (FENCE_RE allows any indentation)
HTML_BLOCK_RE = re.compile(r"<!--|<pre(?=[\s>]|\Z)", re.I)  # .match(): an HTML comment or <pre> block
TABLE_ROW_RE = re.compile(r"^\s*\|")
# A line that ends the paragraph above it, which an inline HTML comment must close inside (layout_of).
PARAGRAPH_STOP_RES = (FENCE_RE, HEADING_RE, THEMATIC_RE, SETEXT_RE, LIST_MARKER_RE, TABLE_ROW_RE)
YAML_KEY_RE = re.compile(r"""[A-Za-z0-9_"'][^:]*:(?!\S)""")  # .match(): a `key:` line
YAML_LINE_RE = re.compile(r"""\s+\S|-\s|[A-Za-z0-9_"'][^:]*:(?!\S)""")  # .match(): a key, a list item, a continuation
BACKTICK_RUN_RE = re.compile(r"`+")
CODE_TAG_RE = re.compile(r"<(code|kbd|samp|tt)\b[^>]*>.*?</\1\s*>", re.I | re.S)
HTML_OPEN_RE = re.compile(r"<!--|<pre(?=[\s>])", re.I)
PRE_CLOSE_RE = re.compile(r"</pre\s*>", re.I)
# Link targets, autolinks, bare URLs and reference definitions; none may cross a line end. A label opening with `^`
# is a GFM footnote definition, whose text is prose, not a link destination.
URL_RES = (re.compile(r"\]\([^)\n]*\)"), re.compile(r"<https?://[^>\n]+>"), re.compile(r"https?://[^\s)>\]]+"), re.compile(r"^[ ]{0,3}\[(?!\^)[^\]\n]+\]:[ \t]*\S+", re.M))
HTML_RE = re.compile(r"</?[A-Za-z][^>\n]*>")
QUOTED_RES = (re.compile(r'"[^"]*"'), re.compile("“[^”]*”"))  # found over a whole block, so a quotation may wrap
SINGLE_QUOTED_RES = (
    re.compile(r"(?<![\w'’])'(?=[^\s'])[^'\n]*?(?<=[^\s'])'(?![\w'’])"),  # 'colour', but neither don't nor users'
    re.compile(r"(?<![\w’])‘[^’\n]*’(?![\w])"),
)
WORD_RE = re.compile(r"[A-Za-z]+")
IDENTIFIER_CHUNK_RE = re.compile(r"[_\\]|::|--|\.[A-Za-z0-9]{1,6}$|^--?[a-z]|[A-Za-z0-9]\.[A-Za-z_]|[A-Za-z][0-9]|[0-9][A-Za-z]")
# A slash makes a chunk a PATH only in these shapes (path_like); "normalisation/validation" and "train/val/test" are
# prose. Three separate patterns with no anchor inside an alternation: CodeQL flagged the combined form's `$` and `^`
# as unmatchable on juniper-ml#2698.
PATH_START_RE = re.compile(r"\.{0,2}/|~/")  # .match(): ./x, ../x, /x, ~/x
PATH_EXT_RE = re.compile(r"\.[A-Za-z0-9]{1,6}(?=[#/]|\Z)")  # .search(): a file extension at the end or before # or /
PATH_ROOT_RE = re.compile(r"(?:notes|docs|util|tests|reports|prompts|scripts|conf|src|papers|images|resources|tmp|juniper-[a-z-]+|\.github|\.claude)/")  # .match(): a top-level directory of this repository
TREE_GLYPHS = ("├", "└", "│")  # the box-drawing characters of a repository-tree diagram
CHAIN_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+){2,}")  # .fullmatch(): three or more lowercase words joined by hyphens
# A link that names an anchor: the target is group 1 and the anchor group 2.
LINK_TARGET_RE = re.compile(r"\]\(\s*<?([^)#\s>]*)#([^)\s>\"']+)")  # an inline link ](t#a), titled or <>-wrapped too
GITHUB_FILE_RE = re.compile(r"https?://github\.com/pcalnon/juniper-ml/(?:blob|tree)/([^/\s]+)/([^#\s)>\]\"']+)")
LINK_REF_RES = (
    LINK_TARGET_RE,
    re.compile(r"^[ ]{0,3}\[(?!\^)[^\]\n]+\]:[ \t]*<?([^\s#>]*)#([^\s>\"']+)", re.M),  # a reference definition [x]: t#a (not a footnote)
    re.compile(r"""\bhref\s*=\s*["']([^"'#\s]*)#([^"'\s]+)""", re.I),  # <a href="t#a">
    re.compile(r"(?<![(<\"'=])(https?://github\.com/pcalnon/juniper-ml/(?:blob|tree)/[^/\s]+/[^#\s)>\]\"']+)#([A-Za-z0-9_-]+)"),  # a bare URL
)
# The text GitHub renders for a heading (heading_text), from which it derives the anchor.
IMAGE_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
INLINE_LINK_RE = re.compile(r"\[([^\]]*)\]\([^)]*\)")
REF_LINK_RE = re.compile(r"\[([^\]]*)\]\[[^\]]*\]")
AUTOLINK_RE = re.compile(r"<((?:https?|mailto):[^>]+)>")
UNDERSCORE_EMPHASIS_RE = re.compile(r"(?<![A-Za-z0-9_])(_+)(?=\S)(.+?)(?<=\S)\1(?![A-Za-z0-9_])")
ESCAPE_RE = re.compile(r"\\([!-/:-@\[-`{-~])")
SUSPECT_RE = re.compile(r"^[a-z]+(?:is(?:e|es|ed|ing|ation|ations|er|ers|able|ably|ability)|ys(?:e|es|ed|ing)|our(?:s|ed|ing|ite|ites)?|ogues?|ll(?:ed|ing|er|ers)|tres?|bres?)$")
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
    stroller milled miller grilled nulled analyse rogue rogues vogue league plague vague tongue
    intrigue fatigue epilogue goller folling executionpromise
    advisable inadvisable revisable exercisable comprisable improvisable macabre timbre
    disable raisable extant documants normwise snowballing respelling familywise mueller halling""".split()  # documants: a typo for documents, not a British form; mueller, halling: surnames
)
# -ant and -ence words are listed as suspects only beside their American counterpart (dependant/dependent).
COUNTERPART_ENDINGS = (("ant", "ent"), ("ants", "ents"), ("ence", "ense"), ("ences", "enses"))
# "analyses" is the verb (-> analyzes) only before an object and after a word that is not a determiner or adjective.
ANALYSES_OBJECT = {"it", "them", "the", "a", "an", "each", "every", "this", "that", "these", "those", "its", "their", "whether", "how", "what", "why", "which", "all", "both", "any", "one"}
ANALYSES_NOUN_PREV = {"the", "these", "those", "two", "three", "four", "five", "six", "several", "prior", "both", "all", "many", "some", "such", "our", "his", "her", "their", "its", "of", "and", "or", "other", "earlier", "previous", "independent", "separate", "follow-up", "root-cause", "cause", "dogfooding", "emphasized", "comprehensive", "remediation", "roadmap", "following", "own", "further", "detailed", "in-depth", "these", "no", "any", "more", "fewer", "those", "your", "my", "per", "four", "parallel"}
# GitHub Actions' run and job conclusion values: "cancelled" in a list of these is the literal (literal_cancel).
CONCLUSION_VALUES = "success|failure|cancelled|canceled|timed_out|startup_failure|skipped|neutral|action_required|stale|in_progress|queued|completed|waiting|pending|requested"
_VALUE_WRAP = "[`'\"*_]*"
CONCLUSION_WORDS = frozenset(CONCLUSION_VALUES.split("|"))
# A plain list ("a pending, cancelled or stale review") is English, not GitHub's values: it reads as values only with
# a slash or pipe, a count, a quoted or snake_case member, or one of these, which prose rarely lists beside cancelled.
STRONG_CONCLUSION_WORDS = frozenset({"success", "failure", "neutral", "timed_out", "startup_failure", "action_required", "in_progress"})
# One step of a list, walked out from the word (value_list): the separators, a count, and the next member.
_LIST_SEPS = r"(?:\s*(?:,|/|\||\bor\b|\band\b|\bnor\b)\s*)+"
_TABLE_LIST_SEPS = r"(?:\s*(?:,|/|\bor\b|\band\b|\bnor\b)\s*)+"  # in a table row a pipe bounds a cell, not a list
LIST_NEXT_RES = tuple(re.compile("(" + _VALUE_WRAP + seps + _VALUE_WRAP + r")(\d[\d,]*\s+)?" + _VALUE_WRAP + r"([A-Za-z_]+)" + _VALUE_WRAP) for seps in (_LIST_SEPS, _TABLE_LIST_SEPS))  # .match()
LIST_PREV_RES = tuple(re.compile(_VALUE_WRAP + r"([A-Za-z_]+)" + _VALUE_WRAP + "(" + seps + _VALUE_WRAP + r")(\d[\d,]*\s+)?" + _VALUE_WRAP + r"\Z") for seps in (_LIST_SEPS, _TABLE_LIST_SEPS))  # .search()
# A status field just before the word. "conclusion" and "status" are field names alone; "state", "result" and
# "outcome" are ordinary English words, so they count only with an operator ("as a result cancelled runs" is prose).
CANCEL_FIELD_RE = re.compile(r"(?:\b(?:conclusion|status)\s*(?:=|:|==|is|in|∈)?|\b(?:state|result|outcome)\s*(?:=|:|==|is|in|∈))\s*[`'\"{(\[]?\s*$")

# Where a quotation's source text may sit (Corpus): text files only, a bounded size, no VCS, dependency or temp trees.
SOURCE_SUFFIXES = frozenset(".py .pyi .bash .sh .zsh .yaml .yml .toml .json .txt .md .markdown .rst .cfg .ini .conf .js .mjs .ts .tsx .jsx .html .css .sql .j2 .jinja .tpl .service .timer .example".split())
SOURCE_NAMES = frozenset({"Makefile", "Dockerfile", "Justfile"})
# util/ad-hoc/ is skipped as a source too: its scripts are mostly the ones that WROTE these documents, so they hold
# the documents' own text (a quotation of a juniper-ml note found there is not a quotation of code).
SKIP_DIRS = frozenset({".git", "node_modules", "tmp", "worktrees", ".venv", "venv", "__pycache__", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".tox", "site-packages", "htmlcov", "dist", "build", "logs", "ad-hoc"})
MAX_SOURCE_BYTES = 2_000_000
SOURCE_DROP_RE = re.compile(r"[*`]+")
WHITESPACE_RE = re.compile(r"\s+")
COMMENT_MARKER_RE = re.compile(r"^[ \t]*(?:#+|//+)[ \t]?", re.M)
# A whole run of 8 to 64 hex digits, either case, that may be (a prefix of) a sha256 a record pins a document by
# (hash_pins): reports quote prefixes as short as 8 digits ("brief cb99a4a6").
HEX_RUN_RE = re.compile(r"(?<![0-9A-Fa-f])[0-9A-Fa-f]{8,64}(?![0-9A-Fa-f])")
PIN_HOLDER_MAX_BYTES = 20_000_000

# One mapped word: line index and column, the word and its American form, its context, a detail (a quotation's text,
# or why it is excluded), its block and its offset there, and (quoted only) the block text before and after the
# quotation, which tells a source from a copy of the document (Corpus.find).
Hit = collections.namedtuple("Hit", "idx start word american ctx detail para para_start around")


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
    mapping.update(MAPPING_OVERRIDES)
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


def prose_fence(detail: str) -> bool:
    """True for a fence hit whose detail (```info) names no language, or a prose one (PROSE_FENCE_INFOS)."""
    words = detail[3:].split()
    return (words[0].lower() if words else "") in PROSE_FENCE_INFOS


def path_like(chunk: str) -> bool:
    return bool(PATH_START_RE.match(chunk) or chunk.endswith("/") or PATH_EXT_RE.search(chunk) or PATH_ROOT_RE.match(chunk))


def match_case(template: str, word: str) -> str:
    """`word` in the case of `template`: ALL-CAPS, Capitalized or lowercase, and a mixed case carried across letter by
    letter (UNinitialised -> UNinitialized), since a respelling changes only the word's end."""
    if template.isupper() and len(template) > 1:
        return word.upper()
    if template[1:].islower() or len(template) < 2:
        return word[:1].upper() + word[1:] if template[:1].isupper() else word
    return "".join(c.upper() if i < len(template) and template[i].isupper() else c for i, c in enumerate(word))


CAPS_LABEL_RE = re.compile(r"[A-Z0-9]+(?:[-_][A-Z0-9]+)+")
# ALL-CAPS phrases that tools print verbatim, so a document quoting them must keep the British form:
#   "BEHAVIOUR CHANGE"  util/install_duplicati_service.bash:291 (asserted by tests/test_duplicati_wrapper_contract.py)
#   "NEW BEHAVIOUR"     util/ad-hoc/2026-09-10_screen_test_mutation_check.py:108
# Every other ALL-CAPS hit is emphasis: converted, and listed in review.tsv with whether code also uses the word.
KNOWN_CODE_PHRASES = ("BEHAVIOUR CHANGE", "NEW BEHAVIOUR")
# Matched over a block, with any whitespace between the words, so a phrase that wraps a line is still seen.
PHRASE_RES = tuple(re.compile(r"\s+".join(re.escape(w) for w in p.split())) for p in KNOWN_CODE_PHRASES)
NAME_RES = tuple(re.compile(r"(?<![A-Za-z])" + r"\s+".join(re.escape(w) for w in p.split()) + r"(?![A-Za-z])") for p in PROPER_NAMES)


def in_code_phrase(line: str, start: int, end: int) -> bool:
    """True when [start, end) sits inside a KNOWN_CODE_PHRASES phrase; `line` may be a whole block."""
    for rx in PHRASE_RES:
        for m in rx.finditer(line):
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


def code_spans(text: str) -> list[tuple[int, int]]:
    """CommonMark code spans: a backtick run opens one and the next run of the SAME length closes it, across line
    ends inside the block; a run with no partner is literal. A backslash before a run escapes its first backtick."""
    runs = [(m.start(), m.end()) for m in BACKTICK_RUN_RE.finditer(text)]
    found = []
    i = 0
    while i < len(runs):
        a, b = runs[i]
        slashes = 0
        while a - slashes - 1 >= 0 and text[a - slashes - 1] == "\\":
            slashes += 1
        if slashes % 2:
            a += 1
        width = b - a
        partner = next((k for k in range(i + 1, len(runs)) if runs[k][1] - runs[k][0] == width), None) if width else None
        if partner is None:
            i += 1
            continue
        found.append((a, runs[partner][1]))
        i = partner + 1
    return found


def front_matter_end(lines: list[str]) -> int | None:
    """The index of the line closing a YAML front-matter block, or None when the file has none: a first line of
    exactly `---`, YAML after it (a `key:` first, then keys, list items, continuations and comments) and a closing
    `---` or `...`. Anything else is a thematic break, and the lines after it are read as prose."""
    if not lines or lines[0].strip() != "---":
        return None
    for i in range(1, len(lines)):
        if lines[i].strip() in ("---", "..."):
            body = [ln for ln in lines[1:i] if ln.strip() and not ln.lstrip().startswith("#")]
            return i if body and YAML_KEY_RE.match(body[0]) and all(YAML_LINE_RE.match(ln) for ln in body) else None
    return None


def html_scan(line: str, state: str | None, out: list[tuple[int, int, str]], closes=None) -> str | None:
    """Append the spans of `line` inside an HTML comment ('html') or a <pre> block ('code') to `out`, starting in
    `state` (None, 'comment' or 'pre'), and return the state left open for the next line.

    An opener inside a code span is text, not HTML; so is `<pre` anywhere but a line's start (a <pre> block opens a
    line), and so is any opener `closes(column, state)` says nothing later in the file closes: a prose mention of
    "<!--" must not swallow the rest of the file."""
    pos = 0
    code = None
    while pos <= len(line):
        if state == "comment":
            k = line.find("-->", pos)
            end = len(line) if k == -1 else k + 3
            out.append((pos, end, "html"))
            if k == -1:
                return state
            state, pos = None, end
        elif state == "pre":
            m = PRE_CLOSE_RE.search(line, pos)
            end = len(line) if m is None else m.end()
            out.append((pos, end, "code"))
            if m is None:
                return state
            state, pos = None, end
        else:
            if code is None:
                code = code_spans(line)
            opener = None
            for m in HTML_OPEN_RE.finditer(line, pos):
                kind = "comment" if m.group(0) == "<!--" else "pre"
                if inside(m.start(), code) or (kind == "pre" and line[:m.start()].strip(" >")):
                    continue
                if closes is None or closes(m.start(), kind):
                    opener = (m.start(), kind)
                    break
            if opener is None:
                return None
            pos, state = opener
    return state


class Layout:
    """What layout_of found: whole-line contexts, HTML spans, list membership, inline blocks and headings."""

    def __init__(self, n: int) -> None:
        self.ctx: list[str | None] = [None] * n  # "frontmatter", "fence" or "indented" for a whole line
        self.partial: dict[int, list[tuple[int, int, str]]] = collections.defaultdict(list)  # HTML comments, <pre>
        self.tree_from: dict[int, int] = {}  # inside a fence: where a tree diagram's "# comment" prose starts
        self.fence_info: dict[int, str] = {}  # a fenced line (opener and closer too): its fence's info string
        self.in_list: list[bool] = [False] * n  # the line sits inside a list item (it opens or continues one)
        self.item_text: dict[int, str] = {}  # a line that opens a list item: its text after the marker(s)
        self.atx: dict[int, str] = {}  # an ATX heading line, in or out of a list item: its text from the first #
        self.underlines: set[int] = set()  # a setext underline: the paragraph above it, in its container, is a heading
        self.breaks: set[int] = set()  # a thematic break
        self.blocks: list[list[int]] = []  # runs of lines a span may cross: a paragraph, one table row, one heading
        self.headings: list[tuple[int, str]] = []  # (first line, raw heading text), ATX and setext, in order
        self.heading_lines: set[int] = set()


def split_quote_prefix(line: str) -> tuple[int, str]:
    """(blockquote depth, the line after its `>` markers)."""
    m = BQ_PREFIX_RE.match(line)
    return (m.group(0).count(">"), line[m.end():]) if m else (0, line)


def indent_width(content: str) -> int:
    expanded = content.expandtabs(4)
    return len(expanded) - len(expanded.lstrip(" "))


def fully_covered(parts, line: str) -> bool:
    """True when the (start, end, kind) spans cover every non-space character of `line`."""
    if not parts:
        return False
    covered = [False] * len(line)
    for a, b, _kind in parts:
        for k in range(a, min(b, len(line))):
            covered[k] = True
    return all(covered[k] or line[k].isspace() for k in range(len(line)))


def strip_quotes(line: str, n: int) -> str:
    """`line` with its first n blockquote markers removed (each with up to 3 spaces before it and 1 after): a fence
    opened inside a blockquote reads its lines inside that blockquote only, so a `>` deeper in is the fence's text."""
    for _ in range(n):
        m = BQ_ONE_RE.match(line)
        if m is None:
            break
        line = line[m.end():]
    return line


def list_item_at(text: str, col: int) -> tuple[int, str, bool, str] | None:
    """The list item a line opens when its block text `text`, starting at column `col` (tabs expanded), begins with
    a list marker: (the item's content indent, its first line's text, whether that text is indented code, the
    marker), or None. Text five or more spaces past the marker is indented code, and the content indent is then one
    space past the marker, as it is for an empty item (CommonMark's list-item rules)."""
    m = LIST_ITEM_RE.match(text)
    if m is None or THEMATIC_RE.match(text):
        return None
    after = text[m.end():]
    body = after.lstrip(" ")
    spaces = len(after) - len(body)
    end = col + m.end()
    if not body:
        return end + 1, "", False, m.group(1)
    if spaces >= 5:
        return end + 1, after[1:], True, m.group(1)
    return end + spaces, body, False, m.group(1)


def block_start(text: str, para_open: bool, same_container: bool) -> str | None:
    """The block a line's text opens, read after its container's indentation (so only when that leaves at most 3
    spaces): fence, underline, break, heading, item or html; None is paragraph text. With a paragraph open in the
    same container, a setext underline makes it a heading, and a list item interrupts it only as a bullet or a list
    starting at 1, and only when not empty. A line its paragraph's container does not reach is lazy paragraph text
    unless it opens one of these."""
    opener = FENCE_OPEN_RE.match(text)
    if opener and not (opener.group(1)[0] == "`" and "`" in opener.group(2)):
        return "fence"
    interrupting = para_open and same_container
    if interrupting and SETEXT_RE.match(text):
        return "underline"
    if THEMATIC_RE.match(text):
        return "break"
    if HEADING_RE.match(text):
        return "heading"
    item = list_item_at(text, 0)
    if item is not None and (not interrupting or (item[1] and (item[3] in ("-", "*", "+") or int(item[3][:-1]) == 1))):
        return "item"
    if HTML_BLOCK_RE.match(text):
        return "html"
    return None


def layout_of(lines: list[str]) -> Layout:
    """Lay a Markdown file out the way CommonMark reads it, close enough for this sweep: YAML front matter;
    blockquotes; list items, each tracked by its content indent, so that a fence, indented code or a heading inside
    one is read relative to it; fenced code (closed at most 3 spaces in from its container, by a fence with no info
    string) and indented code; HTML comments and <pre> blocks (a comment opened inside a paragraph must close in it);
    ATX and setext headings; thematic breaks; and the paragraph-like blocks over which a span may cross a line end.
    util/ad-hoc/2026-11-29_british_spelling_sweep_layout_oracle.py compares the result with markdown-it-py's."""
    lay = Layout(len(lines))
    first = 0
    fm_end = front_matter_end(lines)
    if fm_end is not None:
        for i in range(fm_end + 1):
            lay.ctx[i] = "frontmatter"
        first = fm_end + 1
    full = "\n".join(lines)
    line_offsets = [0]
    for ln in lines[:-1]:
        line_offsets.append(line_offsets[-1] + len(ln) + 1)
    items: dict[int, list[int]] = collections.defaultdict(list)  # per blockquote depth: each open item's content indent
    fence = None  # (character, length, blockquote depth, its container's indent, info string) of the open fence
    html_state = None  # an HTML comment or <pre> block an earlier line left open
    html_block = False  # that comment opened a block (a line's text starts with it), not inside a paragraph
    indented = None  # the indent of the container an open indented code block sits in
    prev = "start"  # "para" while a paragraph is open; otherwise what the last block was
    prev_depth = 0

    def paragraph_end(i: int) -> int:
        """Where the paragraph holding line i ends, as an offset in `full`: before the next line that is blank,
        changes blockquote depth, or opens a fence, a heading, a break, a list item or a table row. A heading line
        or a table row holds its own inline text."""
        depth, content = split_quote_prefix(lines[i])
        j = i + 1
        if not (TABLE_ROW_RE.match(content) or HEADING_RE.match(content)):
            while j < len(lines):
                d, c = split_quote_prefix(lines[j])
                if d != depth or not c.strip() or any(rx.match(c) for rx in PARAGRAPH_STOP_RES):
                    break
                j += 1
        return line_offsets[j - 1] + len(lines[j - 1])

    def closes(i: int, block_col: int | None):
        """html_scan's test of an opener on line i: whether anything closes it. A comment that opens a block (at
        `block_col`) is an HTML block, which ends at the first later `-->` whatever lies between; any other is inline
        and must close inside its paragraph, so a mermaid arrow further on cannot close it."""
        def closed_later(col: int, kind: str) -> bool:
            at = line_offsets[i] + col
            if kind != "comment":
                return PRE_CLOSE_RE.search(full, at) is not None
            if col == block_col:
                return full.find("-->", at + 4) != -1
            return full.find("-->", at + 4, paragraph_end(i)) != -1
        return closed_later

    def read(i: int, line: str, depth: int, content: str, stack: list[int]) -> None:
        nonlocal fence, html_state, html_block, indented, prev
        if fence is not None:
            inner = strip_quotes(line, fence[2])
            if fence[2] and depth < fence[2]:
                fence = None  # the blockquote that held the fence ended, and the fence with it
            elif inner.strip() and indent_width(inner) < fence[3]:
                fence = None  # a line indented less than its list item's content ends the item, and the fence
            else:
                lay.ctx[i] = "fence"
                lay.fence_info[i] = fence[4]
                close = FENCE_CLOSE_RE.match(inner)
                if close and close.group(1)[0] == fence[0] and len(close.group(1)) >= fence[1] and indent_width(inner) - fence[3] <= 3:
                    fence = None
                elif any(g in line for g in TREE_GLYPHS) and " # " in line:
                    lay.tree_from[i] = line.index(" # ") + 3
                prev = "fence"
                return
        if html_state is not None:
            html_state = html_scan(line, html_state, lay.partial[i], closes(i, None))
            prev = "html" if html_block else "para"  # an HTML block holds no paragraph; an inline comment's does
            return
        if not content.strip():
            prev = "blank"
            return
        width = indent_width(content)
        if indented is not None and width >= indented + 4:
            lay.ctx[i] = "indented"
            prev = "indented"
            return
        indented = None
        k = len(stack)
        while k and width < stack[k - 1]:
            k -= 1
        base = stack[k - 1] if k else 0
        text = content.expandtabs(4)[base:].lstrip(" ")
        rel = width - base
        start = block_start(text, prev == "para", k == len(stack)) if rel <= 3 else None
        if prev == "para" and start is None:
            # Paragraph continuation text (lazy when it reaches fewer items than are open): every item stays open.
            html_state = html_scan(line, None, lay.partial[i], closes(i, None))
            html_block = False
            return
        del stack[k:]  # the line closes the list items its indentation does not reach
        if rel >= 4:
            indented = base  # indented code: it cannot interrupt a paragraph, so that is continuation text above
            lay.ctx[i] = "indented"
            prev = "indented"
            return
        col, code_first = width, False
        while start == "item":
            offset, text, code_first, _marker = list_item_at(text, col)
            stack.append(offset)
            col = offset
            lay.item_text[i] = text
            start = None if code_first or not text else block_start(text, False, True)
        if code_first:
            indented = stack[-1]  # the item opens with indented code
            lay.ctx[i] = "indented"
            prev = "indented"
            return
        if i in lay.item_text and not text:
            prev = "start"  # an empty list item: nothing is open in it yet
            return
        if start == "fence":
            m = FENCE_OPEN_RE.match(text)
            fence = (m.group(1)[0], len(m.group(1)), depth, stack[-1] if stack else 0, m.group(2).strip())
            lay.ctx[i] = "fence"
            lay.fence_info[i] = fence[4]
            prev = "fence"
            return
        if start in ("underline", "break"):
            (lay.underlines if start == "underline" else lay.breaks).add(i)
            prev = "heading"
            return
        block_col = line.find("<", len(line) - len(content)) if start == "html" else None
        html_state = html_scan(line, None, lay.partial[i], closes(i, block_col))
        html_block = start == "html"
        if start == "heading":
            lay.atx[i] = text
        prev = start if start in ("html", "heading") else "para"

    for i in range(first, len(lines)):
        line = lines[i]
        depth, content = split_quote_prefix(line)
        if depth < prev_depth:
            for d in [d for d in items if d > depth]:
                del items[d]  # a blockquote that ended took its list items with it
        elif depth > prev_depth and fence is None and html_state is None:
            prev = "start"  # a blockquote opened: nothing is open inside it yet
        prev_depth = depth
        read(i, line, depth, content, items[depth])
        lay.in_list[i] = bool(items[depth])

    block: list[int] = []
    kind, block_depth = "", 0
    for i, line in enumerate(lines):
        depth, content = split_quote_prefix(line)
        if lay.ctx[i] is not None or not content.strip() or fully_covered(lay.partial.get(i), line):
            if block:
                lay.blocks.append(block)
            block = []
            continue
        if i in lay.underlines or i in lay.breaks:
            if i in lay.underlines and block and kind == "para" and block_depth == depth:
                lay.headings.append((block[0], "\n".join(lay.item_text.get(j, split_quote_prefix(lines[j])[1]).strip() for j in block)))
                lay.heading_lines.update(block)
            if block:
                lay.blocks.append(block)
            block = []  # the underline, or a thematic break, holds no words
            continue
        atx = i in lay.atx
        row = bool(TABLE_ROW_RE.match(content))
        if not block or atx or row or i in lay.item_text or kind in ("atx", "row") or depth != block_depth:
            if block:
                lay.blocks.append(block)
            block = []
            kind = "atx" if atx else ("row" if row else "para")
            block_depth = depth
        block.append(i)
        if atx:
            lay.headings.append((i, lay.atx[i]))
            lay.heading_lines.add(i)
    if block:
        lay.blocks.append(block)
    lay.headings.sort()
    return lay


def block_spans(lines: list[str], lay: Layout):
    """Spans found over whole blocks, then mapped back to lines, so one that wraps a line is still seen.

    Returns ({line: [(start, end, kind, detail)]}, {line: (block text, the line's offset in it)}). Kinds: code (code
    spans, <code>/<kbd>/<samp>/<tt>, <pre>), url, html (tags, comments), phrase (KNOWN_CODE_PHRASES), name
    (PROPER_NAMES) and quoted, whose detail is the quotation's text. Quotations are found with code, link targets
    and tags masked, so a quote mark inside them pairs with nothing."""
    per_line: dict[int, list[tuple[int, int, str, str]]] = collections.defaultdict(list)
    para_of: dict[int, tuple[str, int]] = {}
    for i, parts in lay.partial.items():
        per_line[i].extend((a, b, kind, "HTML comment" if kind == "html" else "<pre>", ("", "")) for a, b, kind in parts)
    for block in lay.blocks:
        offsets, pos = [], 0
        for i in block:
            offsets.append(pos)
            pos += len(lines[i]) + 1
        text = "\n".join(lines[i] for i in block)
        for i, off in zip(block, offsets):
            para_of[i] = (text, off)
        masked = list(text)

        def mask(a: int, b: int, _masked=masked) -> None:
            for k in range(a, b):
                if _masked[k] != "\n":
                    _masked[k] = " "

        for i, off in zip(block, offsets):
            for a, b, _kind in lay.partial.get(i, ()):
                mask(off + a, off + b)
        found = []
        current = "".join(masked)
        for a, b in code_spans(current) + spans(current, (CODE_TAG_RE,)):
            found.append((a, b, "code", ""))
            mask(a, b)
        current = "".join(masked)
        for a, b in spans(current, URL_RES):
            found.append((a, b, "url", ""))
            mask(a, b)
        current = "".join(masked)
        for a, b in spans(current, (HTML_RE,)):
            found.append((a, b, "html", "tag"))
            mask(a, b)
        current = "".join(masked)
        for kind, regexes in (("phrase", PHRASE_RES), ("name", NAME_RES)):
            for rx in regexes:
                found.extend((m.start(), m.end(), kind, m.group(0)) for m in rx.finditer(text))
        for rx in QUOTED_RES + SINGLE_QUOTED_RES:
            for m in rx.finditer(current):
                around = (text[max(0, m.start() - 60):m.start()], text[m.end():m.end() + 60])
                found.append((m.start(), m.end(), "quoted", text[m.start() + 1:m.end() - 1], around))
        for a, b, kind, detail, *around in found:
            for i, off in zip(block, offsets):
                end = off + len(lines[i])
                if a < end and b > off:
                    per_line[i].append((max(a, off) - off, min(b, end) - off, kind, detail, around[0] if around else ("", "")))
    return per_line, para_of


def span_at(line_spans, kind: str, pos: int):
    """The first (start, end, kind, detail) span of that kind covering pos, or None."""
    return next((s for s in line_spans if s[2] == kind and s[0] <= pos < s[1]), None)


def sentence_initial(para: str, start: int) -> bool:
    """True when the word at `start` opens a sentence, a block, a list item, a table cell or a heading."""
    before = para[:start].rstrip(" \t\n*_\"'“‘([")
    if not before or before[-1] in ".!?:;|#>":
        return True
    return bool(LIST_MARKER_ONLY_RE.fullmatch(before.rsplit("\n", 1)[-1].strip()))


def normalize_source(text: str, code: bool = False) -> str:
    """Emphasis and backtick markers dropped, whitespace runs collapsed: a document and its source compare alike. In
    code, each line's leading comment marker (# or //) goes too, so a comment that wraps reads as one sentence."""
    if code:
        text = COMMENT_MARKER_RE.sub("", text)
    return WHITESPACE_RE.sub(" ", SOURCE_DROP_RE.sub("", text))


def read_source(p: Path) -> str | None:
    """A text file's content, or None for a link, a non-file, a file over MAX_SOURCE_BYTES or a binary file."""
    try:
        if p.is_symlink() or not p.is_file() or p.stat().st_size > MAX_SOURCE_BYTES:
            return None
        data = p.read_bytes()
    except OSError:
        return None
    if b"\0" in data[:8192]:
        return None
    return data.decode("utf-8", errors="replace")


def source_files_under(root: Path):
    """Text files under a sibling checkout, read-only, skipping VCS, worktree, dependency and temp trees."""
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            p = Path(dirpath) / name
            if p.suffix in SOURCE_SUFFIXES or name in SOURCE_NAMES:
                yield p


class Corpus:
    """Text a document may quote verbatim, normalized (normalize_source): juniper-ml's tracked non-Markdown files and
    its protected Markdown (notes/releases/, papers/), and every --sibling-root checkout. The documents under
    conversion are not a source: a quotation of one converts with it. Nor is any util/ad-hoc/ directory (SKIP_DIRS),
    whose scripts mostly wrote those documents; a quotation of one of them is UNDECIDED, for a reader."""

    def __init__(self, repo: Path, sibling_roots=()) -> None:
        self.code: list[tuple[str, str]] = []
        self.prose: list[tuple[str, str]] = []
        self._tokens: dict[tuple[str, bool], str | None] = {}
        out = subprocess.run(["git", "ls-files", "-z"], cwd=repo, check=True, capture_output=True).stdout
        for path in out.decode("utf-8").split("\0"):
            if not path or "tmp" in path.split("/")[:-1] or "ad-hoc" in path.split("/")[:-1]:
                continue
            markdown = path.endswith((".md", ".markdown"))
            if markdown and not path.startswith(ALWAYS_EXCLUDED):
                continue
            if not markdown and path.startswith("notes/"):
                continue  # notes/ data (the requirements ledger) copies juniper-ml prose that converts in its views
            text = read_source(repo / path)
            if text is not None:
                (self.prose if markdown else self.code).append((f"juniper-ml:{path}", normalize_source(text, code=not markdown)))
        for root in sibling_roots:
            for p in source_files_under(root):
                text = read_source(p)
                if text is not None:
                    markdown = p.suffix in (".md", ".markdown")
                    (self.prose if markdown else self.code).append((f"{root.name}:{p.relative_to(root)}", normalize_source(text, code=not markdown)))
        self.code_blob = "\n".join(t for _, t in self.code)
        self.all_blob = self.code_blob + "\n" + "\n".join(t for _, t in self.prose)

    def stats(self) -> str:
        return f"{len(self.code)} code files ({len(self.code_blob) / 1e6:.1f} MB), {len(self.prose)} Markdown sources"

    def label_of(self, needle: str, code_only: bool = False) -> str:
        for label, text in self.code if code_only else self.code + self.prose:
            if needle in text:
                return label
        return "?"

    def find(self, quotation: str, before: str = "", after: str = "") -> tuple[str | None, str]:
        """(source, hint) for a quotation. The source is the CODE file (non-Markdown) holding it verbatim, which
        makes the hit a kept literal; four or more words (and 20 characters) must match. Anything weaker is only a
        hint for the reader of an UNDECIDED hit: the quotation sits verbatim in Markdown alone (a release note, a
        sibling's document: it may have been copied there from a juniper-ml note that converts), or it is a word or
        two that code holds as a string literal ("labelled" is a value in some JSON by chance).

        A file that also holds the document's own text around the quotation (`before`, `after`: what precedes and
        follows it in its block) is a COPY of the document, not its source (a script that wrote the passage), and is
        passed over."""
        q = normalize_source(quotation).strip()
        if not q:
            return None, ""
        head, tail = normalize_source(before).strip()[-30:], normalize_source(after).strip()[:30]

        def independent(text: str) -> bool:
            return not ((len(head) >= 15 and head in text) or (len(tail) >= 15 and tail in text))

        if len(WORD_RE.findall(q)) >= 4 and len(q) >= 20:
            if q not in self.all_blob:
                return None, ""
            code = next((label for label, text in self.code if q in text and independent(text)), None)
            if code:
                return code, ""
            prose = next((label for label, text in self.prose if q in text and independent(text)), None)
            return None, (f"verbatim in Markdown only: {prose}" if prose else "")
        for literal in (f'"{q}"', f"'{q}'"):
            if literal in self.code_blob:
                label = next((label for label, text in self.code if literal in text and independent(text)), None)
                if label:
                    return None, f"code holds it as a string literal: {label}"
        return None, ""

    def find_token(self, form: str, snake: bool = False) -> str | None:
        """The code file holding `form` as a whole token (a snake_case form may sit inside a longer name), or None."""
        key = (form, snake)
        if key not in self._tokens:
            joined = re.compile(r"[A-Za-z0-9]" if snake else r"[A-Za-z0-9_-]")
            blob, found = self.code_blob, None
            k = blob.find(form)
            while k != -1 and found is None:
                before = blob[k - 1] if k else " "
                after = blob[k + len(form)] if k + len(form) < len(blob) else " "
                if not joined.match(before) and not joined.match(after):
                    found = self.label_of(form, code_only=True)
                k = blob.find(form, k + 1)
            self._tokens[key] = found
        return self._tokens[key]


def quote_source(corpus: Corpus, cache: dict, hit) -> tuple[str | None, str]:
    """(source, hint) for a quoted hit (Corpus.find), memoized per quotation and its surroundings."""
    if hit.ctx != "quoted":
        return None, ""
    key = (hit.detail, *hit.around)
    if key not in cache:
        cache[key] = corpus.find(hit.detail, *hit.around)
    return cache[key]


def slug_note(chunk: str, corpus: Corpus | None) -> str | None:
    """Why a lowercase hyphen-joined chunk of three or more words is an identifier, or None when it reads as prose:
    code holds its snake_case form as a name (no-parametrised-route-shadows-a-later-literal is juniper-data's
    test_no_parametrised_route_shadows_a_later_literal), or holds the chunk itself as a quoted string (a pytest id, a
    key). Length proves nothing ("create-then-initialise-then-swap-then-shutdown" is prose), and nor does the bare
    hyphenated form in a file (a script that wrote the document holds "character-class-sanitised" as prose)."""
    if corpus is None or not CHAIN_RE.fullmatch(chunk):
        return None
    source = corpus.find_token(chunk.replace("-", "_"), snake=True)
    if source:
        return f"slug: code holds its snake_case form ({source})"
    for literal in (f'"{chunk}"', f"'{chunk}'"):
        if literal in corpus.code_blob:
            return f"slug: code holds it as a string literal ({corpus.label_of(literal, code_only=True)})"
    return None


def classify_lines(lines: list[str], mapping: dict[str, str], corpus: Corpus | None = None):
    """Yield a Hit for every mapped word: its line and column, its American form, its context, a detail (a quotation's
    text, or why a hit is excluded) and its block with the word's offset in it (para, para_start), which the
    cancelled and analyses rules read across line ends.

    An ALL-CAPS word is an `identifier` when it is part of a joined label (CAUGHT-BY-BEHAVIOUR, which
    util/ad-hoc/2026-09-23_f054_mutation_check.py prints), of a phrase a tool prints (KNOWN_CODE_PHRASES), or a value
    code uses (KNOWN_CODE_WORDS)."""
    lay = layout_of(lines)
    by_line, para_of = block_spans(lines, lay)
    for idx, line in enumerate(lines):
        whole = lay.ctx[idx]
        tree_from = lay.tree_from.get(idx)
        para, off = para_of.get(idx, (line, 0))
        line_spans = by_line.get(idx, [])
        for m in WORD_RE.finditer(line):
            word = m.group(0)
            american = mapping.get(word.lower())
            if american is None:
                continue
            start = m.start()
            chunk = chunk_at(line, start, m.end())
            caps = len(word) > 1 and word.isupper()
            detail, around = "", ("", "")
            if whole and not (tree_from is not None and start >= tree_from):
                ctx = whole
                if whole == "fence":
                    detail = "```" + lay.fence_info.get(idx, "")
            elif span_at(line_spans, "code", start):
                ctx, detail = "code", span_at(line_spans, "code", start)[3]
            elif span_at(line_spans, "url", start):
                ctx = "url"
            elif span_at(line_spans, "html", start):
                ctx, detail = "html", span_at(line_spans, "html", start)[3]
            elif identifier_like(chunk):
                ctx = "identifier"
            elif (note := slug_note(chunk, corpus)) is not None:
                ctx, detail = "identifier", note
            elif tree_from is not None:
                ctx = "tree-comment"
            elif caps and CAPS_LABEL_RE.fullmatch(chunk):
                ctx, detail = "identifier", f"a joined label: {chunk}"
            elif caps and in_code_phrase(para, off + start, off + m.end()):
                ctx, detail = "identifier", "a phrase a tool prints (KNOWN_CODE_PHRASES)"
            elif caps and word in KNOWN_CODE_WORDS:
                ctx, detail = "identifier", "a value code uses (KNOWN_CODE_WORDS)"
            elif span_at(line_spans, "name", start):
                ctx, detail = "name", span_at(line_spans, "name", start)[3]
            elif span_at(line_spans, "quoted", start):
                ctx, detail, around = "quoted", span_at(line_spans, "quoted", start)[3], span_at(line_spans, "quoted", start)[4]
            elif word.lower() in NAME_PRONE and word[:1].isupper() and word[1:].islower() and not sentence_initial(para, off + start):
                ctx, detail = "word-review", "capitalized mid-sentence"
            elif idx in lay.heading_lines:
                ctx = "heading"
            elif word.lower() in REVIEW_WORDS:
                ctx = "word-review"
            else:
                ctx = "prose"
                if CHAIN_RE.fullmatch(chunk) and chunk.count("-") >= 3:
                    detail = f"a hyphen chain of {chunk.count('-') + 1} words that code does not hold: prose"
            yield Hit(idx, start, word, match_case(word, american), ctx, detail, para, off + start, around)


def value_list(line: str, start: int, end: int, table: bool = False) -> tuple[list[str], bool]:
    """The list the word at [start, end) sits in, walked out over separators (comma, slash, pipe, or, and, nor) both
    ways: (the other members, whether the list is marked as notation: a slash or pipe, a count, or a quoted member).
    A list keeps one kind of separator, slashes and pipes or words and commas, so a change of kind ends it: in
    "**16 success / 1 failure**, the rest" the comma starts the sentence again. In a table row a pipe bounds the
    cell, so it ends the list there."""
    nxt, prev = LIST_NEXT_RES[table], LIST_PREV_RES[table]
    members, marked, kind = [], False, None

    def step_kind(sep: str) -> str:
        return "slash" if ("/" in sep or "|" in sep) else "word"

    pos = end
    while len(members) < 12 and (m := nxt.match(line, pos)) is not None:
        if kind is not None and step_kind(m.group(1)) != kind:
            break
        kind = step_kind(m.group(1))
        members.append(m.group(3))
        marked = marked or bool(m.group(2)) or any(c in m.group(0) for c in "/|`'\"")
        pos = m.end()
    pos = start
    while len(members) < 24:
        window = line[max(0, pos - 96):pos]
        m = prev.search(window)
        if m is None or (kind is not None and step_kind(m.group(2)) != kind):
            break
        kind = step_kind(m.group(2))
        members.append(m.group(1))
        marked = marked or bool(m.group(3)) or any(c in m.group(0) for c in "/|`'\"")
        pos = pos - len(window) + m.start(1)
    return members, marked


def literal_cancel(line: str, start: int, word: str) -> bool:
    """A lowercase 'cancelled' that names GitHub's status value rather than describing an event (an ALL-CAPS one is a
    reader's to judge: rule_decision): right after a status field ("conclusion: cancelled"); in a list of conclusion
    values marked as notation ("a failure, cancelled,
    timed_out or startup_failure run", "success/failure/cancelled", "46 success / 1 cancelled"); in a value set
    {success, failure, cancelled}; or alone, and lowercase, in a table cell. A word merely NEAR a status value
    ("diagnose the failure (cancelled deploy, ..."), or in a list with a member that is no conclusion value ("runs
    that were cancelled, skipped, or died", the Overtoad's own example of prose) or with no mark of notation ("a
    pending, cancelled or stale review"), is prose. `line` may be a whole block, so a list or a set that wraps is
    read whole."""
    before = line[max(0, start - 64):start]
    if CANCEL_FIELD_RE.search(before.lower()):
        return True
    row_start = line.rfind("\n", 0, start) + 1
    members, marked = value_list(line, start, start + len(word), table=line[row_start:].lstrip().startswith("|"))
    if members and all(m.lower() in CONCLUSION_WORDS for m in members):
        if marked or any("_" in m.strip("_") or m.lower() in STRONG_CONCLUSION_WORDS for m in members):
            return True  # listed among conclusion values, as notation
    left_brace, right_brace = line.rfind("{", 0, start), line.find("}", start)
    if left_brace != -1 and right_brace != -1 and "}" not in line[left_brace:start] and "{" not in line[start:right_brace] and right_brace - left_brace < 160:
        return True  # a member of a value set such as {success, failure, cancelled}
    row_start = line.rfind("\n", 0, start) + 1
    row_end = line.find("\n", start)
    row = line[row_start:row_end if row_end != -1 else len(line)]
    if row.lstrip().startswith("|"):
        pos = start - row_start
        cell_start, cell_end = row.rfind("|", 0, pos), row.find("|", pos)
        if cell_start != -1 and cell_end != -1 and row[cell_start + 1:cell_end].strip().strip("*`") == word.lower():
            return True  # a table cell holding GitHub's lowercase value alone (a "Cancelled" legend entry is prose)
    return False


def analyses_role(line: str, start: int, end: int) -> str:
    """'verb', 'noun' or 'unsure' for one "analyses"; 'unsure' is kept and listed for a reader. `line` may be a whole
    block, so the words on either side are read across line ends; a clause that ends right after the word ("Phase 4
    analyses. All four") leaves it a noun, as does a number before it."""
    prev = re.findall(r"[A-Za-z0-9-]+", line[:start])
    nxt = re.findall(r"[A-Za-z]+", line[end:])
    p = prev[-1].lower() if prev else ""
    n = nxt[0].lower() if nxt else ""
    if not nxt or re.match(r"\s*[.!?;:)\]]", line[end:]):
        return "noun"  # nothing follows it in the block, or its clause ends: no object
    if p[:1].isdigit():
        return "noun"  # "Phase 4 analyses", "the 2 analyses"
    if p in ("and", "or"):
        return "unsure"  # "produces, modifies or analyses repository content" is a verb; "notes and analyses" a noun
    if n in ANALYSES_OBJECT and p not in ANALYSES_NOUN_PREV:
        return "verb"
    return "noun"


def rule_decision(ctx: str, word: str, line: str, start: int, para: str | None = None, para_start: int | None = None, source: str | None = None, hint: str = "") -> tuple[str, str]:
    """('convert' | 'keep', reason) from the rules, before any --decisions override. `para` and `para_start` are the
    word's block and its offset there (by default the line itself); `source` names the code file a quoted hit's text
    sits in verbatim, and `hint` what weaker evidence was found (Corpus.find). A reason that starts with UNDECIDED is
    a keep no rule settled. No quotation is kept by a rule: only a verbatim quotation of code (never its comments or
    docstrings), of a paper or of a GitHub title keeps, and only a reader can tell code from a comment."""
    w = word.lower()
    text, pos = (line, start) if para is None else (para, para_start)
    if ctx in EXCLUDED:
        return "keep", f"excluded: {ctx}"
    if ctx == "quoted":
        if source:
            return "keep", f"{UNDECIDED}: verbatim in code ({source}); keep it only if it quotes code itself, never a comment or docstring (--decisions)"
        return "keep", f"{UNDECIDED}: inside quotation marks; keep a verbatim quotation of code, a paper or a GitHub title, convert any other (--decisions){'; ' + hint if hint else ''}"
    if w in CANCEL_WORDS:
        if word.isupper() and len(word) > 1:
            return "keep", f"{UNDECIDED}: ALL-CAPS {word}: GitHub's GraphQL state (CANCELLED), or emphasis in prose? Read it (--decisions)"
        if literal_cancel(text, pos, word):
            return "keep", "literal status value (the Overtoad's ruling: keep literals)"
        return "convert", "prose (the Overtoad's ruling: convert prose)"
    if w == "analyses":
        role = analyses_role(text, pos, pos + len(word))
        if role == "verb":
            return "convert", "verb before an object"
        if role == "unsure":
            return "keep", f"{UNDECIDED}: after and/or; read it and decide (--decisions)"
        return "keep", "plural noun (American too)"
    if w in ("analogue", "analogues"):
        return "convert", "analog is the American spelling"
    if w in REVIEW_WORDS:
        return "keep", f"{UNDECIDED}: review word without a rule: {REVIEW_WORDS[w]}"
    if ctx == "word-review":
        return "keep", f"{UNDECIDED}: {word} capitalized mid-sentence may be part of a proper name (--decisions)"
    return "convert", ctx


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def americanized(line: str, mapping: dict[str, str]) -> str:
    return WORD_RE.sub(lambda m: match_case(m.group(0), mapping[m.group(0).lower()]) if m.group(0).lower() in mapping else m.group(0), line)


def converted_already(text: str, key: tuple[str, str, str, int], decision: str, mapping: dict[str, str]) -> bool:
    """Whether a convert row's conversion is already in `text`: a line whose line_key matches holds the American form
    at the row's occurrence. Its British hit is gone, so the row matches no hit, yet it is done, not stale (a later run
    over an area an earlier part converted; the 21 one-artifact .txt copies re-run on 2026-11-30)."""
    _path, line_key, word, occurrence = key
    american = mapping.get(word, "").lower()
    if decision != "convert" or not american:
        return False
    for line in text.split("\n"):
        if sha(americanized(line, mapping)) != line_key:
            continue
        seen = [m.group(0).lower() for m in WORD_RE.finditer(line) if m.group(0).lower() in (word, american)]
        if len(seen) >= occurrence and seen[occurrence - 1] == american:
            return True
    return False


def decision_key(path: str, line: str, start: int, word: str, mapping: dict[str, str]) -> tuple[str, str, str, int]:
    """(path, line_key, word, occurrence) that identifies one hit before AND after the sweep converts its line.

    line_key hashes the line with every mapped word in its American form, and the occurrence counts both spellings,
    so converting the line's other words moves neither. An unrelated edit to the line does change the key, and
    `apply` then fails on the unmatched decision instead of falling back to the default."""
    british, american = word.lower(), mapping[word.lower()].lower()
    occurrence = sum(1 for m in WORD_RE.finditer(line) if m.start() <= start and m.group(0).lower() in (british, american))
    return path, sha(americanized(line, mapping)), british, occurrence


def heading_anchors(lines: list[str]) -> list[tuple[int, str]]:
    """(first line index, GitHub anchor) for every ATX and setext heading outside code, with GitHub's -1, -2 suffixes
    for repeats."""
    seen: collections.Counter = collections.Counter()
    out = []
    for idx, text in layout_of(lines).headings:
        base = slug(text)
        n = seen[base]
        seen[base] += 1
        out.append((idx, base if n == 0 else f"{base}-{n}"))
    return out


def render_inline(text: str) -> str:
    """The rendered text of inline Markdown outside code spans: a link keeps its text, an image and a tag drop out,
    emphasis markers and backslash escapes go. A literal `*` would be dropped by the anchor rule anyway."""
    text = IMAGE_RE.sub("", text)
    text = INLINE_LINK_RE.sub(r"\1", text)
    text = REF_LINK_RE.sub(r"\1", text)
    text = AUTOLINK_RE.sub(r"\1", text)
    text = HTML_RE.sub("", text)
    text = text.replace("\\_", "\0").replace("*", "")
    previous = None
    while previous != text:
        previous, text = text, UNDERSCORE_EMPHASIS_RE.sub(r"\2", text)
    return ESCAPE_RE.sub(r"\1", text.replace("\0", "_"))


def heading_text(raw: str) -> str:
    """The text GitHub renders for a heading: the ATX markers and closing sequence dropped, code spans' content kept
    as is (one padding space each side trimmed), everything else through render_inline."""
    text = re.sub(r"^\s{0,3}#{1,6}(?!\S)", "", raw).strip()
    trail = len(text) - len(text.rstrip("#"))
    if trail and (trail == len(text) or text[-trail - 1] in " \t"):
        text = text[:-trail].rstrip()
    parts, pos = [], 0
    for a, b in code_spans(text):
        run = len(text[a:b]) - len(text[a:b].lstrip("`"))
        inner = text[a + run:b - run]
        if inner.startswith(" ") and inner.endswith(" ") and inner.strip():
            inner = inner[1:-1]
        parts += [render_inline(text[pos:a]), inner]
        pos = b
    parts.append(render_inline(text[pos:]))
    return "".join(parts).strip()


def slug(heading_line: str) -> str:
    """GitHub's heading anchor: the rendered text (heading_text) lowercased, every character but a letter, digit,
    underscore, hyphen or space dropped, then each space a hyphen."""
    text = heading_text(heading_line).lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def resolve_link(path: str, target: str) -> tuple[str | None, str]:
    """(repository path, status) for a link target written in `path`. Status is 'local', 'pinned:<ref>' (an absolute
    link to a fixed commit, whose anchor names the heading as it was then, so it must not move) or 'external'."""
    if target.startswith(("http://", "https://")):
        m = GITHUB_FILE_RE.match(target)
        if m is None:
            return None, "external"
        return os.path.normpath(m.group(2)), ("local" if m.group(1) == "main" else f"pinned:{m.group(1)}")
    if not target:
        return path, "local"
    if target.startswith("/"):
        return os.path.normpath(target.lstrip("/")), "local"
    return os.path.normpath(os.path.join(os.path.dirname(path), target)), "local"


def link_anchor_refs(text: str, path: str):
    """Every link in `text` (from `path`) that names an anchor: (anchor start, anchor end, resolved path, anchor,
    status), in text order. Inline links (titled or <>-wrapped too), reference definitions, <a href> and bare
    absolute GitHub URLs."""
    found = {}
    for rx in LINK_REF_RES:
        for m in rx.finditer(text):
            if m.start(2) in found:
                continue
            resolved, status = resolve_link(path, m.group(1))
            if resolved is not None:
                found[m.start(2)] = (m.start(2), m.end(2), resolved, m.group(2), status)
    return [found[k] for k in sorted(found)]


def sibling_target(target: str) -> str | None:
    """The juniper-ml path a sibling checkout's link target names (../juniper-ml/x.md or a GitHub URL), or None."""
    m = GITHUB_FILE_RE.match(target)
    if m is not None:
        return os.path.normpath(m.group(2)) if m.group(1) == "main" else None
    if "juniper-ml/" in target:
        return os.path.normpath(target.split("juniper-ml/", 1)[1])
    return None


def load_pinned(path: Path | None) -> dict[str, str]:
    """{path: what pins its bytes} from a --pinned TSV (columns: path, pinned_by). A pinned document stays
    byte-identical (the Overtoad's ruling of 2026-11-29): its exact bytes are recorded elsewhere, and converting it
    would break the record."""
    if path is None:
        return {}
    pinned = {}
    with path.open(encoding="utf-8") as fh:
        for raw in fh:
            if not raw.strip() or raw.startswith("#") or raw.startswith("path\t"):
                continue
            cols = raw.rstrip("\n").split("\t")
            if len(cols) < 2 or not cols[1].strip():
                raise SystemExit(f"ERROR: bad pinned row: {raw!r}")
            pinned[cols[0]] = cols[1]
    return pinned


def pin_digests(text: str) -> set[str]:
    """The sha256 digests a record may pin a document by: its text as it stands; without its final newline, or
    without every trailing newline (an archiver that pins `read_text()[:-1]`); and its body after a first-line HTML
    comment (an archive header), bare and stripped of trailing newlines."""
    forms = {text, text[:-1] if text.endswith("\n") else text, text.rstrip("\n")}
    first, _, rest = text.partition("\n")
    if first.startswith("<!--") and first.rstrip().endswith("-->"):
        body = rest.lstrip("\n")
        forms |= {body, body.rstrip("\n")}
    return {sha(form) for form in forms}


def hash_pins(repo: Path, texts: dict[str, str]) -> dict[str, list[str]]:
    """{path: the tracked files that record a sha256 of its text (pin_digests), in full or as a prefix of 8 or more
    hex digits in either case}, for the paths of `texts` some other file pins: a SHA256SUMS line, an archive script's
    pin table, a hash a report quotes as what it read ("brief cb99a4a6"). Every tracked text file up to
    PIN_HOLDER_MAX_BYTES is read, except those under a tmp/ directory."""
    by_prefix: dict[str, list[tuple[str, str]]] = collections.defaultdict(list)
    for path, text in texts.items():
        for digest in pin_digests(text):
            by_prefix[digest[:8]].append((path, digest))
    holders: dict[str, set] = collections.defaultdict(set)
    out = subprocess.run(["git", "ls-files", "-z"], cwd=repo, check=True, capture_output=True).stdout
    for name in out.decode("utf-8").split("\0"):
        p = repo / name
        if not name or "tmp" in name.split("/")[:-1] or p.is_symlink() or not p.is_file():
            continue
        try:
            if p.stat().st_size > PIN_HOLDER_MAX_BYTES:
                continue
            data = p.read_bytes()
        except OSError:
            continue
        if b"\0" in data[:8192]:
            continue
        for m in HEX_RUN_RE.finditer(data.decode("utf-8", errors="replace")):
            run = m.group(0).lower()
            for path, digest in by_prefix.get(run[:8], ()):
                if path != name and digest.startswith(run):
                    holders[path].add(name)
    return {path: sorted(names) for path, names in holders.items()}


def tracked_plain_texts(repo: Path, names) -> list[str]:
    """The named tracked plain-text documents (--plain-text), checked: each must be a tracked regular file outside
    any tmp/ directory. The sweep reads Markdown only unless a document is named here (an agent's findings saved as
    .txt because the harness refuses a subagent's .md write)."""
    if not names:
        return []
    out = subprocess.run(["git", "ls-files", "-s", "-z", "--", *names], cwd=repo, check=True, capture_output=True).stdout
    found = {}
    for entry in out.decode("utf-8").split("\0"):
        if entry:
            meta, path = entry.split("\t", 1)
            found[path] = meta.split(" ")[0]
    for name in names:
        if found.get(name) not in ("100644", "100755") or "tmp" in name.split("/")[:-1]:
            raise SystemExit(f"ERROR: --plain-text {name}: not a tracked regular file outside tmp/")
    return list(names)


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


def decide(review_path: Path, picks_path: Path, decisions_path: Path) -> int:
    """Append a decisions row for each pick (path, line, word, occurrence, decision, reason; tab-separated), taking
    its line_key from the one review.tsv or hits.tsv row the pick names. A pick naming no row, or several, fails, as
    does one that contradicts an existing decision; one that repeats an existing decision is skipped."""
    rows: dict[tuple[str, int, str, int], set] = collections.defaultdict(set)
    with review_path.open(encoding="utf-8") as fh:
        header = fh.readline().rstrip("\n").split("\t")
        col = {name: i for i, name in enumerate(header)}
        key_col = col["line_sha"] if "line_sha" in col else col["line_key"]
        for raw in fh:
            c = raw.rstrip("\n").split("\t")
            rows[(c[col["path"]], int(c[col["line"]]), c[col["word"]], int(c[col["occurrence"]]))].add(c[key_col])
    existing = load_decisions(decisions_path) if decisions_path.exists() else {}
    out, bad = [], []
    with picks_path.open(encoding="utf-8") as fh:
        for n, raw in enumerate(fh, 1):
            if not raw.strip() or raw.startswith("#"):
                continue
            c = raw.rstrip("\n").split("\t")
            if len(c) != 6 or c[4] not in ("convert", "keep") or not c[1].isdigit() or not c[3].isdigit():
                bad.append(f"picks line {n}: want path, line, word, occurrence, convert|keep, reason")
                continue
            path, line, word, occurrence, decision, reason = c[0], int(c[1]), c[2], int(c[3]), c[4], c[5]
            keys = rows.get((path, line, word, occurrence), set())
            if len(keys) != 1:
                bad.append(f"picks line {n}: {path}:{line} {word} #{occurrence} names {len(keys)} rows of {review_path.name}")
                continue
            key = (path, next(iter(keys)), word.lower(), occurrence)
            if key in existing:
                if existing[key][0] != decision:
                    bad.append(f"picks line {n}: {path}:{line} {word} is already decided {existing[key][0]}")
                continue
            existing[key] = (decision, reason)
            out.append("\t".join((path, key[1], key[2], str(occurrence), decision, reason)))
    for msg in bad:
        print(f"ERROR: {msg}", file=sys.stderr)
    if bad:
        return 1
    with decisions_path.open("a", encoding="utf-8") as fh:
        for row in out:
            fh.write(row + "\n")
    print(f"appended {len(out)} decision(s) to {decisions_path}")
    return 0


def apply(repo: Path, gb_dict: Path, out: Path, includes: list[str], decisions_path: Path | None, dry_run: bool, sibling_roots=(), require_decided: bool = False, pinned_path: Path | None = None, plain_texts=(), repin=()) -> int:
    mapping = load_mapping(gb_dict)
    decisions = load_decisions(decisions_path)
    pinned = load_pinned(pinned_path)
    used = set()
    files, _links = tracked_markdown(repo)
    documents = files + [p for p in tracked_plain_texts(repo, plain_texts) if p not in files]
    scope = [p for p in documents if in_scope(p, includes)]
    tracked_all = set(subprocess.run(["git", "ls-files", "-z"], cwd=repo, check=True, capture_output=True).stdout.decode("utf-8").split("\0"))
    stale_pins = sorted(p for p in pinned if p not in tracked_all)  # a mistyped row would silently pin nothing
    originals: dict[str, str] = {}
    for path in scope:
        with (repo / path).open(encoding="utf-8", newline="") as fh:
            originals[path] = fh.read()
    corpus = Corpus(repo, sibling_roots)
    literals = code_literals(repo, caps_candidates(originals.values(), mapping))
    changes, reviews, manifest, moved = [], [], [], {}
    undecided = []
    sources: dict = {}
    new_texts: dict[str, str] = {}
    befores: dict[str, str] = {}  # each file apply would change, as it stands (hash_pins reads them)
    withheld = []  # (pinned path, hits the rules would convert, what pins it)
    for path in scope:
        text = originals[path]
        lines = text.split("\n")
        if path in pinned:
            would = sum(1 for h in classify_lines(lines, mapping) if rule_decision(h.ctx, h.word, lines[h.idx], h.start, h.para, h.para_start)[0] == "convert")
            withheld.append((path, would, pinned[path]))
            continue  # byte-identical: neither converted nor reviewed, and none of its hits is UNDECIDED
        new_lines = list(lines)
        per_line: dict[int, list] = collections.defaultdict(list)
        for hit in classify_lines(lines, mapping, corpus):
            idx, start, word, american, ctx = hit.idx, hit.start, hit.word, hit.american, hit.ctx
            key = decision_key(path, lines[idx], start, word, mapping)
            source, hint = quote_source(corpus, sources, hit)
            decision, reason = rule_decision(ctx, word, lines[idx], start, hit.para, hit.para_start, source, hint)
            if key in decisions:
                decision, reason = decisions[key][0], f"decided: {decisions[key][1]}"
                used.add(key)
            elif reason.startswith(UNDECIDED):
                undecided.append((path, idx + 1, word))
            caps = len(word) > 1 and word.isupper() and ctx not in EXCLUDED
            if caps and decision == "convert":
                reason = f"{reason}; ALL-CAPS ({'code also uses ' + word if word in literals else 'not in code'})"
            listed = (caps or ctx in ("quoted", "word-review", "indented", "name", "fence") or (word.lower() in REVIEW_WORDS and ctx not in EXCLUDED)
                      or (ctx == "html" and hit.detail == "HTML comment") or (ctx in ("identifier", "prose") and hit.detail))
            if ctx == "fence" and key not in decisions:
                reason = f"{reason} ({'a prose fence: it may hold juniper-ml prose' if prose_fence(hit.detail) else 'code: only its comments and docstrings are prose'})"
            if listed:
                reviews.append((path, idx + 1, key[1], word, key[3], american, ctx, decision, reason, lines[idx].strip()[:240], hit.detail[:300].replace("\n", " ").replace("\t", " ")))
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
            for (_i_old, a_old), (_i_new, a_new) in zip(heading_anchors(lines), heading_anchors(new_lines)):
                if a_old != a_new:
                    moved[(path, a_old)] = a_new
            new_texts[path] = "\n".join(new_lines)
            befores[path] = text
            manifest.append((path, sha(text), sha(new_texts[path]), len([c for c in changes if c[0] == path])))

    # Rewrite every link that names a moved anchor, in any tracked Markdown file but the protected ones: inline,
    # titled, reference-definition, <a href> and absolute blob/main links. A pinned absolute link, or one in code,
    # is left as it is; one in notes/releases/ or papers/, or in a non-Markdown file, cannot be rewritten and fails.
    link_rows, refused = [], []
    if moved:
        for path in files:
            src = new_texts.get(path)
            if src is None:
                with (repo / path).open(encoding="utf-8", newline="") as fh:
                    src = fh.read()
            refs = [r for r in link_anchor_refs(src, path) if (r[2], r[3]) in moved]
            if not refs:
                continue
            src_layout = layout_of(src.split("\n"))
            parts, pos = [], 0
            for a, b, resolved, anchor, status in refs:
                new = moved[(resolved, anchor)]
                where = src_layout.ctx[src.count("\n", 0, a)]
                if path.startswith(ALWAYS_EXCLUDED) or path in pinned:
                    link_rows.append((path, resolved, anchor, new, f"{'PINNED' if path in pinned else 'PROTECTED'}: may not be edited; not rewritten"))
                    refused.append(path)
                elif status != "local":
                    link_rows.append((path, resolved, anchor, new, f"{status}: left as is"))
                elif where is not None:
                    link_rows.append((path, resolved, anchor, new, f"in {where}: left as is"))
                else:
                    parts += [src[pos:a], new]
                    pos = b
                    link_rows.append((path, resolved, anchor, new, "rewritten" if in_scope(path, includes) else "rewritten (outside the scope: the link only)"))
            if parts:
                fixed = "".join(parts) + src[pos:]
                if path not in new_texts:
                    with (repo / path).open(encoding="utf-8", newline="") as fh:
                        before = fh.read()
                    befores[path] = before
                    manifest.append((path, sha(before), sha(fixed), 0))
                else:
                    manifest = [(p, b, sha(fixed) if p == path else a, n) for p, b, a, n in manifest]
                new_texts[path] = fixed
        for (target, old), new in sorted(moved.items()):
            needle = f"{os.path.basename(target)}#{old}"
            for label, text in corpus.code + corpus.prose:
                if needle not in text or label.startswith("juniper-ml:notes/releases/") or label.startswith("juniper-ml:papers/"):
                    continue  # the protected Markdown was read link by link above
                if label.startswith("juniper-ml:"):
                    link_rows.append((label, target, old, new, "NON-MARKDOWN: not rewritten"))
                    refused.append(label)
                else:
                    link_rows.append((label, target, old, new, "SIBLING CHECKOUT: not rewritten here"))

    out.mkdir(parents=True, exist_ok=True)
    with (out / "changes.tsv").open("w", encoding="utf-8") as fh:
        fh.write("path\tline\tcol\tbritish\tamerican\tcontext\n")
        for row in changes:
            fh.write("\t".join(str(c) for c in row) + "\n")
    with (out / "review.tsv").open("w", encoding="utf-8") as fh:
        fh.write("path\tline\tline_sha\tword\toccurrence\tamerican\tcontext\tdecision\treason\ttext\tdetail\n")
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
    # A file apply would change whose bytes another tracked file pins, and that --pinned does not name, fails the run:
    # converting it would break the record silently.
    unlisted = hash_pins(repo, befores)
    # --repin names a pinned file the Overtoad ruled convert-and-re-pin (the 21 one-artifact .txt copies, 2026-11-30):
    # it converts, and pinned.tsv names each holder whose recorded sha256 the same change must update. A --repin file
    # this run neither changes nor finds pinned, or one --pinned also names, fails the run: a typo would pin nothing.
    repinned = {p: names for p, names in unlisted.items() if p in set(repin)}
    unlisted = {p: names for p, names in unlisted.items() if p not in set(repin)}
    repin_bad = sorted((set(repin) - set(repinned)) | (set(repin) & set(pinned)))
    with (out / "pinned.tsv").open("w", encoding="utf-8") as fh:
        fh.write("path\twould_convert\tpinned_by\n")
        for row in sorted(withheld):
            fh.write("\t".join(str(c) for c in row) + "\n")
        for path, names in sorted(unlisted.items()):
            fh.write(f"{path}\tUNLISTED\t{' '.join(names)}\n")
        for path, names in sorted(repinned.items()):
            fh.write(f"{path}\tREPIN\t{' '.join(names)}\n")
    # A decision for a file outside this run's scope is another part's business, not a stale row; nor is one for a
    # pinned file, which is left as it is, nor a convert row whose conversion the file already holds.
    unused = [k for k in decisions if k not in used and in_scope(k[0], includes) and k[0] not in pinned and not (k[0] in originals and converted_already(originals[k[0]], k, decisions[k][0], mapping))]
    failing = bool(refused or unused or unlisted or stale_pins or repin_bad or (require_decided and undecided))
    if not dry_run and not failing:
        for path, text in new_texts.items():
            with (repo / path).open("w", encoding="utf-8", newline="") as fh:
                fh.write(text)
    by_ctx = collections.Counter(c[5] for c in changes)
    kept = collections.Counter(r[6] for r in reviews if r[7] == "keep")
    print(f"{'DRY RUN: ' if dry_run else ''}in-scope files {len(scope)}; files changed {len(new_texts)}; conversions {len(changes)} {dict(by_ctx)}")
    print(f"sources for quotations: {corpus.stats()}")
    print(f"review hits {len(reviews)}: converted {sum(1 for r in reviews if r[7] == 'convert')}, kept {sum(1 for r in reviews if r[7] == 'keep')} {dict(kept)}")
    print(f"anchors moved {len(moved)}; links rewritten {sum(1 for r in link_rows if r[4].startswith('rewritten'))}; links refused {len(refused)}; links left as is {sum(1 for r in link_rows if 'left as is' in r[4] or 'SIBLING' in r[4])}")
    print(f"ALL-CAPS words that code also uses (kept only inside a joined label, KNOWN_CODE_PHRASES or KNOWN_CODE_WORDS): {sorted(literals) or 'none'}")
    print(f"UNDECIDED hits (kept until a --decisions row settles them): {len(undecided)}")
    print(f"pinned files left byte-identical (--pinned): {len(withheld)} ({sum(r[1] for r in withheld)} hits the rules would convert)")
    if unlisted:
        print(f"ERROR: {len(unlisted)} file(s) this run would change are pinned by another tracked file but not named by --pinned (pinned.tsv): {sorted(unlisted)[:5]}", file=sys.stderr)
    if stale_pins:
        print(f"ERROR: {len(stale_pins)} --pinned row(s) name no tracked file (stale or mistyped): {stale_pins[:5]}", file=sys.stderr)
    if repinned:
        holders = sorted({name for names in repinned.values() for name in names})
        print(f"re-pinned (--repin): {len(repinned)} pinned file(s) convert; update the sha256 each of these records: {holders}")
    if repin_bad:
        print(f"ERROR: {len(repin_bad)} --repin path(s) this run does not change, finds no pin of, or --pinned also names: {repin_bad[:5]}", file=sys.stderr)
    if unused:
        # A keep decision that no longer matches would silently fall back to its default, so this fails.
        print(f"ERROR: {len(unused)} --decisions row(s) for in-scope files matched no hit (stale or mistyped): {unused[:5]}", file=sys.stderr)
    if refused:
        print(f"ERROR: {len(refused)} link(s) to a moved anchor cannot be rewritten (anchors.tsv): {sorted(set(refused))[:5]}", file=sys.stderr)
    if require_decided and undecided:
        print(f"ERROR: --require-decided: {len(undecided)} UNDECIDED hit(s), first {undecided[:5]}", file=sys.stderr)
    if failing and not dry_run:
        print("ERROR: nothing written: the run failed before its write", file=sys.stderr)
    return 1 if failing else 0


def suspects_in(text: str, mapping: dict[str, str], words: collections.Counter | None = None) -> collections.Counter:
    """British-looking words in prose (outside code, front matter, link targets, tags and HTML comments) that neither
    the mapping nor SUSPECT_ALLOW covers. `words`, when given, also counts every prose word (counterpart_suspects)."""
    found: collections.Counter = collections.Counter()
    lines = text.split("\n")
    lay = layout_of(lines)
    by_line, _para_of = block_spans(lines, lay)
    for idx, line in enumerate(lines):
        if lay.ctx[idx] is not None:
            continue
        chars = list(line)
        for a, b, kind, _detail, _around in by_line.get(idx, ()):
            if kind in ("code", "url", "html"):
                chars[a:b] = " " * (b - a)
        for m in WORD_RE.finditer("".join(chars)):
            w = m.group(0).lower()
            if words is not None:
                words[w] += 1
            if w in mapping or w in SUSPECT_ALLOW or len(w) < 5:
                continue
            if SUSPECT_RE.match(w):
                found[w] += 1
    return found


def counterpart_suspects(words: collections.Counter, mapping: dict[str, str]) -> collections.Counter:
    """-ant and -ence words whose American counterpart (-ent, -ense) also appears in the scanned prose: dependant
    beside dependent, defence beside defense. Both forms can be right; each is listed for a reader to judge."""
    found: collections.Counter = collections.Counter()
    for w, count in words.items():
        if w in mapping or w in SUSPECT_ALLOW or len(w) < 5:
            continue
        for gb, us in COUNTERPART_ENDINGS:
            if w.endswith(gb) and w[: -len(gb)] + us in words:
                found[w] += count
                break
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


def scan(repo: Path, gb_dict: Path, out: Path, includes: list[str], sibling_roots: list[Path], decisions_path: Path | None = None, pinned_path: Path | None = None, plain_texts=()) -> int:
    mapping = load_mapping(gb_dict)
    decisions = load_decisions(decisions_path)
    pinned = load_pinned(pinned_path)
    files, links = tracked_markdown(repo)
    files = files + [p for p in tracked_plain_texts(repo, plain_texts) if p not in files]
    if includes:
        files = [p for p in files if in_scope(p, includes)]
    corpus = Corpus(repo, sibling_roots)
    texts: dict[str, str] = {}
    rows = []
    suspects: collections.Counter = collections.Counter()
    suspect_files: dict[str, set] = collections.defaultdict(set)
    words: collections.Counter = collections.Counter()
    sources: dict = {}
    converts: dict[str, dict[int, list]] = collections.defaultdict(lambda: collections.defaultdict(list))
    for path in files:
        try:
            with (repo / path).open(encoding="utf-8") as fh:
                texts[path] = fh.read()
        except (OSError, UnicodeDecodeError) as exc:
            print(f"WARN unreadable {path}: {exc}", file=sys.stderr)
    for path, text in texts.items():
        lines = text.split("\n")
        for hit in classify_lines(lines, mapping, corpus):
            key = decision_key(path, lines[hit.idx], hit.start, hit.word, mapping)
            source, hint = quote_source(corpus, sources, hit)
            decision, reason = rule_decision(hit.ctx, hit.word, lines[hit.idx], hit.start, hit.para, hit.para_start, source, hint)
            if key in decisions:
                decision, reason = decisions[key][0], f"decided: {decisions[key][1]}"
            if path in pinned:
                decision, reason = "keep", f"pinned (left byte-identical): {pinned[path]}"
            rows.append((path, hit.idx + 1, hit.start + 1, hit.word, hit.american, hit.ctx, decision, lines[hit.idx], key[1], key[3], reason, hit.detail))
            if decision == "convert":
                converts[path][hit.idx].append((hit.start, hit.word, hit.american))
        file_words: collections.Counter = collections.Counter()
        s = suspects_in(text, mapping, file_words)
        suspects.update(s)
        for w in s:
            suspect_files[w].add(path)
        words.update(file_words)
        for w in file_words:
            if w.endswith(tuple(gb for gb, _us in COUNTERPART_ENDINGS)):
                suspect_files[w].add(path)
    for w, count in counterpart_suspects(words, mapping).items():
        suspects[w] += count

    anchors = {}
    for path, text in texts.items():
        lines = text.split("\n")
        conv = list(lines)  # the file as apply would write it: only the hits it converts (no code span in a heading)
        for i, found in converts[path].items():
            for start, word, american in sorted(found, reverse=True):
                conv[i] = conv[i][:start] + american + conv[i][start + len(word):]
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
            for _a, _b, resolved, anchor, _status in link_anchor_refs(text, path):
                if (resolved, anchor) in anchors:
                    inbound[(resolved, anchor)].append(f"juniper-ml:{path}")
        for root in sibling_roots:
            for p, text in markdown_texts_under(root):
                for rx in LINK_REF_RES:
                    for m in rx.finditer(text):
                        tail = sibling_target(m.group(1))
                        if tail is not None and (tail, m.group(2)) in anchors:
                            inbound[(tail, m.group(2))].append(f"{root.name}:{p.relative_to(root)}")

    out.mkdir(parents=True, exist_ok=True)
    with (out / "hits.tsv").open("w", encoding="utf-8") as fh:
        fh.write("path\tline\tcol\tword\tamerican\tcontext\tdecision\tcategory\tline_key\toccurrence\ttext\treason\tdetail\n")
        for path, n, col, word, american, ctx, decision, line, line_key, occurrence, reason, detail in rows:
            clean_detail = detail[:300].replace("\n", " ").replace("\t", " ")
            fh.write(f"{path}\t{n}\t{col}\t{word}\t{american}\t{ctx}\t{decision}\t{category_of(path)}\t{line_key}\t{occurrence}\t{line.strip()[:300]}\t{reason}\t{clean_detail}\n")
    with (out / "suspects.tsv").open("w", encoding="utf-8") as fh:
        fh.write("word\tcount\tfiles\texample_file\n")
        for w, c in suspects.most_common():
            fh.write(f"{w}\t{c}\t{len(suspect_files[w])}\t{sorted(suspect_files[w])[0] if suspect_files[w] else '?'}\n")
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
    undecided = sum(1 for r in rows if r[10].startswith(UNDECIDED))
    review_words = collections.Counter(r[3].lower() for r in rows if r[5] == "word-review")
    by_word = collections.Counter(r[3].lower() for r in rows if r[5] not in EXCLUDED)
    linked = {k: v for k, v in inbound.items() if v}
    sib_links = sum(1 for v in inbound.values() for ref in v if not ref.startswith("juniper-ml:"))

    lines_out = [
        "# British-spelling inventory",
        "",
        f"Tracked Markdown files scanned: {len(files)} (tracked symlinks skipped: {len(links)}); files with at least one hit: {len({r[0] for r in rows})}; hits: {len(rows)}.",
        f"Decisions (rules, then --decisions): {dict(by_decision)}; UNDECIDED: {undecided}.",
        f"Sources for quotations: {corpus.stats()}.",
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


def verify(repo: Path, gb_dict: Path, base: str, pinned_path: Path | None = None) -> int:
    """Prove the working tree's diff against BASE is nothing but mapped respellings (anchors included), in every
    Markdown file and every .txt file (a --plain-text document's).

    Reads `git diff --word-diff=porcelain` and pairs each removed run with the added run that follows it. Both runs
    are split into words; they must have the same words in the same order except where a British word became its
    mapped American form with the same case. Anything else (a deleted word, an unmapped change, a changed number) is
    printed and fails the check."""
    mapping = load_mapping(gb_dict)
    proc = subprocess.run(["git", "diff", "--word-diff=porcelain", "--word-diff-regex=[A-Za-z0-9_#-]+", base, "--", "*.md", "*.markdown", "*.txt"], cwd=repo, capture_output=True, text=True, check=True)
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
    pinned = sorted(load_pinned(pinned_path))
    touched = subprocess.run(["git", "diff", "--name-only", base, "--", *pinned], cwd=repo, capture_output=True, text=True, check=True).stdout.split() if pinned else []
    for name in touched:
        bad.append((name, "a pinned file changed", "(--pinned: it must stay byte-identical)"))
    total = sum(pairs.values())
    print(f"mapped respellings in the diff: {total} ({len(pairs)} distinct pairs); unexplained changes: {len(bad)}{f'; pinned files checked unchanged: {len(pinned) - len(touched)} of {len(pinned)}' if pinned else ''}")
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
    p_verify.add_argument("--pinned", type=Path, help="TSV of documents that must be unchanged against the base (path, pinned_by)")
    p_decide = sub.add_parser("decide", help="append decisions for picked review rows")
    p_decide.add_argument("--review", type=Path, required=True, help="a review.tsv (apply) or hits.tsv (scan)")
    p_decide.add_argument("--picks", type=Path, required=True, help="TSV: path, line, word, occurrence, convert|keep, reason")
    p_decide.add_argument("--decisions", type=Path, required=True, help="the decisions TSV to append to")
    for name in ("scan", "apply"):
        p = sub.add_parser(name)
        p.add_argument("--gb-dict", type=Path, required=True, help="codespell's dictionary_en-GB_to_en-US.txt")
        p.add_argument("--out", type=Path, required=True, help="report directory (under the repo's tmp/)")
        p.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2], help="checkout to work on")
        p.add_argument("--include", action="append", default=[], help="path prefix in scope (repeatable)")
        p.add_argument("--decisions", type=Path, help="TSV of per-hit overrides (path, line_key, word, occurrence, decision, reason)")
        p.add_argument("--sibling-root", type=Path, action="append", default=[], help="another checkout to read, never write: a source a quotation may copy, and (scan) a home of links to moved anchors")
        p.add_argument("--pinned", type=Path, help="TSV of documents to leave byte-identical (path, pinned_by): their exact bytes are pinned elsewhere")
        p.add_argument("--plain-text", action="append", default=[], help="a tracked text file of any type (.txt, .tsv, .md.in) to read as a Markdown document too (repeatable)")
        if name == "apply":
            p.add_argument("--dry-run", action="store_true", help="write the reports, change no document")
            p.add_argument("--require-decided", action="store_true", help="fail when any hit is UNDECIDED (a quotation or review word no rule or --decisions row settles)")
            p.add_argument("--repin", action="append", default=[], help="a pinned document the Overtoad ruled convert-and-re-pin: converted although another tracked file records its sha256; pinned.tsv names each holder to update (repeatable)")
    args = parser.parse_args(argv)
    if args.verb == "decide":
        return decide(args.review, args.picks, args.decisions)
    if not args.gb_dict.is_file():
        print(f"ERROR: no dictionary at {args.gb_dict}", file=sys.stderr)
        return 2
    if args.verb == "verify":
        return verify(args.repo.resolve(), args.gb_dict, args.base, args.pinned)
    roots = [p.resolve() for p in args.sibling_root]
    if args.verb == "scan":
        return scan(args.repo.resolve(), args.gb_dict, args.out, args.include, roots, args.decisions, args.pinned, args.plain_text)
    if not args.include:
        print("ERROR: apply needs at least one --include", file=sys.stderr)
        return 2
    return apply(args.repo.resolve(), args.gb_dict, args.out, args.include, args.decisions, args.dry_run, roots, args.require_decided, args.pinned, args.plain_text, args.repin)


if __name__ == "__main__":
    sys.exit(main())
