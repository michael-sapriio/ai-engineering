"""Split a markdown document into sections with their heading path.

Headings inside fenced code blocks are NOT headings: a `# comment` in a shell listing must not
start a new section.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

_HEADING = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
_FENCE = re.compile(r"^\s*(```|~~~)")


@dataclass(frozen=True)
class Section:
    path: str  # for example "Travel Policy > Booking"
    level: int
    body: str  # the section's own text, heading line excluded


def parse_sections(text: str) -> list[Section]:
    raw: list[tuple[str, int, list[str]]] = [("(preamble)", 0, [])]
    stack: list[tuple[int, str]] = []
    in_fence = False
    for line in text.splitlines():
        if _FENCE.match(line):
            in_fence = not in_fence
            raw[-1][2].append(line)
            continue
        match = None if in_fence else _HEADING.match(line.strip())
        if match:
            level, title = len(match.group(1)), match.group(2)
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level, title))
            raw.append((" > ".join(t for _, t in stack), level, []))
        else:
            raw[-1][2].append(line)
    sections = []
    for path, level, lines in raw:
        body = "\n".join(lines).strip()
        if body:
            sections.append(Section(path=path, level=level, body=body))
    return sections
