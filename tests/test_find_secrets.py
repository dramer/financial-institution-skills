import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parents[1] / "skills/general/hardcoded-secrets-check/scripts"))
from find_secrets import scan_text  # noqa: E402

# Made-up values, joined at run time so that no file here holds a secret-shaped string.
FAKE = "q7" + "Zk2" + "vB9xT"
PW = "Pass" + "word"


class FoundTests(unittest.TestCase):
    def kinds(self, text, settings=False):
        return [kind for _, kind, _ in scan_text(text, settings)]

    def test_connection_strings(self):
        for text, kind in [
            (f'"Server=db1;Database=core;User Id=app;{PW}={FAKE};"', "connection string with password"),
            (f'"{PW}={FAKE};Server=db1;"', "connection string with password"),
            (f"postgres://app:{FAKE}@db1:5432/core", "database URL with password"),
            (f"mongodb+srv://app:{FAKE}@cluster/core", "database URL with password"),
            (f"jdbc:sqlserver://db1;user=app;password={FAKE}", "JDBC URL with password"),
            ("AccountName=x;AccountKey=" + "aB3" * 14 + "==", "Azure storage or service bus key"),
        ]:
            with self.subTest(kind=kind):
                self.assertEqual(self.kinds(text), [kind])

    def test_named_values(self):
        for text in (f'const dbPassword = "{FAKE}";', f"api_key = '{FAKE}'", f'"clientSecret": "{FAKE}"',
                     f'let apiKey: &str = "{FAKE}";', f'<add key="DbPassword" value="{FAKE}" />'):
            with self.subTest(text=text.replace(FAKE, "...")):
                self.assertEqual(self.kinds(text), ["hardcoded secret"])
        self.assertEqual(self.kinds(f"DB_PASSWORD={FAKE}", settings=True), ["hardcoded secret"])
        self.assertEqual(self.kinds(f"  password: {FAKE}", settings=True), ["hardcoded secret"])

    def test_known_tokens(self):
        for text, kind in [("AKIA" + "Q7ZK2VB9XTPLMN34", "AWS access key"), ("ghp_" + "a1B2" * 9, "GitHub token"),
                           ("-----BEGIN RSA " + "PRIVATE KEY-----", "private key")]:
            self.assertEqual(self.kinds(text), [kind])

    def test_values_are_never_returned(self):
        self.assertNotIn(FAKE, repr(scan_text(f'password = "{FAKE}"\npostgres://a:{FAKE}@h/d')))


class CleanTests(unittest.TestCase):
    def test_placeholders_and_labels(self):
        for text in ('password = os.environ["DB_PASSWORD"]', 'password: "${DB_PASSWORD}"', 'password = "<your-password>"',
                     'apiKey: process.env.API_KEY', 'password = "changeme"', 'passwordLabel = "Enter your password"',
                     'const PASSWORD_FIELD = "password"', 'passwordKey = "user.password"', 'secretName = "{{ name }}"',
                     "postgres://app:${DB_PASSWORD}@db1/core", "postgres://user:password@localhost/db",
                     '"Server=db1;Integrated Security=true;"', "if password == other: pass"):
            with self.subTest(text=text):
                self.assertEqual(scan_text(text), [])
        self.assertEqual(scan_text("DB_PASSWORD=\nAPI_KEY=${KEY}\n", settings=True), [])


if __name__ == "__main__":
    unittest.main()
