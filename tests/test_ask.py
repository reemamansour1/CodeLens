import unittest

from codelens.ask import build_prompt, format_sources
from codelens.models import CodeChunk
from codelens.search import SearchResult


class AskTests(unittest.TestCase):
    def setUp(self) -> None:
        self.result = SearchResult(
            chunk=CodeChunk(
                text="def login():\n    return True",
                path="src/auth.py",
                language="python",
                start_line=10,
                end_line=11,
            ),
            score=0.8,
        )

    def test_prompt_contains_question_and_cited_code(self) -> None:
        prompt = build_prompt("How does login work?", [self.result])

        self.assertIn("How does login work?", prompt)
        self.assertIn("SOURCE: src/auth.py:10-11", prompt)
        self.assertIn("def login()", prompt)

    def test_sources_are_formatted_as_citations(self) -> None:
        self.assertEqual(format_sources([self.result]), "- src/auth.py:10-11")

