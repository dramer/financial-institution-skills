#!/usr/bin/env python3
"""Check log files for values that look like personal data.

Use it on logs from a test run with made-up data, to prove that masking works.
Standard library only. Makes no network calls and writes no files. Output
names the kind of value and its line, never the value.
"""
import argparse
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from find_log_pii import CARD_VALUE, SSN_VALUE, load_formats, luhn  # noqa: E402

PATTERNS = [
    ("email", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]*[A-Za-z]{2,}")),
    ("US phone number", re.compile(r"(?<![\d.-])(?:\+?1[ .-]?)?(?:\(\d{3}\) ?|\d{3}[.-])\d{3}[.-]\d{4}(?![\d-])")),
    ("signed token (JWT)", re.compile(r"\beyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]*")),
    ("bearer token", re.compile(r"\bBearer\s+[\w.~+/-]{16,}", re.I)),
]


def kinds_in(line, formats=()):
    found = [name for name, pattern in PATTERNS if pattern.search(line)]
    if SSN_VALUE.search(line):
        found.append("social security number")
    # Cards start with 2 to 6, which leaves out timestamps in milliseconds.
    if any(m[0][0] in "23456" and luhn(m[0]) for m in CARD_VALUE.finditer(line)):
        found.append("card number")
    return found + [f["name"] for f in formats if f["pattern"].search(line)]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("logs", type=Path, nargs="+", help="log files")
    parser.add_argument("--formats", type=Path, help="JSON file with your organization's own number formats")
    args = parser.parse_args()
    try:
        formats = load_formats(args.formats) if args.formats else []
        lines = total = 0
        for path in args.logs:
            with path.open(encoding="utf-8", errors="replace") as stream:
                for number, line in enumerate(stream, 1):
                    lines += 1
                    for kind in kinds_in(line, formats):
                        total += 1
                        print(f"{path}:{number}  {kind}")
    except (OSError, ValueError, KeyError, TypeError, re.error) as error:
        parser.error(str(error))
    print(f"\n{lines} lines read, {total} possible values found")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
