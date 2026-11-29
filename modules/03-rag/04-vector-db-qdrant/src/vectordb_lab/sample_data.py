"""The six documents used in the filtering walkthrough."""

from .store import Document

DOCUMENTS = [
    Document(
        1,
        "Dogs are loyal and friendly domestic animals.",
        {"category": "animal", "role": "public"},
    ),
    Document(
        2,
        "Cats are independent and curious creatures.",
        {"category": "animal", "role": "public"},
    ),
    Document(
        3,
        "Quantum computing uses qubits to perform complex calculations.",
        {"category": "technology", "role": "admin"},
    ),
    Document(
        4,
        "Machine learning enables computers to learn from data.",
        {"category": "technology", "role": "public"},
    ),
    Document(
        5,
        "The Milky Way galaxy contains over 200 billion stars.",
        {"category": "science", "role": "public"},
    ),
    Document(
        6,
        "Nuclear fusion is the process powering the sun.",
        {"category": "science", "role": "admin"},
    ),
]
