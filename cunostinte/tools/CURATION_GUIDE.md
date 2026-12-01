# Curation guide for chapter `INDEX.md` files

A curator (human or agent) reads a chapter and writes compact notes; `tools/curate.py write` turns them into the
chapter's `INDEX.md`, and `tools/build_indexes.py` builds the course indexes, root `INDEX.md`, glossary and search
list from these. Goal: an agent that searches or lands on the index gets the answer **from a fact line alone**, or
knows exactly which single leaf to open.

## Steps

1. `python tools/curate.py digest met/10` (long chapters: `--from 3 --to 5`). Read **every leaf completely**; output over
   ~25 KB may be truncated by your shell, so redirect it to a file and read that in parts.
2. Write notes to a UTF-8 file (never a heredoc with `$`), then `python tools/curate.py write < notes.txt`.
3. `python tools/curate.py check met/10` lists facts whose numbers do not occur in the cited leaf. Fix or justify each.

## Notes format (one item per line, no line breaks inside an item, no `|` except where shown)

    @ met/10
    S summary
    F 02 fact
    L 02 what the leaf covers || keyword, keyword, ...
    T 02 Romanian term | english term; ABBR | definition

- **S** (one line, max 70 words, Romanian): topics of the chapter and the questions it answers.
- **F** facts, in leaf order. Cover **every distinct topic, section, list, table and procedure** of the leaf, not only its
  highlights: about one fact per 600-900 characters of text, at least one per heading. Rules of a good fact:
  - **Self-contained**: name the subject in the fact itself. Not „Se reduce cu 10%”, but „Distanța de decolare se reduce
    cu 10% …”. A reader sees the line alone, without its heading.
  - States the relation, not the topic: cause → effect, direction (crește/scade, stânga/dreapta), condition, exception, who decides,
    what is forbidden. „Se discută efectele vântului” is useless.
  - Exact: copy numbers, units, limits, formulas, abbreviations, frequencies. Keep short lists and procedures whole and in order
    (one fact up to ~350 characters).
  - Uses the course's terms, plus the usual synonym or English abbreviation in parentheses when the text uses a rare one
    (e.g. „viteza limită (angajare, stall)”).
  - Nothing that is not in the leaf: no general knowledge. Where the source contradicts itself or is garbled: `[source unclear]`
    and say what it says.
- **L** one per leaf: 1-2 Romanian sentences naming all its topics (mention tables, worked examples, review questions), then 8-18 keywords
  mixing Romanian terms, synonyms, English terms, abbreviations.
- **T** terms that the chapter defines or explains: definition max 25 words. No parentheses inside the term. None for bibliographies.

Facts and definitions in Romanian with diacritics. Review questions: do not answer them with your own knowledge; if the leaf
states the answer, it should already be a fact.
