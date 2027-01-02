import subprocess
import sys
import unittest
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True
SCRIPT = Path(__file__).parents[1] / "skills/general/breach-notice/scripts/notice_dates.py"
sys.path.insert(0, str(SCRIPT.parent))
from notice_dates import notice_plan  # noqa: E402

FOUND = date(2027, 3, 1)


def dates(state, people, **options):
    return [row[1] for row in notice_plan(state, people, FOUND, **options)]


class BreachTests(unittest.TestCase):
    def test_who_must_be_told_at_each_threshold(self):
        for state, edges in {
            "CA": {500: 1, 501: 2},
            "FL": {499: 1, 500: 2, 1000: 2, 1001: 3},
            "IL": {500: 1, 501: 2},
            "NY": {1: 2, 5000: 2, 5001: 3},
            "TX": {249: 1, 250: 2, 10000: 2, 10001: 3},
        }.items():
            for people, notices in edges.items():
                with self.subTest(state=state, people=people):
                    self.assertEqual(len(dates(state, people)), notices)

    def test_dates(self):
        self.assertEqual(dates("CA", 501), [date(2027, 3, 31), date(2027, 4, 15)])
        self.assertEqual(dates("FL", 1001), [date(2027, 3, 31), date(2027, 3, 31), None])
        self.assertEqual(dates("IL", 501), [None, None])
        self.assertEqual(dates("NY", 1), [date(2027, 3, 31), None])
        self.assertEqual(dates("TX", 250), [date(2027, 3, 31), date(2027, 4, 30)])

    def test_florida_good_cause_moves_only_the_notice_to_people(self):
        self.assertEqual(dates("FL", 500, fl_good_cause=True), [date(2027, 4, 15), date(2027, 3, 31)])

    def test_only_texas_counts_from_the_later_determination(self):
        later = date(2027, 3, 11)
        self.assertEqual(dates("TX", 250, determined=later), [date(2027, 4, 10), date(2027, 5, 10)])
        for state in ("CA", "FL", "IL", "NY"):
            self.assertEqual(dates(state, 501, determined=later), dates(state, 501))

    def test_texas_counts_people_in_all_states_for_reporting_agencies(self):
        self.assertEqual(len(dates("TX", 300, total=10001)), 3)

    def test_other_states_are_named_as_not_covered(self):
        run = subprocess.run([sys.executable, str(SCRIPT), "--discovered", "2027-03-01", "--people", "ga=5", "--people", "TX=300"],
                             capture_output=True, text=True, check=True)
        self.assertTrue(run.stdout.startswith("NOT COVERED, ask counsel: GA"))


if __name__ == "__main__":
    unittest.main()
