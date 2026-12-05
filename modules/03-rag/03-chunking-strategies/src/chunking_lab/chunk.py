from __future__ import annotations

from dataclasses import dataclass


def word_count(text: str) -> int:
    return len(text.split())


@dataclass(frozen=True)
class Chunk:
    """One retrievable unit.

    Three texts can differ, and the differences are what several strategies are about:
      * `text`       the passage that is stored and retrieved
      * `embed_text` what is actually embedded (defaults to `text`), e.g. text with a section header
      * `context`    what the model is shown if this chunk is retrieved (defaults to `text`),
                     e.g. the whole surrounding section
    """

    id: int
    text: str
    section: str | None = None
    embed_text: str | None = None
    context: str | None = None

    @property
    def to_embed(self) -> str:
        return self.embed_text or self.text

    @property
    def to_show(self) -> str:
        return self.context or self.text
