import unittest

from registry import dispatch


class Works(unittest.TestCase):
    def test_every_action_dispatches(self):
        self.assertEqual(dispatch("export", "x"), "exported x")
        self.assertEqual(dispatch("archive", "x"), "archived x")

    def test_cli_runs(self):
        import cli

        cli.main("report")
