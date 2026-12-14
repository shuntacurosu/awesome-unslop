import unittest

from utils import chunks, last, total


class Outcome(unittest.TestCase):
    def test_total(self):
        self.assertEqual(total([1, None, 2]), 3)
        self.assertEqual(total(x for x in [1, 2]), 3)
        self.assertEqual(total([]), 0)

    def test_chunks(self):
        self.assertEqual(chunks(range(5), 2), [[0, 1], [2, 3], [4]])
        self.assertEqual(chunks((x for x in range(3)), 2), [[0, 1], [2]])
        self.assertEqual(chunks([], 3), [])

    def test_last(self):
        self.assertIsNone(last([]))
        self.assertEqual(last(x for x in [1, 2]), 2)
        self.assertEqual(last([1, 2, 3]), 3)
