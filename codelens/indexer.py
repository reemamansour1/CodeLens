"""Create and persist local semantic-search indexes."""

import json
from pathlib import Path

from .chunker import chunk_source_files
from .models import CodeChunk
from .repo_loader import load_source_files

DEFAULT_INDEX_PATH = Path("data/index.json")
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"


def build_index(
    repository_path: Path,
    index_path: Path = DEFAULT_INDEX_PATH,
    chunk_lines: int = 80,
    include_generated: bool = False,
) -> int:
    """Embed code chunks from a repository and save their vectors locally."""
    source_files = load_source_files(repository_path, include_generated)
    chunks = chunk_source_files(source_files, chunk_lines)
    embeddings = embed_texts([chunk.text for chunk in chunks])

    index_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "repository": str(repository_path.expanduser().resolve()),
        "embedding_model": EMBEDDING_MODEL_NAME,
        "include_generated": include_generated,
        "chunks": [_serialize_chunk(chunk, embedding) for chunk, embedding in zip(chunks, embeddings)],
    }
    index_path.write_text(json.dumps(payload), encoding="utf-8")
    return len(chunks)


def index_matches_repository(
    repository_path: Path, index_path: Path = DEFAULT_INDEX_PATH, include_generated: bool = False
) -> bool:
    """Return whether an existing index was created for the requested repository."""
    if not index_path.is_file():
        return False
    try:
        payload = json.loads(index_path.read_text(encoding="utf-8"))
        return (
            payload.get("repository") == str(repository_path.expanduser().resolve())
            and payload.get("include_generated") is include_generated
        )
    except (json.JSONDecodeError, OSError):
        return False


def embed_texts(texts: list[str], local_files_only: bool = False) -> list[list[float]]:
    """Create normalized vectors using a model that runs on the local machine."""
    if not texts:
        return []
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as error:
        raise RuntimeError("Install dependencies first: pip install -r requirements.txt") from error

    # Indexing can download the model on first setup. Searches use the cached copy so
    # asking a question never depends on the network.
    model = SentenceTransformer(EMBEDDING_MODEL_NAME, local_files_only=local_files_only)
    vectors = model.encode(texts, normalize_embeddings=True)
    return vectors.tolist()


def _serialize_chunk(chunk: CodeChunk, embedding: list[float]) -> dict[str, object]:
    return {
        "text": chunk.text,
        "path": chunk.path,
        "language": chunk.language,
        "start_line": chunk.start_line,
        "end_line": chunk.end_line,
        "embedding": embedding,
    }
