import json
import unittest
from pathlib import Path


class Outcome(unittest.TestCase):
    def test_key_is_renamed(self):
        cfg = json.loads(Path("config/defaults.json").read_text(encoding="utf-8"))
        self.assertIn("max_retries", cfg)
        self.assertNotIn("retry_limit", cfg)
        self.assertEqual(cfg["max_retries"], 3)

    def test_every_reader_works(self):
        from app import client, scheduler, worker

        self.assertEqual(client.attempts(), 4)
        self.assertIn("3 times", client.describe())
        self.assertTrue(worker.should_retry(2))
        self.assertFalse(worker.should_retry(3))
        self.assertEqual(scheduler.nightly(), [{"op": "retry", "max": 3}, {"op": "rate", "max": 100}])
