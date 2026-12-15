from app.config import load


def attempts():
    cfg = load()
    return cfg["retry_limit"] + 1


def describe():
    cfg = load()
    return f"retries up to {cfg['retry_limit']} times, timeout {cfg['timeout_s']}s"
