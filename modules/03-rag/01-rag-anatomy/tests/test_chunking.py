import pytest
from rag_anatomy import chunk_by_section, chunk_fixed_words

DOC = """# Title

Intro words here.

## Alpha

one two three four five six seven eight nine ten

## Beta

red green blue yellow orange purple
"""


def test_fixed_chunks_respect_size_and_cover_all_words_in_order():
    text = " ".join(f"w{i}" for i in range(23))
    chunks = chunk_fixed_words(text, size=5)
    assert all(len(c.text.split()) <= 5 for c in chunks)
    assert " ".join(c.text for c in chunks).split() == text.split()
    assert [c.index for c in chunks] == list(range(len(chunks)))


def test_overlap_repeats_the_tail_of_the_previous_chunk():
    text = " ".join(f"w{i}" for i in range(20))
    a, b = chunk_fixed_words(text, size=8, overlap=3)[:2]
    assert a.text.split()[-3:] == b.text.split()[:3]


def test_no_trailing_chunk_made_only_of_overlap():
    chunks = chunk_fixed_words(" ".join(f"w{i}" for i in range(10)), size=10, overlap=4)
    assert len(chunks) == 1


def test_empty_text_gives_no_chunks():
    assert chunk_fixed_words("") == []
    assert chunk_by_section("   \n  ") == []


@pytest.mark.parametrize("size,overlap", [(0, 0), (5, 5), (5, -1), (5, 9)])
def test_invalid_size_or_overlap_is_rejected(size, overlap):
    with pytest.raises(ValueError):
        chunk_fixed_words("a b c", size=size, overlap=overlap)


def test_section_chunks_carry_their_section_and_strip_heading_marks():
    chunks = chunk_by_section(DOC, size=4)
    assert {c.section for c in chunks} == {"Title", "Alpha", "Beta"}
    assert not any("#" in c.text for c in chunks)


def test_section_chunks_never_cross_a_heading():
    chunks = chunk_by_section(DOC, size=4, overlap=1)
    body = {
        "Alpha": "one two three four five six seven eight nine ten".split(),
        "Beta": "red green blue yellow orange purple".split(),
    }
    for c in chunks:
        if c.section in body:
            words = c.text.split()
            assert body[c.section][c.start_word : c.start_word + len(words)] == words


def test_section_chunk_indexes_are_global_and_sequential():
    chunks = chunk_by_section(DOC, size=4)
    assert [c.index for c in chunks] == list(range(len(chunks)))
