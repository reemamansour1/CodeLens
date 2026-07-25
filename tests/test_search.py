import unittest

from codelens.search import cosine_similarity


class CosineSimilarityTests(unittest.TestCase):
    def test_identical_vectors_are_perfect_match(self) -> None:
        self.assertAlmostEqual(cosine_similarity([1.0, 2.0], [1.0, 2.0]), 1.0)

    def test_orthogonal_vectors_are_not_similar(self) -> None:
        self.assertAlmostEqual(cosine_similarity([1.0, 0.0], [0.0, 3.0]), 0.0)

    def test_mismatched_dimensions_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            cosine_similarity([1.0], [1.0, 2.0])

