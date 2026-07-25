"""Discover and load source files while avoiding generated/vendor directories."""

from pathlib import Path

from .models import SourceFile

SUPPORTED_EXTENSIONS = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".java": "java",
    ".go": "go",
    ".rs": "rust",
    ".rb": "ruby",
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".cs": "csharp",
    ".md": "markdown",
}

IGNORED_DIRECTORIES = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "dist",
    "build",
    "coverage",
    "__pycache__",
    ".next",
}

GENERATED_DIRECTORIES = {"gen"}

MAX_FILE_SIZE_BYTES = 1_000_000


def load_source_files(repository_path: Path, include_generated: bool = False) -> list[SourceFile]:
    """Load supported UTF-8 text files below ``repository_path``.

    Dependency, build, and oversized files are skipped so later indexing stays useful
    and predictable. Generated code in ``gen/`` is skipped by default because it can
    overwhelm application code in search results.
    """
    root = repository_path.expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Repository path is not a directory: {repository_path}")

    source_files: list[SourceFile] = []
    for path in root.rglob("*"):
        if not path.is_file() or _is_ignored(path, root, include_generated):
            continue

        language = SUPPORTED_EXTENSIONS.get(path.suffix.lower())
        if language is None or path.stat().st_size > MAX_FILE_SIZE_BYTES:
            continue

        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        source_files.append(
            SourceFile(
                path=path,
                relative_path=path.relative_to(root),
                language=language,
                text=text,
            )
        )

    return sorted(source_files, key=lambda item: str(item.relative_path))


def _is_ignored(path: Path, root: Path, include_generated: bool) -> bool:
    relative_parts = path.relative_to(root).parts[:-1]
    ignored_directories = IGNORED_DIRECTORIES.copy()
    if not include_generated:
        ignored_directories.update(GENERATED_DIRECTORIES)
    return any(part in ignored_directories for part in relative_parts)
