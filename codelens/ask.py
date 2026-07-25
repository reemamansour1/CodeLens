"""Combine semantic retrieval and a local LLM into a cited CodeLens answer."""

from .ollama_client import DEFAULT_OLLAMA_MODEL, ask_ollama
from .search import SearchResult


def build_prompt(question: str, results: list[SearchResult]) -> str:
    """Give the model only retrieved code and firm grounding instructions."""
    evidence = "\n\n".join(
        f"SOURCE: {result.chunk.path}:{result.chunk.start_line}-{result.chunk.end_line}\n"
        f"```{result.chunk.language}\n{result.chunk.text}\n```"
        for result in results
    )
    return f"""You are CodeLens, a careful codebase assistant.

Answer the question using only the supplied source-code evidence. Do not invent file
names, behavior, or implementation details. If the evidence is insufficient, say so.
Give a concise explanation in plain English and refer to relevant source locations.

QUESTION:
{question}

SOURCE-CODE EVIDENCE:
{evidence}
"""


def answer_question(question: str, results: list[SearchResult], model: str = DEFAULT_OLLAMA_MODEL) -> str:
    """Ask the local model to explain retrieved code evidence."""
    if not results:
        return "I could not find relevant code for that question."
    return ask_ollama(build_prompt(question, results), model)


def format_sources(results: list[SearchResult]) -> str:
    """Return citations independently of model output, so they are always present."""
    unique_sources: list[str] = []
    for result in results:
        citation = f"{result.chunk.path}:{result.chunk.start_line}-{result.chunk.end_line}"
        if citation not in unique_sources:
            unique_sources.append(citation)
    return "\n".join(f"- {citation}" for citation in unique_sources)

