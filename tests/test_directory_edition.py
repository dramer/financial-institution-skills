"""The directory edition must hold only files that the directory takes from anyone."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
EDITION = ROOT / "directory-edition"
FULL = {path.parent.name: path.parent for path in (ROOT / "skills").rglob("SKILL.md")}
FILES = [path for path in EDITION.rglob("*") if path.is_file()]
TEXT = [path for path in FILES if path.suffix != ".png"]
# Pages that differ from the full edition on purpose, because that one has scripts.
OWN = {"SKILL.md", "tools.md", "rules-page.md", "storing-secrets.md"}


def manifest(folder):
    return json.loads((folder / ".claude-plugin/plugin.json").read_text())


class DirectoryEditionTests(unittest.TestCase):
    def test_only_accepted_files(self):
        for path in FILES:
            with self.subTest(path=path):
                self.assertTrue(path.suffix in {".md", ".json", ".png"} or path.name == "LICENSE")
                self.assertFalse(path.read_bytes().startswith(b"#!"))
        self.assertLess(sum(path.stat().st_size for path in TEXT), 500 * 1024)

    def test_no_page_relies_on_a_script(self):
        for path in TEXT:
            with self.subTest(path=path):
                self.assertNotRegex(path.read_text(), r"scripts/|verify\.py|receipts|\.\./(?:examples|assets)")

    def test_no_page_starts_a_command_when_it_loads(self):
        # Claude Code runs the text between backticks that follow an exclamation mark.
        for path in EDITION.rglob("*.md"):
            self.assertNotIn("!`", path.read_text(), path)

    def test_links_work(self):
        for path in EDITION.rglob("*.md"):
            for target in re.findall(r"\]\((?!http|#)([^)]+)\)", path.read_text()):
                self.assertTrue((path.parent / target).exists(), f"{path}: {target}")

    def test_shared_pages_match_the_full_edition(self):
        for path in (EDITION / "skills").rglob("*.*"):
            skill, *rest = path.relative_to(EDITION / "skills").parts
            if path.name not in OWN or skill == "quality-requirements-interview":
                self.assertEqual(path.read_bytes(), FULL[skill].joinpath(*rest).read_bytes(), path)

    def test_same_name_and_version(self):
        for field in ("name", "version"):
            self.assertEqual(manifest(EDITION)[field], manifest(ROOT)[field])


if __name__ == "__main__":
    unittest.main()
