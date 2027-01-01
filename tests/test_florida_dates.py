import sys
import unittest
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True
SKILLS = Path(__file__).parents[1] / "skills/state/florida"
sys.path[:0] = [str(path) for path in SKILLS.glob("fl-*/scripts")]
from access_dates import complaint_deadline, next_attestation, response_deadline  # noqa: E402
from hold_dates import hold_dates  # noqa: E402
from notice_dates import notice_plan  # noqa: E402
from property_dates import property_dates  # noqa: E402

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


class AccessTests(unittest.TestCase):
    def test_complaint_dates(self):
        self.assertEqual(complaint_deadline(PLACED), date(2027, 3, 31))
        self.assertEqual(response_deadline(PLACED), date(2027, 5, 30))

    def test_attestation_rolls_over_after_july_1(self):
        self.assertEqual(next_attestation(date(2027, 7, 1)), date(2027, 7, 1))
        self.assertEqual(next_attestation(date(2027, 7, 2)), date(2028, 7, 1))


class PropertyTests(unittest.TestCase):
    def test_deposit(self):
        d = property_dates("deposit", date(2022, 3, 15), 1500)
        self.assertEqual((d["abandoned"], d["last_day"]), (date(2027, 3, 15), date(2028, 4, 30)))
        self.assertEqual(d["first_notice"], (date(2027, 11, 2), date(2028, 1, 31)))
        self.assertEqual(d["second_notice"], date(2028, 3, 1))

    def test_value_limits(self):
        def notices(value):
            d = property_dates("deposit", PLACED, value)
            return bool(d["first_notice"]), bool(d["second_notice"])
        self.assertEqual([notices(v) for v in (49.99, 50, 1000, 1000.01)],
                         [(False, False), (True, False), (True, False), (True, True)])

    def test_year_end_sets_the_report_year(self):
        self.assertEqual(property_dates("other", date(2022, 12, 31), 10)["last_day"], date(2028, 4, 30))
        self.assertEqual(property_dates("other", date(2023, 1, 1), 10)["last_day"], date(2029, 4, 30))

    def test_death_can_only_shorten_the_period(self):
        start = date(2022, 3, 15)
        self.assertEqual(property_dates("deposit", start, 10, died=date(2023, 1, 5))["abandoned"], date(2025, 1, 5))
        self.assertEqual(property_dates("deposit", start, 10, died=date(2026, 6, 1))["abandoned"], date(2027, 3, 15))

    def test_special_property(self):
        box = property_dates("safe-deposit", date(2024, 2, 29), 10)
        self.assertEqual((box["abandoned"], box["box_delivery"]), (date(2027, 3, 2), date(2028, 8, 28)))
        coin = property_dates("virtual-currency", PLACED, 10)
        self.assertEqual((coin["abandoned"], coin["sale_from"]), (date(2034, 3, 1), date(2035, 3, 31)))

    def test_filing_before_abandonment_is_refused(self):
        with self.assertRaises(ValueError):
            property_dates("deposit", PLACED, 10, filing=date(2032, 3, 1))


if __name__ == "__main__":
    unittest.main()
