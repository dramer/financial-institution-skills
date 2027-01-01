import sys
import unittest
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True
SKILLS = Path(__file__).parents[1] / "skills"
sys.path[:0] = [str(SKILLS / "fl-exploitation-hold/scripts"), str(SKILLS / "fl-breach-notice/scripts")]
from hold_dates import hold_dates  # noqa: E402
from notice_dates import notice_plan  # noqa: E402

PLACED = date(2027, 3, 1)  # a Monday


class HoldTests(unittest.TestCase):
    def test_standard(self):
        d = hold_dates(PLACED)
        self.assertEqual((d["notice"], d["expires"], d["latest"], d["extended"]),
                         (date(2027, 3, 4), date(2027, 3, 22), date(2027, 5, 3), None))

    def test_holiday_and_saturday(self):
        self.assertEqual(hold_dates(PLACED, {date(2027, 3, 3)})["notice"], date(2027, 3, 5))
        self.assertEqual(hold_dates(date(2027, 3, 4), saturday_open=True)["notice"], date(2027, 3, 8))

    def test_extension(self):
        self.assertEqual(hold_dates(PLACED, extend=10)["extended"], date(2027, 4, 5))
        self.assertEqual(hold_dates(PLACED, extend=30)["extended"], hold_dates(PLACED)["latest"])
        for days in (-1, 31):
            with self.assertRaises(ValueError):
                hold_dates(PLACED, extend=days)

    def test_record_date_from_leap_day(self):
        self.assertEqual(hold_dates(date(2028, 2, 29))["keep_records_until"], date(2033, 3, 1))


class BreachTests(unittest.TestCase):
    def who(self, affected):
        return len(notice_plan(PLACED, affected))

    def test_thresholds(self):
        self.assertEqual([self.who(n) for n in (1, 499, 500, 1000, 1001)], [1, 1, 2, 2, 3])

    def test_dates(self):
        people, department, agencies = notice_plan(PLACED, 2000)
        self.assertEqual((people[1], department[1], agencies[1]), (date(2027, 3, 31), date(2027, 3, 31), None))

    def test_good_cause_moves_only_the_notice_to_people(self):
        people, department, _ = notice_plan(PLACED, 2000, good_cause=True)
        self.assertEqual((people[1], department[1]), (date(2027, 4, 15), date(2027, 3, 31)))


if __name__ == "__main__":
    unittest.main()
