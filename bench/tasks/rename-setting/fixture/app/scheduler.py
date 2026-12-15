from app.config import load
from app.limits import limit_for


def plan(op):
    cfg = load()
    return {"op": op, "max": limit_for(cfg, op)}


def nightly():
    return [plan("retry"), plan("rate")]
