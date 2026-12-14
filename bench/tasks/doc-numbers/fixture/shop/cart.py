from shop.pricing import apply_tax


class Cart:
    def __init__(self):
        self.items = []

    def add(self, name, price, qty=1):
        self.items.append((name, price, qty))

    def remove(self, name):
        self.items = [i for i in self.items if i[0] != name]

    def subtotal(self):
        return sum(price * qty for _, price, qty in self.items)

    def total(self, rate):
        return apply_tax(self.subtotal(), rate)
