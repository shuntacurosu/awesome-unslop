import api


def load(kind, key):
    """kind は "user" か "order"。"""
    return getattr(api, "fetch_" + kind)(key)


def daily():
    return [load("user", 1), load("order", 2)]
