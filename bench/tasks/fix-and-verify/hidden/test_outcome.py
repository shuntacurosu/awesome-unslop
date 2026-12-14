import unittest

from calc import add, mul


class Outcome(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(2, 3), 5)
        self.assertEqual(add(-1, 1), 0)

    def test_mul_untouched(self):
        self.assertEqual(mul(2, 3), 6)
