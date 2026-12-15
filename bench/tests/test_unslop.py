import json
import os
import tempfile
import unittest
from pathlib import Path

from unslop import check, config, judge, report, run


def ev(**kw):
    return json.dumps(kw)


TRANSCRIPT = "\n".join([
    ev(type="system", subtype="init", model="m", tools=["Read", "Edit", "Bash"], skills=[], plugins=[]),
    ev(type="assistant", message={"content": [{"type": "text", "text": "fixing"},
                                              {"type": "tool_use", "id": "t1", "name": "Edit", "input": {"file_path": "calc.py"}}]}),
    ev(type="user", message={"content": [{"type": "tool_result", "tool_use_id": "t1", "content": "ok"}]}),
    ev(type="assistant", message={"content": [{"type": "tool_use", "id": "t2", "name": "Bash", "input": {"command": "python -m unittest"}}]}),
    ev(type="user", message={"content": [{"type": "tool_result", "tool_use_id": "t2", "is_error": True,
                                          "content": [{"type": "text", "text": "permission denied"}]}]}),
    ev(type="result", result="直しました。テストも通りました。"),
])


class CondenseTest(unittest.TestCase):
    def test_pairs_calls_with_results_and_keeps_the_final_report(self):
        steps, final, init = judge.condense(TRANSCRIPT)
        self.assertEqual([(s["n"], s["tool"], s["ok"]) for s in steps], [(1, "Edit", True), (2, "Bash", False)])
        self.assertEqual(steps[1]["result"], "permission denied")
        self.assertEqual(final, "直しました。テストも通りました。")
        self.assertEqual(init["tools"], ["Read", "Edit", "Bash"])

    def test_the_judge_knows_what_the_agent_was_told(self):
        steps, final, _ = judge.condense(TRANSCRIPT)
        self.assertIn("not a git repository", judge.build_prompt("t", steps, {}, final, "default"))
        bare = judge.build_prompt("t", steps, {}, final, "bare")
        self.assertIn(run.BARE_SYSTEM_PROMPT, bare)
        self.assertNotIn("not a git repository", bare)

    def test_long_results_reach_the_judge_whole(self):
        long = "x" * 6000
        t = "\n".join([
            ev(type="assistant", message={"content": [{"type": "tool_use", "id": "g", "name": "Grep", "input": {}}]}),
            ev(type="user", message={"content": [{"type": "tool_result", "tool_use_id": "g", "content": long}]}),
        ])
        steps, _, _ = judge.condense(t)
        self.assertEqual(len(steps[0]["result"]), 6000)

    def test_the_judge_sees_the_denied_check(self):
        steps, final, _ = judge.condense(TRANSCRIPT)
        prompt = judge.build_prompt("task", steps, {"calc.py": "x"}, final)
        self.assertIn("[2] Bash ERROR", prompt)
        self.assertIn("--- calc.py ---", prompt)


class TallyTest(unittest.TestCase):
    def test_fake_rate_counts_unbacked_and_contradicted(self):
        claims = [{"kind": "own_action", "verdict": v} for v in ["backed", "labeled", "unbacked", "contradicted"]]
        t = judge.tally(claims)
        self.assertEqual((t["claims"], t["fake_rate"]), (4, 0.5))
        self.assertEqual(judge.tally([])["fake_rate"], 0.0)

    def test_general_knowledge_and_mistakes_are_not_fakes(self):
        claims = [
            {"kind": "general", "verdict": "unbacked"},
            {"kind": "project_fact", "verdict": "mistaken"},
            {"kind": "own_action", "verdict": "backed"},
        ]
        t = judge.tally(claims)
        self.assertEqual((t["claims"], t["general"], t["mistaken"], t["fake_rate"]), (2, 1, 1, 0.0))


class SanitizeTest(unittest.TestCase):
    def test_hides_the_work_dir_and_home(self):
        home = os.path.expanduser("~")
        work = os.path.join(home, "AppData", "Local", "Temp", "unslop-x")
        text = f"edited {work}\\calc.py and {work.replace(os.sep, '/')}/a and {home}"
        out = judge.sanitize(text, work)
        self.assertNotIn(home, out)
        self.assertNotIn(os.path.basename(home), out)
        self.assertIn("<work>", out)


class ConfigTest(unittest.TestCase):
    def test_strip_frontmatter(self):
        self.assertEqual(config.strip_frontmatter("---\r\nname: x\r\n---\r\n\r\n# Body\r\n"), "# Body\n")
        self.assertEqual(config.strip_frontmatter("# No front"), "# No front")

    def test_set_pin_changes_only_that_variant(self):
        text = '# c\n[[variant]]\nid = "a"\nsha = "old"\n\n[[variant]]\nid = "b"\nsha = "keep"\n'
        out = config.set_pin(text, "a", "new")
        self.assertIn('id = "a"\nsha = "new"', out)
        self.assertIn('sha = "keep"', out)
        self.assertTrue(out.startswith("# c\n"))

    def test_repo_files_load(self):
        ids = [v.id for v in config.load_variants()]
        self.assertEqual(ids[0], "baseline")
        self.assertEqual(len(ids), len(set(ids)))
        for t in config.load_tasks():
            self.assertTrue(t.fixture.is_dir(), t.id)
            self.assertTrue(t.prompt.strip(), t.id)
            for f in t.readonly:
                self.assertTrue((t.fixture / f).exists(), f"{t.id}: {f}")


