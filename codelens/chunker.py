"""Turn source files into small, citation-ready line chunks."""

from .models import CodeChunk, SourceFile


def chunk_source_file(source_file: SourceFile, chunk_lines: int = 80) -> list[CodeChunk]:
    """Split one source file into non-empty chunks of at most ``chunk_lines`` lines."""
    if chunk_lines < 1:
        raise ValueError("chunk_lines must be at least 1")

    lines = source_file.text.splitlines()
    chunks: list[CodeChunk] = []
    for offset in range(0, len(lines), chunk_lines):
        chunk = lines[offset : offset + chunk_lines]
        if not any(line.strip() for line in chunk):
            continue
        chunks.append(
            CodeChunk(
                text="\n".join(chunk),
                path=str(source_file.relative_path),
                language=source_file.language,
                start_line=offset + 1,
                end_line=offset + len(chunk),
            )
        )
    return chunks


def chunk_source_files(source_files: list[SourceFile], chunk_lines: int = 80) -> list[CodeChunk]:
    """Chunk a collection of source files in deterministic order."""
    return [chunk for source_file in source_files for chunk in chunk_source_file(source_file, chunk_lines)]

