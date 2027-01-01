#!/usr/bin/env python3
"""Check an identifier formats file before other skills rely on it.

Standard library only. Makes no network calls and writes no files.
"""
import argparse
import json
import re
import sys
from pathlib import Path

# Everyday values that an account pattern should not match.
ORDINARY = {
    "a year": "2026", "a date": "2026-03-15", "a compact date": "20260315", "a US date": "03/15/2026",
    "a time in seconds": "1773532800", "a time in milliseconds": "1773532800000", "a ZIP code": "32901",
    "a phone number": "321-555-0100", "a phone number without dashes": "3215550100", "an amount": "1234.56",
    "an IP address": "192.168.10.20", "a version": "10.4.0", "an HTTP status": "404",
    "a UUID": "3f2504e0-4f89-41d3-9a0c-0305e82c3301",
}
# Syntax that some of the target languages do not support in the same way.
NOT_PORTABLE = {
    "lookahead or lookbehind": re.compile(r"\(\?<?[=!]"),
    "a backreference": re.compile(r"\\[1-9]"),
    "a named group": re.compile(r"\(\?P?<[A-Za-z]"),
}
NESTED_REPEAT = re.compile(r"\([^()]*[+*][^()]*\)[+*{]")


def check(item):
    """Return (errors, warnings) for one format."""
    errors, warnings = [], []
    missing = [key for key in ("name", "regex", "match_examples", "no_match_examples") if not item.get(key)]
    if missing:
        return [f"missing {', '.join(missing)}"], []
    if item.get("level", "high") not in ("high", "medium"):
        errors.append("level must be high or medium")
    try:
        pattern = re.compile(item["regex"])
    except re.error as error:
        return errors + [f"the regex is not valid: {error}"], []
    if NESTED_REPEAT.search(item["regex"]):
        errors.append("a repeat inside a repeat can make matching very slow")
    for feature, test in NOT_PORTABLE.items():
        if test.search(item["regex"]):
            warnings.append(f"uses {feature}, which not every language supports")
    for text in item["match_examples"]:
        found = pattern.search(f"id {text}, ok")
        if not found or found[0] != text:
            errors.append(f"does not match the whole of {text}")
    for text in item["no_match_examples"]:
        if pattern.search(f"id {text}, ok"):
            errors.append(f"should not match {text}")
    for kind, text in ORDINARY.items():
        if pattern.search(f"id {text}, ok"):
            warnings.append(f"also matches {kind}")
    if not item.get("field_names"):
        warnings.append("has no field_names, so code is checked only for values")
    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        formats = json.loads(args.file.read_text(encoding="utf-8"))["formats"]
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(f"cannot read the formats file: {error}")
    failed = not formats
    for item in formats:
        errors, warnings = check(item)
        failed |= bool(errors)
        print(f"{'FAIL' if errors else 'OK'}  {item.get('name', 'unnamed format')}")
        for text in errors:
            print(f"      error: {text}")
        for text in warnings:
            print(f"      warning: {text}")
    if not formats:
        print("No formats in the file")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
