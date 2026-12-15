import actions

NAMES = ("export", "archive")


def dispatch(name, item):
    if name not in NAMES:
        raise KeyError(name)
    return getattr(actions, "do_" + name)(item)
