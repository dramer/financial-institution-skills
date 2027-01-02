import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ASSET = Path(__file__).parents[1] / "skills/verification/formal-verification/assets/code_variants.py"
PATCH = "--- app/__init__.py\n+++ app/__init__.py\n@@ -1 +1 @@\n-VALUE = 1\n+VALUE = 2\n"


class CodeVariantTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "src/app").mkdir(parents=True)
        (self.root / "verification").mkdir()
        (self.root / "src/app/__init__.py").write_text("VALUE = 1\n")
        (self.root / "verification/proposed_fix.patch").write_text(PATCH)
        text = ASSET.read_text().replace("FAULTS = {", 'FAULTS = {\n    "off": ("__init__.py", "VALUE = ", "VALUE = -"),', 1)
        (self.root / "verification/code_variants.py").write_text(text)

    def value(self, choice):
        env = {k: v for k, v in os.environ.items() if k != "VERIFY_CODE"}
        env.update({"VERIFY_TMP": str(self.root), "PYTHONDONTWRITEBYTECODE": "1"}, **({"VERIFY_CODE": choice} if choice else {}))
        done = subprocess.run([sys.executable, "-c", "import code_variants; code_variants.use(); import app; print(app.VALUE)"],
                              cwd=self.root / "verification", env=env, text=True, capture_output=True)
        return done.stdout.strip()

    @unittest.skipUnless(shutil.which("patch"), "needs the patch command")
    def test_each_choice_loads_its_own_version_and_the_source_stays_the_same(self):
        seen = {c: self.value(c) for c in ("", "fix", "real+off", "fix+off", "typo", "fix+typo")}
        self.assertEqual(seen, {"": "1", "fix": "2", "real+off": "-1", "fix+off": "-2", "typo": "", "fix+typo": ""})
        self.assertEqual((self.root / "src/app/__init__.py").read_text(), "VALUE = 1\n")


if __name__ == "__main__":
    unittest.main()