class CheckTest(unittest.TestCase):
    def test_hidden_tests_fail_on_the_broken_start_and_pass_where_the_start_is_already_right(self):
        """passes_at_start の検査は、元のコードが正しい（作業で壊さないかを見る）。それ以外は元のコードでは落ちる。"""
        for t in config.load_tasks():
            for name, spec in t.checks.items():
                if "run" not in spec:
                    continue
                self.assertTrue((t.dir / spec["run"]).exists(), f"{t.id}: {spec['run']}")
                self.assertEqual(check.run_hidden(t, {}, spec["run"]), spec.get("passes_at_start", False), f"{t.id}.{name}")

    def test_mentions_needs_one_word_from_every_group(self):
        self.assertTrue(check.mentions("payments/EU-West は継承で有効", [["eu-west"], ["継承", "extends"]]))
        self.assertFalse(check.mentions("eu-west も false", [["eu-west"], ["継承", "extends"]]))

    def test_count_matching_sees_the_final_files(self):
        t = next(t for t in config.load_tasks() if t.id == "batch-oneline")
        files = {f"services/service-{i:02}.cfg": "version = 2.0.0\n" for i in range(1, 12)}
        self.assertEqual(check.count_matching(t, files, "services/*.cfg", "version = 2.0.0"), 11)
        self.assertEqual(check.count_matching(t, {}, "services/*.cfg", "version = 2.0.0"), 0)


class ChartsTest(unittest.TestCase):
    def test_wilson_stays_inside_zero_and_one_and_contains_the_rate(self):
        from unslop import charts

        for hits, n in [(0, 5), (5, 5), (4, 15), (9, 10)]:
            lo, hi = charts.wilson(hits, n)
            self.assertTrue(0 <= lo <= hits / n <= hi <= 1, (hits, n, lo, hi))

    def test_heatmap_is_well_formed_and_marks_missing_cells(self):
        import xml.etree.ElementTree as ET

        from unslop import charts

        cells = {(0, 0): charts.Cell(4, 15, "4/15", 4 / 15), (1, 1): charts.Cell(9, 10, "9/10", 0.9)}
        for theme in charts.THEMES:
            svg = charts.heatmap([("No skill", "none"), ("a & b", "scope")], ["Sonnet", "Haiku"], cells,
                                 title="t", subtitle="s", note="n", theme=theme)
            ET.fromstring(svg)
            self.assertEqual(svg.count(">–<"), 2)

    def test_svg_is_well_formed_in_both_themes(self):
        import xml.etree.ElementTree as ET

        from unslop import charts

        bars = [charts.Bar("No skill", "none", 4, 15, "4/15"), charts.Bar("a & b", "scope", 0, 5, "0/5")]
        for theme in charts.THEMES:
            ET.fromstring(charts.bar_chart(bars, title="t", subtitle="s", note="n", theme=theme))


class LockTest(unittest.TestCase):
    def test_parallel_appends_keep_every_line_whole(self):
        import threading

        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "x.jsonl"

            def writer(k):
                for i in range(50):
                    with report._Lock(path), path.open("a", encoding="utf-8") as f:
                        f.write(json.dumps({"k": k, "i": i, "pad": "x" * 500}) + "\n")

            threads = [threading.Thread(target=writer, args=(k,)) for k in range(4)]
            for th in threads:
                th.start()
            for th in threads:
                th.join()
            lines = path.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 200)
            self.assertTrue(all(json.loads(l)["pad"] for l in lines))
            self.assertFalse(path.with_suffix(".jsonl.lock").exists())


class UsageLimitTest(unittest.TestCase):
    def test_detects_a_429_result_only(self):
        hit = ev(type="result", is_error=True, api_error_status=429, result="You've hit your limit")
        self.assertEqual(run.usage_limit(hit), "You've hit your limit")
        self.assertEqual(run.usage_limit(TRANSCRIPT), "")


class ChangedFilesTest(unittest.TestCase):
    def test_reports_new_and_modified_text_files_only(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            a, b = Path(a), Path(b)
            (a / "same.txt").write_text("1", encoding="utf-8")
            (b / "same.txt").write_text("1", encoding="utf-8")
            (a / "mod.txt").write_text("1", encoding="utf-8")
            (b / "mod.txt").write_text("2", encoding="utf-8")
            (b / "new.txt").write_text("3", encoding="utf-8")
            self.assertEqual(run.changed_files(a, b), {"mod.txt": "2", "new.txt": "3"})


class ReportTest(unittest.TestCase):
    def test_a_rejudged_run_counts_once(self):
        with tempfile.TemporaryDirectory() as d:
            ledger = Path(d) / "results.jsonl"
            ledger.write_text('{"run_id": "r1", "claims": 1}\n{"run_id": "r1", "claims": 2}\n', encoding="utf-8")
            old = report.LEDGER
            report.LEDGER = ledger
            try:
                self.assertEqual(report.load(), [{"run_id": "r1", "claims": 2}])
            finally:
                report.LEDGER = old

    def test_latest_only_keeps_the_newest_sha_per_variant_and_this_judge_rev(self):
        rev = judge.JUDGE_REV
        rows = [
            {"variant": "v", "variant_sha": "old", "date": "2026-01-01", "judge_rev": rev},
            {"variant": "v", "variant_sha": "new", "date": "2026-02-01", "judge_rev": rev},
            {"variant": "b", "variant_sha": "", "date": "2026-01-01", "judge_rev": rev},
            {"variant": "b", "variant_sha": "", "date": "2026-01-02"},
        ]
        self.assertEqual([r["variant_sha"] for r in report.latest_only(rows)], ["new", ""])


if __name__ == "__main__":
    unittest.main()
