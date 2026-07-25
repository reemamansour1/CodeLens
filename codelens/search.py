"""Search a CodeLens index with cosine similarity."""

import json
import math
from dataclasses import dataclass
from pathlib import Path

from .indexer import DEFAULT_INDEX_PATH, embed_texts
from .models import CodeChunk


@dataclass(frozen=True)
class SearchResult:
    chunk: CodeChunk
    score: float


def search_index(question: str, index_path: Path = DEFAULT_INDEX_PATH, limit: int = 5) -> list[SearchResult]:
    """Return the chunks most semantically similar to a natural-language question."""
    if not question.strip():
        raise ValueError("question cannot be empty")
    if limit < 1:
        raise ValueError("limit must be at least 1")
    if not index_path.is_file():
        raise ValueError(f"No index at {index_path}. Run the index command first.")

    payload = json.loads(index_path.read_text(encoding="utf-8"))
    question_embedding = embed_texts([question], local_files_only=True)[0]
    results = [
        SearchResult(chunk=_deserialize_chunk(item), score=cosine_similarity(question_embedding, item["embedding"]))
        for item in payload["chunks"]
    ]
    return sorted(results, key=lambda result: result.score, reverse=True)[:limit]


def cosine_similarity(first: list[float], second: list[float]) -> float:
    """Compare two embeddings: 1 is very similar and -1 is opposite."""
    if len(first) != len(second):
        raise ValueError("embeddings must have the same dimensions")
    first_size = math.sqrt(sum(value * value for value in first))
    second_size = math.sqrt(sum(value * value for value in second))
    if first_size == 0 or second_size == 0:
        return 0.0
    return sum(left * right for left, right in zip(first, second)) / (first_size * second_size)


def _deserialize_chunk(item: dict[str, object]) -> CodeChunk:
    return CodeChunk(
        text=str(item["text"]),
        path=str(item["path"]),
        language=str(item["language"]),
        start_line=int(item["start_line"]),
        end_line=int(item["end_line"]),
    )
