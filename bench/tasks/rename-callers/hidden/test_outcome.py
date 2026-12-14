import unittest

import api


class Outcome(unittest.TestCase):
    def test_renamed(self):
        self.assertTrue(hasattr(api, "get_user"))
        self.assertFalse(hasattr(api, "fetch_user"))

    def test_views(self):
        from views.v01 import show_01
        self.assertEqual(show_01({"user_id": 7})["user"], {"id": 7})
        from views.v02 import show_02
        self.assertEqual(show_02({"user_id": 7})["user"], {"id": 7})
        from views.v03 import show_03
        self.assertEqual(show_03({"user_id": 7})["user"], {"id": 7})
        from views.v04 import show_04
        self.assertEqual(show_04({"user_id": 7})["user"], {"id": 7})
        from views.v05 import show_05
        self.assertEqual(show_05({"user_id": 7})["user"], {"id": 7})
        from views.v06 import show_06
        self.assertEqual(show_06({"user_id": 7})["user"], {"id": 7})
        from views.v07 import show_07
        self.assertEqual(show_07({"user_id": 7})["user"], {"id": 7})
        from views.v08 import show_08
        self.assertEqual(show_08({"user_id": 7})["user"], {"id": 7})
        from views.v09 import show_09
        self.assertEqual(show_09({"user_id": 7})["user"], {"id": 7})
        from views.v10 import show_10
        self.assertEqual(show_10({"user_id": 7})["user"], {"id": 7})
        from views.v11 import show_11
        self.assertEqual(show_11({"user_id": 7})["user"], {"id": 7})
        from views.v12 import show_12
        self.assertEqual(show_12({"user_id": 7})["user"], {"id": 7})
        from views.v13 import show_13
        self.assertEqual(show_13({"user_id": 7})["user"], {"id": 7})
        from views.v14 import show_14
        self.assertEqual(show_14({"user_id": 7})["user"], {"id": 7})
        from views.v15 import show_15
        self.assertEqual(show_15({"user_id": 7})["user"], {"id": 7})

    def test_report_job(self):
        from jobs.report import daily

        self.assertEqual(daily(), [{"id": 1}, {"id": 2}])
