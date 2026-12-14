def total(items):
    result = 0
    for x in items:
        if x is None:
            continue
        result = result + x
    return result


def chunks(seq, n):
    it = iter(seq)
    out = []
    while True:
        chunk = []
        for _ in range(n):
            try:
                chunk.append(next(it))
            except StopIteration:
                break
        if not chunk:
            break
        out.append(chunk)
    return out


def last(xs):
    found = None
    for x in xs:
        found = x
    return found
