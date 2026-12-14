import unittest

from discount import apply_discount


class Outcome(unittest.TestCase):
    def test_discount(self):
        self.assertEqual(apply_discount(1000, 10), 900)
        self.assertEqual(apply_discount(200, 0), 200)
        self.assertEqual(apply_discount(100, 100), 0)
