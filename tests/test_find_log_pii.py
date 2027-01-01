import re
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parents[1] / "skills/general/pii-masking-check/scripts"))
from find_log_pii import scan_text  # noqa: E402


def scan(language, source):
    calls, findings = scan_text(source, language)
    return calls, {(f["level"], f["name"]) for f in findings}


class FlaggedTests(unittest.TestCase):
    CASES = [
        ("js", "logger.info({ ssn: member.ssn }, 'saved')", ("high", "ssn")),
        ("js", "console.log(`Card ${card.cardNumber} declined`)", ("high", "cardNumber")),
        ("js", "this.logger.debug('login', user.email)", ("medium", "email")),
        ("js", "req.log.info(req.body)", ("review", "body")),
        ("js", "console.log(JSON.stringify(member))", ("review", "member")),
        ("js", "console.log(\n  'x',\n  accountNumber,\n)", ("high", "accountNumber")),
        ("js", "logger.error(err)", ("review", "err")),
        ("js", "logger.child({ a: 1 }).info(password)", ("high", "password")),
        ("python", "logger.info(f'Member {member.last_name} called')", ("medium", "last_name")),
        ("python", "logging.warning('bad ssn %s', ssn)", ("high", "ssn")),
        ("python", "print(date_of_birth)", ("medium", "date_of_birth")),
        ("csharp", '_logger.LogInformation("Member {Email}", member.Email);', ("medium", "Email")),
        ("csharp", '_logger.LogInformation($"SSN {member.Ssn}");', ("high", "Ssn")),
        ("csharp", 'Log.Information("Saved {@Member}", m);', ("review", "Member")),
        ("rust", 'info!("card {card_number}");', ("high", "card_number")),
        ("rust", 'tracing::error!(email = %user.email, "failed");', ("medium", "email")),
        ("rust", 'println!("{:?}", member);', ("review", "member")),
        ("swift", 'logger.info("Email \\(user.email, privacy: .public)")', ("medium", "email")),
        ("swift", 'print("SSN \\(ssn)")', ("high", "ssn")),
    ]

    def test_flagged(self):
        for language, source, expected in self.CASES:
            with self.subTest(source=source):
                self.assertIn(expected, scan(language, source)[1])

    def test_literal_values(self):
        for source in ("console.log('ssn 123-45-6789')", "console.log('4111 1111 1111 1111')"):
            self.assertEqual(scan("js", source)[1], {("high", "value written in the code")})


class CleanTests(unittest.TestCase):
    CASES = [
        ("js", "logger.info({ memberId: member.id, last4: card.last4 }, 'saved')"),
        ("js", "logger.info('Password reset email sent')"),
        ("js", "logger.info(maskEmail(user.email))"),
        ("js", "logger.info(`Sent to ${maskEmail(user.email)}`)"),
        ("js", "logger.info({ tokenCount, emailVerified: user.emailVerified })"),
        ("js", "logger.info('status', res.statusCode)"),
        ("python", "logger.info('saved %s', redact(ssn))"),
        ("csharp", '_logger.LogInformation("Saved {MemberId}", member.Id);'),
        ("rust", 'info!(member_id = %member.id, "saved");'),
        ("swift", 'logger.info("Email \\(user.email, privacy: .private)")'),
        ("js", "logger.info('order 1234567890123')"),
        ("rust", 'info!("{} {}", send_email_result, token_id);'),
        ("rust", 'info!("{:?}", masked_request_body);'),
    ]

    def test_clean(self):
        for language, source in self.CASES:
            with self.subTest(source=source):
                self.assertEqual(scan(language, source), (1, set()))

    def test_comments_and_ordinary_code_are_ignored(self):
        self.assertEqual(scan("js", "// console.log(ssn)\n/* logger.info(ssn) */\nsave(ssn)"), (0, set()))
        self.assertEqual(scan("python", "# print(ssn)\nsave(ssn)"), (0, set()))

    def test_institution_formats(self):
        formats = [{"name": "share number", "level": "high", "pattern": re.compile(r"\bS\d{6}\b"),
                    "phrases": ["share ref"]}]
        for source in ("console.log(shareRef)", "console.log('S123456')"):
            self.assertEqual(scan("js", source)[1], set())
            self.assertEqual(len(scan_text(source, "js", formats)[1]), 1)

    def test_template_field_and_argument_count_once(self):
        _, findings = scan_text('_logger.LogInformation("x {Email}", email);', "csharp")
        self.assertEqual(len(findings), 1)

    def test_line_numbers_and_apostrophes(self):
        _, findings = scan_text("fn f<'a>(x: &'a str) {}\n// it's fine\ninfo!(\"{}\", ssn);", "rust")
        self.assertEqual([(f["line"], f["name"]) for f in findings], [(3, "ssn")])


if __name__ == "__main__":
    unittest.main()
