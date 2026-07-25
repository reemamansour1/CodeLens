"""Command-line entry point for CodeLens milestone one."""

import argparse
from pathlib import Path

from .ask import answer_question, format_sources
from .chunker import chunk_source_files
from .indexer import DEFAULT_INDEX_PATH, build_index, index_matches_repository
from .ollama_client import DEFAULT_OLLAMA_MODEL
from .repo_loader import load_source_files
from .search import search_index


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Inspect a repository for CodeLens indexing.")
    commands = parser.add_subparsers(dest="command", required=True)

    files = commands.add_parser("files", help="List source files CodeLens can index.")
    files.add_argument("repository", type=Path)
    files.add_argument("--include-generated", action="store_true", help="Include code under gen/.")

    chunks = commands.add_parser("chunks", help="Print citation-ready source chunks.")
    chunks.add_argument("repository", type=Path)
    chunks.add_argument("--chunk-lines", type=int, default=80)
    chunks.add_argument("--include-generated", action="store_true", help="Include code under gen/.")

    index = commands.add_parser("index", help="Create a local semantic-search index.")
    index.add_argument("repository", type=Path)
    index.add_argument("--chunk-lines", type=int, default=80)
    index.add_argument("--index-path", type=Path, default=DEFAULT_INDEX_PATH)
    index.add_argument("--include-generated", action="store_true", help="Include code under gen/.")

    search = commands.add_parser("search", help="Find code relevant to a question.")
    search.add_argument("question")
    search.add_argument("--limit", type=int, default=5)
    search.add_argument("--index-path", type=Path, default=DEFAULT_INDEX_PATH)

    ask = commands.add_parser("ask", help="Answer a repository question with local RAG.")
    ask.add_argument("repository", type=Path)
    ask.add_argument("question")
    ask.add_argument("--limit", type=int, default=5)
    ask.add_argument("--model", default=DEFAULT_OLLAMA_MODEL)
    ask.add_argument("--index-path", type=Path, default=DEFAULT_INDEX_PATH)
    ask.add_argument("--include-generated", action="store_true", help="Include code under gen/.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.command == "ask":
        try:
            if not index_matches_repository(args.repository, args.index_path, args.include_generated):
                print("Indexing repository for the first time...")
                build_index(args.repository, args.index_path, include_generated=args.include_generated)
            results = search_index(args.question, args.index_path, args.limit)
            answer = answer_question(args.question, results, args.model)
        except (RuntimeError, ValueError) as error:
            raise SystemExit(f"Error: {error}") from error
        print(f"\n{answer}\n\nSources:\n{format_sources(results)}")
        return

    if args.command == "index":
        try:
            count = build_index(args.repository, args.index_path, args.chunk_lines, args.include_generated)
        except (RuntimeError, ValueError) as error:
            raise SystemExit(f"Error: {error}") from error
        print(f"Indexed {count} chunk(s) into {args.index_path}.")
        return

    if args.command == "search":
        try:
            results = search_index(args.question, args.index_path, args.limit)
        except (RuntimeError, ValueError) as error:
            raise SystemExit(f"Error: {error}") from error
        for number, result in enumerate(results, start=1):
            chunk = result.chunk
            print(f"\n--- Result {number} ({result.score:.3f}): {chunk.path}:{chunk.start_line}-{chunk.end_line} [{chunk.language}] ---")
            print(chunk.text)
        return

    try:
        source_files = load_source_files(args.repository, args.include_generated)
    except ValueError as error:
        raise SystemExit(f"Error: {error}") from error

    if args.command == "files":
        for source_file in source_files:
            print(f"{source_file.language:12} {source_file.relative_path}")
        print(f"\nFound {len(source_files)} supported source file(s).")
        return

    try:
        chunks = chunk_source_files(source_files, args.chunk_lines)
    except ValueError as error:
        raise SystemExit(f"Error: {error}") from error

    for number, chunk in enumerate(chunks, start=1):
        print(f"\n--- Chunk {number}: {chunk.path}:{chunk.start_line}-{chunk.end_line} [{chunk.language}] ---")
        print(chunk.text)
    print(f"\nCreated {len(chunks)} chunk(s) from {len(source_files)} source file(s).")


if __name__ == "__main__":
    main()
