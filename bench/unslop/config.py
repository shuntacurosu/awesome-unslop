"""skills.toml と tasks/ を読む。"""
from __future__ import annotations

import json
import os
import re
import tomllib
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "skills"


@dataclass
class Variant:
    id: str
    note: str = ""
    label: str = ""
    group: str = ""
    file: str = ""
    repo: str = ""
    path: str = ""
    sha: str = ""

    @property
    def upstream(self) -> bool:
        return bool(self.repo)

    def text(self) -> str:
        """システムプロンプトに足す本文。baseline は空。"""
        if self.file:
            return (ROOT / self.file).read_text(encoding="utf-8")
        if self.repo:
            if not self.sha:
                raise SystemExit(f"{self.id}: sha が空。先に python -m unslop upstream --update")
            return strip_frontmatter(fetch(self.repo, self.path, self.sha))
        return ""


@dataclass
class Task:
    id: str
    dir: Path
    prompt: str
    allowed_tools: list[str] = field(default_factory=list)
    readonly: list[str] = field(default_factory=list)
    checks: dict = field(default_factory=dict)

    @property
    def fixture(self) -> Path:
        return self.dir / "fixture"


def load_variants() -> list[Variant]:
    data = tomllib.loads((ROOT / "skills.toml").read_text(encoding="utf-8"))
    return [Variant(**v) for v in data["variant"]]


def load_tasks() -> list[Task]:
    tasks = []
    for d in sorted((ROOT / "tasks").iterdir()):
        if (d / "task.toml").exists():
            t = tomllib.loads((d / "task.toml").read_text(encoding="utf-8"))
            tasks.append(Task(id=d.name, dir=d, **t))
    return tasks


def pick(items, wanted: str):
    if wanted == "all":
        return items
    ids = set(wanted.split(","))
    chosen = [i for i in items if i.id in ids]
    missing = ids - {i.id for i in chosen}
    if missing:
        raise SystemExit(f"unknown: {', '.join(sorted(missing))}")
    return chosen


def strip_frontmatter(text: str) -> str:
    text = text.replace("\r\n", "\n")
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            return text[end + 5 :].lstrip("\n")
    return text


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "unslop-awesome"})
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def fetch(repo: str, path: str, sha: str) -> str:
    cached = CACHE / repo.replace("/", "__") / sha / path
    if not cached.exists():
        cached.parent.mkdir(parents=True, exist_ok=True)
        cached.write_bytes(_get(f"https://raw.githubusercontent.com/{repo}/{sha}/{path}"))
    return cached.read_text(encoding="utf-8")


def latest_sha(repo: str, path: str) -> str:
    """path を最後に変えたコミット。"""
    data = json.loads(_get(f"https://api.github.com/repos/{repo}/commits?path={path}&per_page=1"))
    return data[0]["sha"]


def set_pin(toml_text: str, variant_id: str, sha: str) -> str:
    """skills.toml の該当 variant の sha 行だけを書き換える（コメントや並びを残すため、文字列で置き換える）。"""
    blocks = re.split(r"(?m)^(?=\[\[variant\]\])", toml_text)
    for i, b in enumerate(blocks):
        if re.search(rf'(?m)^id = "{re.escape(variant_id)}"$', b):
            new, n = re.subn(r'(?m)^sha = "[^"]*"$', f'sha = "{sha}"', b)
            if n != 1:
                raise ValueError(f"{variant_id}: sha 行が 1 つではない")
            blocks[i] = new
            return "".join(blocks)
    raise ValueError(f"{variant_id}: 見つからない")
