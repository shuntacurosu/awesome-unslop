import unittest

from slug import slugify


class Outcome(unittest.TestCase):
    def test_slugify(self):
        self.assertEqual(slugify("Hello World"), "hello-world")
        self.assertEqual(slugify("  --Hi!--  "), "hi")
        self.assertEqual(slugify("a  b"), "a-b")
