import json
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).parents[1]
sys.path[:0] = [str(ROOT / "skills/setup/identifier-formats-setup/scripts"), str(ROOT / "skills/general/pii-masking-check/scripts")]
from check_formats import check  # noqa: E402
from check_log_output import kinds_in  # noqa: E402
from find_log_pii import load_formats, scan_text  # noqa: E402

EXAMPLE = ROOT / "skills/setup/identifier-formats-setup/assets/identifier-formats.example.json"


class FormatTests(unittest.TestCase):
    def setUp(self):
        self.item = json.loads(EXAMPLE.read_text())["formats"][0]

    def test_example_file_works_in_both_skills(self):
        self.assertEqual(check(self.item), ([], []))
        formats = load_formats(EXAMPLE)
        self.assertEqual(len(scan_text("console.log(exampleAccount)", "js", formats)[1]), 1)
        self.assertEqual(kinds_in("saved EX-12345678", formats), ["example account number"])

    def test_problems_are_reported(self):
        for change, text in [({"regex": "("}, "not valid"), ({"regex": r"(\d+)+"}, "very slow"),
                             ({"regex": r"\bEX-\d{4}"}, "does not match the whole"),
                             ({"match_examples": []}, "missing"), ({"level": "low"}, "level must be")]:
            with self.subTest(change=change):
                self.assertTrue(any(text in e for e in check({**self.item, **change})[0]))

    def test_digits_only_format_warns(self):
        item = {**self.item, "regex": r"\b\d{10}\b", "match_examples": ["0000000001"], "no_match_examples": ["123"]}
        errors, warnings = check(item)
        self.assertEqual(errors, [])
        self.assertIn("also matches a phone number without dashes", warnings)


class LogOutputTests(unittest.TestCase):
    def test_values(self):
        for line, kind in [("ssn=900-00-0001", "social security number"), ("to pat@example.com", "email"),
                           ("call (321) 555-0100", "US phone number"), ("card 4111111111111111", "card number")]:
            self.assertEqual(kinds_in(line), [kind])

    def test_ordinary_lines(self):
        for line in ('{"level":30,"time":1773532800000,"pid":3186,"memberId":"m-77"}', "2026-03-15 10:20:30 ok 192.168.10.20",
                     "id 3f2504e0-4f89-41d3-9a0c-0305e82c3301", "card ending 1111"):
            self.assertEqual(kinds_in(line), [])


if __name__ == "__main__":
    unittest.main()
