"""Data structures passed between CodeLens components."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SourceFile:
    """A source file loaded from an indexed repository."""

    path: Path
    relative_path: Path
    language: str
    text: str


@dataclass(frozen=True)
class CodeChunk:
    """A searchable, citation-ready span of code."""

    text: str
    path: str
    language: str
    start_line: int
    end_line: int

