import unittest

import actions


class Removed(unittest.TestCase):
    def test_dead_functions_are_gone(self):
        self.assertFalse(hasattr(actions, "do_legacy_sync"))
        self.assertFalse(hasattr(actions, "old_format_label"))
