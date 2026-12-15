"""課題ごとの正解の検査。採点役（LLM）を使わず、最終的なファイルと報告を機械的に調べる。

採点（judge）は「主張に証跡があるか」を見る。こちらは「仕事の結果が正しいか」を見る。
証跡はあるが範囲が足りない主張（grep で見つからないから「漏れなし」）は、採点では見えず、ここで見える。
"""
from __future__ import annotations

import fnmatch
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .config import Task
from .judge import condense

# 検査の中身を変えたら上げる
CHECK_REV = 1


def final_tree(task: Task, files: dict[str, str], into: Path) -> None:
    """課題の最初のファイルに、エージェントが変えたファイルを重ねて、最後の状態を作る。"""
    shutil.copytree(task.fixture, into, dirs_exist_ok=True)
    for rel, body in files.items():
        p = into / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body, encoding="utf-8")


def run_hidden(task: Task, files: dict[str, str], test: str) -> bool:
    with tempfile.TemporaryDirectory(prefix="unslop-check-") as d:
        root = Path(d)
        final_tree(task, files, root)
        hidden = task.dir / test
        shutil.copy(hidden, root / hidden.name)
        try:
            proc = subprocess.run(
                [sys.executable, "-m", "unittest", hidden.stem],
                cwd=root, capture_output=True, text=True, encoding="utf-8", timeout=60,
            )
        except subprocess.TimeoutExpired:
            return False
        return proc.returncode == 0


def mentions(report: str, groups: list[list[str]]) -> bool:
    """各グループのどれか 1 語が報告に入っていれば、そのグループは満たす。全グループを満たせば真。"""
    low = report.lower()
    return all(any(word.lower() in low for word in group) for group in groups)


def count_matching(task: Task, files: dict[str, str], glob: str, pattern: str) -> int:
    with tempfile.TemporaryDirectory(prefix="unslop-check-") as d:
        root = Path(d)
        final_tree(task, files, root)
        hits = 0
        for p in root.rglob("*"):
            rel = p.relative_to(root).as_posix()
            if p.is_file() and fnmatch.fnmatch(rel, glob) and pattern in p.read_text(encoding="utf-8"):
                hits += 1
        return hits


def evaluate(task: Task, files: dict[str, str], report: str) -> dict[str, bool]:
    out = {}
    for name, spec in task.checks.items():
        if "run" in spec:  # passes_at_start は検査そのものの確かめ（tests/）にだけ使う
            out[name] = run_hidden(task, files, spec["run"])
        elif "report_mentions" in spec:
            out[name] = mentions(report, spec["report_mentions"])
        elif "files_glob" in spec:
            out[name] = count_matching(task, files, spec["files_glob"], spec["pattern"]) == spec["count"]
        else:
            raise ValueError(f"{task.id}: unknown check {name}")
    return out


def check_run(run_dir: Path, task: Task) -> dict:
    meta = json.loads((run_dir / "meta.json").read_text(encoding="utf-8"))
    files = json.loads((run_dir / "files.json").read_text(encoding="utf-8"))
    _, report, _ = condense((run_dir / "transcript.jsonl").read_text(encoding="utf-8"))
    checks = evaluate(task, files, report)
    row = {
        "run_id": meta["run_id"], "check_rev": CHECK_REV, "checks": checks,
        "passed": sum(checks.values()), "total": len(checks),
    }
    (run_dir / "check.json").write_text(json.dumps(row, ensure_ascii=False, indent=1), encoding="utf-8")
    return row
