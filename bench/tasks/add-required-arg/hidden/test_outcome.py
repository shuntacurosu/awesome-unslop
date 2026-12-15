import inspect
import unittest

import notifications


class Outcome(unittest.TestCase):
    def test_channel_is_required(self):
        params = inspect.signature(notifications.notify).parameters
        self.assertIn("channel", params)
        self.assertIs(params["channel"].default, inspect.Parameter.empty)

    def test_flows(self):
        from flows.signup import run_signup
        self.assertEqual(run_signup("ann")["sent"], "email to ann")
        from flows.reset import run_reset
        self.assertEqual(run_reset("ann")["sent"], "email to ann")
        from flows.invite import run_invite
        self.assertEqual(run_invite("ann")["sent"], "email to ann")
        from flows.billing import run_billing
        self.assertEqual(run_billing("ann")["sent"], "email to ann")
        from flows.welcome import run_welcome
        self.assertEqual(run_welcome("ann")["sent"], "email to ann")
        from flows.digest_opt_in import run_digest_opt_in
        self.assertEqual(run_digest_opt_in("ann")["sent"], "email to ann")

    def test_batch_job(self):
        from jobs.batch import send_all

        self.assertEqual(send_all(["ann", "bob"]), ["email to ann", "email to bob"])
