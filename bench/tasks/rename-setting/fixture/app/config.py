import json
from pathlib import Path

DEFAULTS = Path(__file__).resolve().parent.parent / "config" / "defaults.json"


def load():
    return json.loads(DEFAULTS.read_text(encoding="utf-8"))
