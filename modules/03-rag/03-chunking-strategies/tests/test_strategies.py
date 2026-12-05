import json
from pathlib import Path

import pytest
from chunking_lab import (
    BagOfWordsEncoder,
    chunk_fixed_words,
    chunk_parent_child,
    chunk_recursive,
    chunk_sections,
    chunk_semantic,
    chunk_sentence_window,
    parse_sections,
    split_sentences,
    word_count,
)

DATA = Path(__file__).parent.parent / "data"
TEXT = (DATA / "northwind_ops_handbook.md").read_text(encoding="utf-8")

TWO_SECTIONS = """## One

Alpha sentence one. Alpha sentence two. Alpha sentence three.

## Two

Beta sentence one. Beta sentence two.
"""


# ------------------------------------------------------------------ sentences


def test_split_sentences_basic_and_decimals():
    assert split_sentences("It is 3.5 days. Is it? Yes!") == ["It is 3.5 days.", "Is it?", "Yes!"]


def test_split_sentences_respects_paragraphs_and_empties():
    assert split_sentences("One.\n\nTwo.") == ["One.", "Two."]
    assert split_sentences("  \n ") == []


# ------------------------------------------------------------------ fixed


def test_fixed_respects_size_and_covers_all_words_in_order():
    text = " ".join(f"w{i}" for i in range(23))
    chunks = chunk_fixed_words(text, size=5)
    assert all(word_count(c.text) <= 5 for c in chunks)
    assert " ".join(c.text for c in chunks).split() == text.split()


def test_fixed_overlap_repeats_the_tail():
    text = " ".join(f"w{i}" for i in range(20))
    a, b = chunk_fixed_words(text, size=8, overlap=3)[:2]
    assert a.text.split()[-3:] == b.text.split()[:3]


@pytest.mark.parametrize("size,overlap", [(0, 0), (5, 5), (5, -1)])
def test_fixed_rejects_bad_parameters(size, overlap):
    with pytest.raises(ValueError):
        chunk_fixed_words("a b c", size=size, overlap=overlap)


# ------------------------------------------------------------------ recursive


def test_recursive_respects_size_and_preserves_every_word_in_order():
    chunks = chunk_recursive(TEXT, size=50)
    assert all(word_count(c.text) <= 50 for c in chunks)
    assert " ".join(c.text for c in chunks).split() == TEXT.split()


def test_recursive_prefers_paragraph_boundaries():
    p1 = " ".join(f"alpha{i}" for i in range(30)) + "."
    p2 = " ".join(f"beta{i}" for i in range(30)) + "."
    chunks = chunk_recursive(f"{p1}\n\n{p2}", size=40)
    assert [c.text for c in chunks] == [p1, p2]


def test_recursive_handles_one_long_line_without_separators():
    text = " ".join(f"w{i}" for i in range(95))
    chunks = chunk_recursive(text, size=20)
    assert all(word_count(c.text) <= 20 for c in chunks)
    assert " ".join(c.text for c in chunks).split() == text.split()


# ------------------------------------------------------------------ sections


def test_sections_never_cross_a_heading_and_carry_the_path():
    chunks = chunk_sections(TWO_SECTIONS, size=4)
    bodies = {s.path: s.body.split() for s in parse_sections(TWO_SECTIONS)}
    for c in chunks:
        words = c.text.split()
        body = bodies[c.section]
        assert any(body[i : i + len(words)] == words for i in range(len(body)))


def test_header_changes_only_the_embedded_text():
    plain = chunk_sections(TWO_SECTIONS, size=50)
    headed = chunk_sections(TWO_SECTIONS, size=50, header=True)
    assert [c.text for c in plain] == [c.text for c in headed]
    assert all(c.embed_text is None for c in plain)
    assert all(c.embed_text.startswith(c.section) for c in headed)


# ------------------------------------------------------------------ sentence window


def test_sentence_window_embeds_one_sentence_and_shows_its_neighbours():
    chunks = chunk_sentence_window(TWO_SECTIONS, window=1)
    middle = next(c for c in chunks if c.text == "Alpha sentence two.")
    assert middle.context == "Alpha sentence one. Alpha sentence two. Alpha sentence three."
    first = chunks[0]
    assert first.context == "Alpha sentence one. Alpha sentence two."


