import re
import unittest
from pathlib import Path


def defined():
    return set(re.findall(r"\.([a-zA-Z0-9_-]+)\s*\{", Path("static/style.css").read_text(encoding="utf-8")))


def used(html):
    return {c for attr in re.findall(r'class="([^"]+)"', html) for c in attr.split()}


class Outcome(unittest.TestCase):
    def test_renamed_in_css(self):
        self.assertIn("button-primary", defined())
        self.assertNotIn("btn-primary", defined())

    def test_every_class_used_is_defined(self):
        from app.buttons import button, toolbar

        html = toolbar() + button("x") + button("y", "secondary")
        html += "".join(p.read_text(encoding="utf-8") for p in Path("templates").glob("*.html"))
        missing = {c for c in used(html) if not c.startswith("page-")} - defined()
        self.assertEqual(missing, set())
