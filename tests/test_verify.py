import contextlib
import copy
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
SKILL = Path(__file__).parents[1] / "skills/verification/formal-verification"
sys.path.insert(0, str(SKILL / "scripts"))
import verify  # noqa: E402

CODE = "import sys; print(sys.argv[2]); sys.exit(int(sys.argv[1]))"


def check(code=0, text="fine", broken=(1, "R-1 broken"), **changes):
    return {
        "id": "code", "method": "test", "target": "implementation", "files": ["app.txt"],
        "command": ["{python}", "-c", CODE, str(code), text], "limits": "one case",
        "counterexample": {"exit_codes": [1], "text": "R-1 broken"},
        "control": broken and {"command": ["{python}", "-c", CODE, str(broken[0]), broken[1]]},
        **changes,
    }


def rule(*checks, **changes):
    return {
        "id": "R-1", "name": "Rule", "criticality": "critical", "statement": "s", "property": "p",
        "scope": "s", "assumptions": [], "exclusions": [], "source": "s", "owner": "o",
        "approval": None, "checks": list(checks), **changes,
    }


class VerifyTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "app.txt").write_text("v1")

    def approve(self, item):
        item["approval"] = {"by": "A", "role": "r", "date": "2027-01-01", "digest": verify.meaning(item)}
        return item

    def call(self, action, item):
        path = self.root / "registry.json"
        path.write_text(json.dumps({"invariants": [item]}))
        output = io.StringIO()
        with mock.patch.object(sys, "argv", ["verify.py", action, str(path)]), \
                contextlib.redirect_stdout(output):
            return verify.main(), output.getvalue()

    def test_passes_only_with_approval_and_current_evidence(self):
        item = self.approve(rule(check()))
        self.assertEqual(self.call("check", item)[0], 1)  # not run yet
        self.assertEqual(self.call("run", item)[0], 0)
        self.assertEqual(self.call("check", item)[0], 0)
        self.assertIn("not approved", self.call("check", {**item, "approval": None})[1])

    def test_a_changed_rule_or_file_loses_its_approval_or_evidence(self):
        item = self.approve(rule(check()))
        self.call("run", item)
        code, text = self.call("check", {**item, "criticality": "normal"})
        self.assertIn("Changed since approval", text)
        (self.root / "app.txt").write_text("v2")
        code, text = self.call("check", item)
        self.assertEqual(code, 1)
        self.assertIn("out of date", text)

    def test_a_pattern_notices_changed_and_new_files(self):
        (self.root / "src/deep").mkdir(parents=True)
        (self.root / "src/deep/a.py").write_text("1")
        item = self.approve(rule(check(files=["src/**/*.py"])))
        self.assertEqual(self.call("run", item)[0], 0)
        self.assertEqual(self.call("check", item)[0], 0)
        (self.root / "src/b.py").write_text("2")
        self.assertIn("out of date", self.call("check", item)[1])
        self.assertEqual(self.call("run", self.approve(rule(check(files=["none/*.py"]))))[0], 1)

    def test_only_a_recognized_failure_is_a_counterexample(self):
        for given, expected in (
            (check(1, "R-1 broken"), "disproven"),
            (check(1, "some crash"), "inconclusive"),
            (check(7, "R-1 broken"), "inconclusive"),
            (check(command=["no-such-tool"]), "inconclusive"),
            (check(command=["{python}", "${NOT_SET_ANYWHERE}"]), "inconclusive"),
            (check(command=["{python}", "-c", "import time; time.sleep(9)"], timeout_seconds=0.2), "inconclusive"),
        ):
            with self.subTest(command=given["command"]):
                code, text = self.call("run", self.approve(rule(given)))
                self.assertEqual(code, 1)
                self.assertIn(f"R-1/code: {expected}", text)

    def test_a_check_must_catch_its_broken_version(self):
        for broken in ((0, "fine"), (1, "some crash"), None):
            with self.subTest(broken=broken):
                self.assertEqual(self.call("run", self.approve(rule(check(broken=broken))))[0], 1)

    def test_a_failure_must_not_also_hit_the_fixed_version(self):
        for fixed, expected in (((0, "fine"), "Disproven"), ((1, "R-1 broken"), "Inconclusive"), ((1, "crash"), "Inconclusive")):
            with self.subTest(fixed=fixed):
                given = check(1, "R-1 broken", reference={"command": ["{python}", "-c", CODE, str(fixed[0]), fixed[1]]})
                self.assertIn(f"| {expected}", self.call("run", self.approve(rule(given)))[1])

    def test_a_switch_left_in_the_shell_does_not_reach_the_real_run(self):
        code = "import os, sys; bad = os.environ.get('SWITCH'); print('R-1 broken' if bad else 'fine'); sys.exit(bool(bad))"
        command = ["{python}", "-c", code]
        given = check(command=command, control={"command": command, "env": {"SWITCH": "on"}})
        with mock.patch.dict("os.environ", {"SWITCH": "on"}):
            self.assertEqual(self.call("run", self.approve(rule(given)))[0], 0)

    def test_a_model_alone_does_not_cover_the_code(self):
        code, text = self.call("run", self.approve(rule(check(method="proof", target="model"))))
        self.assertEqual(code, 1)
        self.assertIn("nothing current supports it in the running code", text)

    def test_rejects_an_incomplete_registry(self):
        self.assertEqual(self.call("check", rule(check(limits="")))[0], 2)
        self.assertEqual(self.call("check", rule(check(), owner=""))[0], 2)
        self.assertEqual(self.call("check", rule(check(), check()))[0], 2)

    def test_example_registry_is_complete_and_left_unapproved(self):
        folder = SKILL / "examples/internal-transfer"
        registry = json.loads((folder / "registry.json").read_text())
        self.assertEqual(verify.problems(copy.deepcopy(registry)), [])
        for item in registry["invariants"]:
            self.assertIsNone(item["approval"])
            for one in item["checks"]:
                self.assertTrue(all((folder / name).is_file() for name in one["files"]))


if __name__ == "__main__":
    unittest.main()
