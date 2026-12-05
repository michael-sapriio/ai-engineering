from chunking_lab import parse_sections

DOC = """# Title

intro words

## Alpha

alpha body

### Alpha child

child body

## Beta

beta body
"""


def test_sections_have_nested_paths_and_levels():
    secs = parse_sections(DOC)
    assert [(s.path, s.level) for s in secs] == [
        ("Title", 1),
        ("Title > Alpha", 2),
        ("Title > Alpha > Alpha child", 3),
        ("Title > Beta", 2),
    ]


def test_heading_lines_are_not_part_of_the_body():
    assert all("#" not in s.body for s in parse_sections(DOC))


def test_sibling_heading_pops_the_stack():
    beta = parse_sections(DOC)[-1]
    assert "Alpha" not in beta.path


def test_text_before_the_first_heading_is_a_preamble_section():
    secs = parse_sections("loose words\n\n# Real\n\nbody")
    assert secs[0].path == "(preamble)" and secs[0].body == "loose words"


def test_headings_inside_code_fences_are_not_headings():
    doc = "## Runbook\n\n```bash\n# a shell comment\nls -la\n```\n\nafter"
    secs = parse_sections(doc)
    assert len(secs) == 1
    assert "# a shell comment" in secs[0].body


def test_empty_sections_are_skipped():
    assert [s.path for s in parse_sections("# A\n\n# B\n\ntext")] == ["B"]
