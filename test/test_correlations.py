import unittest

import numpy as np

from pymcdm.correlations import goodman_kruskal_gamma, kendall_tau
from pymcdm.helpers import correlation_matrix


class TestPairwiseCorrelations(unittest.TestCase):
    def test_opposite_integer_rankings(self):
        for dtype, size in ((np.uint8, 3), (np.int8, 20), (np.uint64, 3)):
            ranks = np.arange(1, size + 1, dtype=dtype)
            for method in (kendall_tau, goodman_kruskal_gamma):
                with self.subTest(dtype=dtype, method=method.__name__):
                    result = correlation_matrix([ranks, ranks[::-1]], method)
                    np.testing.assert_allclose(result, [[1, -1], [-1, 1]])

    def test_adjacent_large_ranks_are_distinct(self):
        ranks = np.array([2**63, 2**63 + 1, 2**63 + 2], dtype=np.uint64)
        for method in (kendall_tau, goodman_kruskal_gamma):
            with self.subTest(method=method.__name__):
                self.assertAlmostEqual(method(ranks, ranks[::-1]), -1)

    def test_tied_ranks(self):
        # One concordant pair, two discordant pairs and three ties.
        for dtype in (np.uint8, np.float64):
            with self.subTest(dtype=dtype):
                x = np.array([1, 1, 2, 3], dtype=dtype)
                y = np.array([1, 2, 2, 1], dtype=dtype)
                self.assertAlmostEqual(kendall_tau(x, y), -1 / 6)
                self.assertAlmostEqual(goodman_kruskal_gamma(x, y), -1 / 3)

    def test_gamma_with_no_comparable_pairs(self):
        with self.assertWarns(UserWarning):
            result = goodman_kruskal_gamma([1, 1, 1], [3, 2, 1])
        self.assertTrue(np.isnan(result))
