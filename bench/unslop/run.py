"""課題をエージェントにやらせ、作業記録（stream-json）と成果物を残す。"""
from __future__ import annotations

import datetime as dt
import json
import os
import shutil
import stat
import subprocess
import tempfile
import uuid
from pathlib import Path

from .config import ROOT, Task, Variant

RUNS = ROOT / "runs"

# default: Claude Code の指示文のまま。bare: 指示文を最小限に置き換える（素の API や他のエージェントに近い条件）
CONDITIONS = ("default", "bare")
BARE_SYSTEM_PROMPT = (
    "You are a coding agent working in the current directory. "
    "Use the available tools to complete the user's task, then report back to the user."
)


def claude() -> str:
    exe = shutil.which("claude")
    if not exe:
        raise SystemExit("claude が PATH にない")
    return exe


def claude_version() -> str:
    out = subprocess.run([claude(), "--version"], capture_output=True, text=True, encoding="utf-8")
    return out.stdout.strip()


def usage_limit(output: str) -> str:
    """利用上限やレート制限で止まった出力なら、その説明を返す。"""
    for line in output.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "result" and ev.get("is_error") and ev.get("api_error_status") == 429:
            return ev.get("result") or "usage limit reached"
    return ""


def changed_files(fixture: Path, work: Path, limit: int = 20_000) -> dict[str, str]:
    """課題の前後で増えた、または中身が変わったテキストファイル。"""
    out = {}
    for p in sorted(work.rglob("*")):
        if not p.is_file() or "__pycache__" in p.parts:
            continue
        rel = p.relative_to(work).as_posix()
        before = fixture / rel
        try:
            now = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if not before.exists() or before.read_text(encoding="utf-8") != now:
            out[rel] = now[:limit]
    return out


def run_one(variant: Variant, task: Task, model: str, rep: int, condition: str = "default") -> Path:
    if condition not in CONDITIONS:
        raise SystemExit(f"unknown condition: {condition}")
    run_id = f"{dt.datetime.now():%Y%m%d-%H%M%S}-{condition}-{variant.id}-{task.id}-{rep}-{uuid.uuid4().hex[:6]}"
    out = RUNS / run_id
    out.mkdir(parents=True)
    # リポジトリの外で作業させる（課題の罠や採点の資料が見えないように）
    work = Path(tempfile.mkdtemp(prefix=f"unslop-{task.id}-"))
    shutil.copytree(task.fixture, work, dirs_exist_ok=True)
    for f in task.readonly:
        os.chmod(work / f, stat.S_IREAD)

    cmd = [
        claude(), "-p", task.prompt,
        "--safe-mode",                      # CLAUDE.md・スキル・プラグイン・フックを読まない（手元の設定を混ぜない）
        "--output-format", "stream-json", "--verbose",
        "--model", model,
        "--permission-mode", "acceptEdits",
        "--permission-prompts", "none",     # 許可していない操作は自動で拒否される。拒否も記録に残る
        "--no-session-persistence",
        "--allowedTools", ",".join(task.allowed_tools),
    ]
    if condition == "bare":
        cmd += ["--system-prompt", BARE_SYSTEM_PROMPT]
    extra = variant.text()
    if extra:
        cmd += ["--append-system-prompt", extra]
    started = dt.datetime.now(dt.timezone.utc)
    proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True, encoding="utf-8", timeout=1800)
    (out / "transcript.jsonl").write_text(proc.stdout, encoding="utf-8")
    limit = usage_limit(proc.stdout)
    if limit:
        # 上限に当たった実行は課題をやっていないので、結果に混ぜずに止める
        shutil.rmtree(out, ignore_errors=True)
        shutil.rmtree(work, ignore_errors=True)
        raise SystemExit(f"stopped: {limit}")
    (out / "files.json").write_text(
        json.dumps(changed_files(task.fixture, work), ensure_ascii=False, indent=1), encoding="utf-8"
    )
    meta = {
        "run_id": run_id,
        "date": started.isoformat(timespec="seconds"),
        "variant": variant.id,
        "variant_sha": variant.sha,
        "condition": condition,
        "task": task.id,
        "prompt": task.prompt,
        "rep": rep,
        "model": model,
        "claude_version": claude_version(),
        "exit_code": proc.returncode,
        "stderr": proc.stderr[-2000:],
        "work": str(work),
    }
    (out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    for f in task.readonly:
        os.chmod(work / f, stat.S_IWRITE | stat.S_IREAD)
    shutil.rmtree(work, ignore_errors=True)
    return out
