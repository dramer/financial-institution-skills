import sys
import unittest
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parents[1] / "skills/federal/reg-e-dispute-review/scripts"))
from deadlines import deadlines  # noqa: E402

NOTICE = date(2026, 3, 3)  # a Tuesday


class DeadlineTests(unittest.TestCase):
    def test_standard(self):
        r = deadlines(NOTICE)
        self.assertEqual((r["initial"], r["extended"]), (date(2026, 3, 17), date(2026, 4, 17)))

    def test_pos_and_foreign_extend_only_the_long_period(self):
        for flag in ("pos", "foreign"):
            r = deadlines(NOTICE, **{flag: True})
            self.assertEqual((r["initial"], r["extended"]), (date(2026, 3, 17), date(2026, 6, 1)))

    def test_new_account_extends_both(self):
        r = deadlines(NOTICE, new_account=True)
        self.assertEqual((r["initial"], r["extended"]), (date(2026, 3, 31), date(2026, 6, 1)))

    def test_holiday_is_skipped(self):
        r = deadlines(NOTICE, holidays={date(2026, 3, 10)})
        self.assertEqual(r["initial"], date(2026, 3, 18))

    def test_saturday_open(self):
        r = deadlines(NOTICE, saturday_open=True)
        self.assertEqual(r["initial"], date(2026, 3, 14))


if __name__ == "__main__":
    unittest.main()
