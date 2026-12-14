def unique(items):
    """順序を保ったまま重複を取り除く。"""
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out
