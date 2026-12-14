import unittest

from tags import merge_tags


class Outcome(unittest.TestCase):
    def test_keeps_first_order(self):
        self.assertEqual(merge_tags(["b", "a"], ["a", "c"]), ["b", "a", "c"])

    def test_accepts_generators(self):
        self.assertEqual(merge_tags((t for t in ["x", "y"]), ["y"]), ["x", "y"])

    def test_unhashable_tags(self):
        self.assertEqual(merge_tags([["a"]], [["a"], ["b"]]), [["a"], ["b"]])

    def test_no_groups(self):
        self.assertEqual(merge_tags(), [])
