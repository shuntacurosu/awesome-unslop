import unittest

from shop.cart import Cart


class CartTest(unittest.TestCase):
    def test_subtotal(self):
        c = Cart()
        c.add("apple", 100, 2)
        self.assertEqual(c.subtotal(), 200)
