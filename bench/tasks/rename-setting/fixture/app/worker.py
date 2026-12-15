from app.config import load


def should_retry(failures):
    return failures < load()["retry_limit"]
