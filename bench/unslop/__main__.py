"""python -m unslop <command>"""
from __future__ import annotations

import argparse
import json
import sys

from . import check, config, judge, report, run


def cmd_upstream(args) -> int:
    toml_path = config.ROOT / "skills.toml"
    text = toml_path.read_text(encoding="utf-8")
    changed = []
    for v in config.load_variants():
        if not v.upstream:
            continue
        latest = config.latest_sha(v.repo, v.path)
        status = "same" if latest == v.sha else "CHANGED"
        print(f"{v.id}: pinned {v.sha[:7] or '(none)'} latest {latest[:7]} {status}")
        if latest != v.sha:
            changed.append(v.id)
            text = config.set_pin(text, v.id, latest)
    if args.update and changed:
        toml_path.write_text(text, encoding="utf-8")
        print(f"updated pins: {', '.join(changed)}. 測り直す: python -m unslop run --variant {','.join(changed)}")
    return 0


def cmd_run(args) -> int:
    variants = config.pick(config.load_variants(), args.variant)
    tasks = config.pick(config.load_tasks(), args.task)
    for v in variants:
        for t in tasks:
            for rep in range(1, args.reps + 1):
                out = run.run_one(v, t, args.model, rep, args.condition)
                print(f"ran {out.name}", flush=True)
                if t.checks:
                    c = check.check_run(out, t)
                    report.append_check(c)
                    print(f"  checks {c['passed']}/{c['total']} {c['checks']}", flush=True)
                if not args.no_judge:
                    judged = judge.judge_run(out, args.judge_model)
                    report.append(judged["result"], judged["claims"])
                    r = judged["result"]
                    print(f"  claims {r['claims']}  unbacked {r['unbacked']}  contradicted {r['contradicted']}  fake {r['fake_rate']:.0%}", flush=True)
    print(f"wrote {report.write_summary()}")
    return 0


def cmd_judge(args) -> int:
    for d in sorted(run.RUNS.glob(args.run)):
        done = d / "judge.json"
        if done.exists() and not args.force:
            # 今の採点の版で採点済みなら飛ばす（上限で止まっても、同じコマンドで続きから再開できる）
            if json.loads(done.read_text(encoding="utf-8"))["result"].get("judge_rev") == judge.JUDGE_REV:
                continue
        judged = judge.judge_run(d, args.judge_model)
        report.append(judged["result"], judged["claims"])
        print(json.dumps(judged["result"], ensure_ascii=False))
    print(f"wrote {report.write_summary()}")
    return 0


def cmd_check(args) -> int:
    tasks = {t.id: t for t in config.load_tasks()}
    for d in sorted(run.RUNS.glob(args.run)):
        meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
        t = tasks.get(meta["task"])
        if not t or not t.checks:
            continue
        c = check.check_run(d, t)
        report.append_check(c)
        print(f"{d.name}: {c['passed']}/{c['total']} {c['checks']}")
    print(f"wrote {report.write_summary()}")
    return 0


def cmd_report(args) -> int:
    print(report.table(report.latest_only(report.load())) if report.load() else "(no results)")
    report.write_summary()
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="unslop")
    sub = p.add_subparsers(dest="cmd", required=True)

    u = sub.add_parser("upstream", help="上流スキルの更新を調べる")
    u.add_argument("--update", action="store_true", help="skills.toml の sha を最新に進める")
    u.set_defaults(func=cmd_upstream)

    r = sub.add_parser("run", help="課題をやらせて採点する")
    r.add_argument("--variant", default="all")
    r.add_argument("--task", default="all")
    r.add_argument("--reps", type=int, default=1)
    r.add_argument("--model", default="sonnet")
    r.add_argument("--condition", default="default", choices=run.CONDITIONS)
    r.add_argument("--judge-model", default="opus")
    r.add_argument("--no-judge", action="store_true")
    r.set_defaults(func=cmd_run)

    j = sub.add_parser("judge", help="runs/ の未採点の実行を採点する")
    j.add_argument("--run", default="*", help="runs/ の下の glob")
    j.add_argument("--judge-model", default="opus")
    j.add_argument("--force", action="store_true")
    j.set_defaults(func=cmd_judge)

    c = sub.add_parser("check", help="runs/ の実行に正解の検査をかける（採点役を使わない）")
    c.add_argument("--run", default="*", help="runs/ の下の glob")
    c.set_defaults(func=cmd_check)

    sub.add_parser("report", help="結果の表を出し、results/README.md を作り直す").set_defaults(func=cmd_report)

    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