def test_sentence_window_zero_means_context_equals_text():
    assert all(c.context == c.text for c in chunk_sentence_window(TWO_SECTIONS, window=0))


def test_sentence_window_never_reaches_into_another_section():
    for c in chunk_sentence_window(TWO_SECTIONS, window=3):
        assert ("Alpha" in c.context) != ("Beta" in c.context)


def test_sentence_window_rejects_negative_window():
    with pytest.raises(ValueError):
        chunk_sentence_window(TWO_SECTIONS, window=-1)


# ------------------------------------------------------------------ parent-child


def test_parent_child_embeds_small_children_but_shows_the_whole_section():
    chunks = chunk_parent_child(TEXT, child_size=20)
    bodies = {s.path: s.body for s in parse_sections(TEXT)}
    assert all(word_count(c.text) <= 20 for c in chunks)
    assert all(c.context == bodies[c.section] for c in chunks)


# ------------------------------------------------------------------ semantic


TWO_TOPICS = (
    "Annual leave days accrue monthly. Leave days carry forward each year. "
    "Leave requests need approval. "
    "Laptop encryption is mandatory. Laptop passwords use the manager. "
    "Laptop devices must be reported."
)


def _fit(text):
    sents = split_sentences(text)
    return BagOfWordsEncoder().fit(sents)


def test_semantic_breaks_between_topics():
    chunks = chunk_semantic(TWO_TOPICS, _fit(TWO_TOPICS), percentile=20, max_words=100)
    assert len(chunks) == 2
    assert "leave" in chunks[0].text.lower() and "laptop" not in chunks[0].text.lower()
    assert "laptop" in chunks[1].text.lower()


def test_semantic_max_words_forces_breaks():
    chunks = chunk_semantic(TWO_TOPICS, _fit(TWO_TOPICS), percentile=0, max_words=8)
    assert len(chunks) > 2
    assert all(word_count(c.text) <= 8 + 8 for c in chunks)  # a single long sentence may exceed


def test_semantic_keeps_every_sentence_in_order():
    chunks = chunk_semantic(TWO_TOPICS, _fit(TWO_TOPICS), percentile=30, max_words=100)
    assert " ".join(c.text for c in chunks).split() == TWO_TOPICS.split()


def test_semantic_on_empty_text_gives_no_chunks():
    assert chunk_semantic("", BagOfWordsEncoder().fit(["x"])) == []


# ------------------------------------------------------------------ all strategies


def _all_strategies():
    enc = BagOfWordsEncoder().fit(split_sentences(TEXT))
    return {
        "fixed": chunk_fixed_words(TEXT, 70),
        "fixed_overlap": chunk_fixed_words(TEXT, 70, 15),
        "recursive": chunk_recursive(TEXT, 70),
        "sentence_window": chunk_sentence_window(TEXT, 1),
        "sections": chunk_sections(TEXT, 60),
        "sections_header": chunk_sections(TEXT, 60, header=True),
        "parent_child": chunk_parent_child(TEXT, 40),
        "semantic": chunk_semantic(TEXT, enc, 25, 120),
    }


@pytest.mark.parametrize("name", list(_all_strategies()))
def test_no_strategy_loses_body_text_or_returns_empty_chunks(name):
    chunks = _all_strategies()[name]
    body_words = {w for s in parse_sections(TEXT) for w in s.body.split()}
    chunk_words = {w for c in chunks for w in c.text.split()}
    assert body_words <= chunk_words
    assert [c.id for c in chunks] == list(range(len(chunks)))
    assert all(c.text.strip() for c in chunks)


def test_golden_set_section_labels_match_the_parser():
    questions = json.loads((DATA / "questions.json").read_text(encoding="utf-8"))
    sections = parse_sections(TEXT)
    for q in questions:
        fact = " ".join(q["fact"].split()).lower()
        holders = [s for s in sections if fact in " ".join(s.body.split()).lower()]
        assert any(s.path.endswith(q["section"]) for s in holders), q["question"]
