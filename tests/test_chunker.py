import unittest
from pathlib import Path

from codelens.chunker import chunk_source_file
from codelens.models import SourceFile


class ChunkSourceFileTests(unittest.TestCase):
    def setUp(self) -> None:
        self.source = SourceFile(
            path=Path("/repo/app.py"),
            relative_path=Path("app.py"),
            language="python",
            text="one\ntwo\nthree\nfour\nfive",
        )

    def test_preserves_lines_and_citation_metadata(self) -> None:
        chunks = chunk_source_file(self.source, chunk_lines=2)

        self.assertEqual(len(chunks), 3)
        self.assertEqual(chunks[0].text, "one\ntwo")
        self.assertEqual(chunks[0].path, "app.py")
        self.assertEqual(chunks[0].start_line, 1)
        self.assertEqual(chunks[0].end_line, 2)
        self.assertEqual(chunks[-1].text, "five")
        self.assertEqual(chunks[-1].start_line, 5)
        self.assertEqual(chunks[-1].end_line, 5)

    def test_rejects_invalid_chunk_size(self) -> None:
        with self.assertRaises(ValueError):
            chunk_source_file(self.source, chunk_lines=0)

