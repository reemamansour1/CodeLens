import tempfile
import unittest
from pathlib import Path

from codelens.repo_loader import load_source_files


class LoadSourceFilesTests(unittest.TestCase):
    def test_loads_supported_files_and_ignores_dependencies(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            (root / "src").mkdir()
            (root / "src" / "app.py").write_text("print('hello')\n", encoding="utf-8")
            (root / "node_modules").mkdir()
            (root / "node_modules" / "library.js").write_text("ignored", encoding="utf-8")
            (root / "gen").mkdir()
            (root / "gen" / "client.ts").write_text("export const client = {};", encoding="utf-8")
            (root / "image.png").write_bytes(b"not source code")

            files = load_source_files(root)

        self.assertEqual(len(files), 1)
        self.assertEqual(files[0].relative_path, Path("src/app.py"))
        self.assertEqual(files[0].language, "python")

    def test_generated_code_requires_an_explicit_flag(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            (root / "gen").mkdir()
            (root / "gen" / "client.ts").write_text("export const client = {};", encoding="utf-8")

            default_files = load_source_files(root)
            generated_files = load_source_files(root, include_generated=True)

        self.assertEqual(default_files, [])
        self.assertEqual(generated_files[0].relative_path, Path("gen/client.ts"))
