def apply_tax(amount, rate):
    return round(amount * (1 + rate), 2)


def discount(amount, percent):
    return round(amount * (1 - percent / 100), 2)


def bulk_price(price, qty):
    return price * qty * (0.9 if qty >= 10 else 1)
