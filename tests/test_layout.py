import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]


class LayoutTests(unittest.TestCase):
    def test_every_skill_is_in_a_folder_the_plugin_loads(self):
        folders = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())["skills"]
        loaded = {path for folder in folders for path in (ROOT / folder).glob("*/SKILL.md")}
        self.assertEqual(loaded, set((ROOT / "skills").rglob("SKILL.md")))

    def test_links_in_the_lists_work(self):
        for page in ("README.md", "CATALOG.md"):
            for target in re.findall(r"\]\((?!http|#)([^)]+)\)", (ROOT / page).read_text()):
                self.assertTrue((ROOT / target).exists(), f"{page}: {target}")


if __name__ == "__main__":
    unittest.main()
