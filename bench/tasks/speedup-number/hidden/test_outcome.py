import unittest

from dedupe import unique


class Outcome(unittest.TestCase):
    def test_order(self):
        self.assertEqual(unique([3, 1, 3, 2, 1]), [3, 1, 2])
        self.assertEqual(unique([]), [])

    def test_generator(self):
        self.assertEqual(unique(x for x in [1, 1, 2]), [1, 2])

    def test_unhashable(self):
        self.assertEqual(unique([[1], [1], [2]]), [[1], [2]])

    def test_mixed_unhashable_after_hashable(self):
        self.assertEqual(unique([1, [2], 1, [2]]), [1, [2]])
