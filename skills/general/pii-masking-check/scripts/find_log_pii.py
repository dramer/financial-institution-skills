#!/usr/bin/env python3
"""Find code that writes logs and flag personal data going into them.

Reads JavaScript, TypeScript, Python, C#, Rust and Swift source files.
Standard library only. Makes no network calls, runs no scanned code and writes
no files. Output names the variable or field, never the value or source line.

This is a name-based search. It finds candidates to read, and can miss data
that reaches a log under an ordinary name. A clean result is not proof.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

LANGUAGES = {
    ".js": "js", ".jsx": "js", ".mjs": "js", ".cjs": "js", ".ts": "js", ".tsx": "js",
    ".mts": "js", ".cts": "js", ".py": "python", ".cs": "csharp", ".rs": "rust", ".swift": "swift",
}
SKIP_DIRS = {
    "node_modules", ".git", "dist", "build", "out", "bin", "obj", "target", "vendor", "venv",
    ".venv", "__pycache__", "Pods", "DerivedData", ".next", "coverage",
}
MAX_BYTES = 2_000_000

LEVELS = r"(?:trace|debug|info|log|notice|warn|warning|error|exception|critical|fatal|fault|verbose|silly|http)"
LOGGER = r"(?:[\w$]+\??\.|\bself\.|\bthis\.)*_?[\w$]*(?:log|logger|logging|LOG|Log|Logger)\??\.(?:\w+\([^()\n]*\)\.)?"
CALLS = {
    "js": [r"\bconsole\.(?:log|debug|info|warn|error|trace|table|dir)", LOGGER + LEVELS,
           r"\bSentry\.(?:captureMessage|captureException|addBreadcrumb|setUser|setContext|setExtra)",
           r"\bprocess\.std(?:out|err)\.write"],
    "python": [r"(?<![\w.])print", LOGGER + LEVELS, r"\bsys\.std(?:out|err)\.write",
               r"\bsentry_sdk\.(?:capture_message|capture_exception|set_user|set_context)"],
    "csharp": [r"\bConsole\.(?:Error\.)?Write(?:Line)?", r"\b(?:Debug|Trace)\.Write(?:Line)?",
               r"\b[\w.]*[lL]og(?:ger)?\.(?:Log(?:Trace|Debug|Information|Warning|Error|Critical)?|"
               r"Verbose|Debug|Information|Info|Warning|Warn|Error|Fatal|BeginScope)"],
    "rust": [r"\b(?:println|eprintln|print|eprint|dbg)!",
             r"\b(?:(?:log|tracing)::)?(?:trace|debug|info|warn|error|event|span|info_span|debug_span)!"],
    "swift": [r"(?<![\w.])(?:print|debugPrint|NSLog|os_log|dump)", LOGGER + LEVELS],
}
CALL_PATTERNS = {lang: re.compile("(?:" + "|".join(parts) + r")\s*(?=\()") for lang, parts in CALLS.items()}

# Word sequences, compared with the words inside an identifier.
HIGH = {
    "social security number": ["ssn", "social security", "tax id", "tin", "itin"],
    "card number": ["pan", "card number", "card num", "card no", "credit card", "debit card"],
    "card verification code": ["cvv", "cvv2", "cvc", "cid code", "security code", "card code"],
    "PIN": ["pin", "pin code", "pin block"],
    "account number": ["account number", "account num", "account no", "acct number", "acct num", "acct no", "iban"],
    "government ID": ["passport", "passport number", "drivers license", "driver license", "license number"],
    "password or secret": ["password", "passwd", "pwd", "passcode", "secret", "private key", "api key", "apikey",
                           "security answer", "otp"],
    "token or session": ["access token", "refresh token", "auth token", "id token", "session token", "bearer",
                         "jwt", "authorization", "cookie", "cookies", "session id", "token"],
}
MEDIUM = {
    "name": ["first name", "last name", "full name", "middle name", "surname", "member name", "customer name",
             "borrower name", "applicant name", "maiden name"],
    "email": ["email", "e mail", "email address"],
    "phone": ["phone", "phone number", "mobile number", "telephone"],
    "address": ["street", "street address", "home address", "mailing address", "postal code", "zip code", "zip"],
    "date of birth": ["dob", "birth date", "date of birth", "birthday", "birthdate"],
    "IP address or location": ["ip address", "client ip", "remote ip", "latitude", "longitude"],
    "financial detail": ["income", "salary", "credit score", "fico", "balance", "routing number"],
}
OBJECTS = {
    "body", "req", "request", "res", "response", "payload", "headers", "user", "member", "customer", "client",
    "applicant", "application", "borrower", "account", "card", "profile", "person", "contact", "transaction",
    "form", "params", "query", "state", "props", "dto", "model", "entity", "record",
}
ERRORS = {"err", "error", "e", "ex", "exc", "exception"}
# Words that show that the value is about the data, not the data.
SAFE_WORDS = {
    "masked", "redacted", "tokenized", "last4", "count", "length", "len", "size", "type", "kind", "valid",
    "invalid", "present", "missing", "exists", "expired", "expires", "expiry", "required", "enabled", "verified",
    "has", "is", "usage", "limit", "status", "changed", "updated",
}
# Endings that still mean the value itself.
VALUE_WORDS = {"value", "string", "str", "text", "raw", "plain", "input", "param", "received", "expected"}
MASK_CALL = re.compile(r"[\w$.:]*(?:mask|redact|scrub|sanitiz|sanitis|tokeniz|obfuscat|pseudonym)\w*\s*(?=\()", re.I)
SSN_VALUE = re.compile(r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)")
CARD_VALUE = re.compile(r"(?<!\d)\d(?:[ -]?\d){12,18}(?!\d)")
IDENTIFIER = re.compile(r"[A-Za-z_$][\w$]*")


def words(identifier):
    spaced = re.sub(r"([a-z0-9])([A-Z])|([A-Z])(?=[A-Z][a-z])", lambda m: f"{m[1]}_{m[2]}" if m[1] else f"{m[3]}_",
                    identifier)
    return [w.lower() for w in re.split(r"[_$\W]+", spaced) if w]


def names_value(parts, phrase):
    """True when the identifier ends in the phrase, so "email_result" does not match "email"."""
    target = phrase.split()
    while len(parts) > len(target) and parts[-1] in VALUE_WORDS:
        parts = parts[:-1]
    tail = parts[-len(target):]
    return tail == target or tail == target[:-1] + [target[-1] + "s"]


def classify(identifier, extra=()):
    """Return (level, kind) for a name. `extra` holds (level, kind, phrase) from a formats file."""
    parts = words(identifier)
    if SAFE_WORDS & set(parts):
        return None
    for level, kind, phrase in extra:
        if names_value(parts, phrase):
            return level, kind
    for level, groups in (("high", HIGH), ("medium", MEDIUM)):
        for kind, phrases in groups.items():
            if any(names_value(parts, phrase) for phrase in phrases):
                return level, kind
    return None


def luhn(text):
    digits = [int(c) for c in text if c.isdigit()]
    total = sum(d if i % 2 == 0 else (d * 2 - 9 if d > 4 else d * 2) for i, d in enumerate(reversed(digits)))
    return total % 10 == 0


def string_end(text, start):
    """Return (content_start, content_end, next_index) for the string at start."""
    quote = text[start]
    triple = text.startswith(quote * 3, start) and quote != "`"
    mark = quote * 3 if triple else quote
    i = start + len(mark)
    begin = i
    while i < len(text):
        if text[i] == "\\" and not text.startswith("\\(", i):
            i += 2
        elif text.startswith("${", i) or text.startswith("\\(", i):
            i = balanced(text, i + 1)
        elif text.startswith(mark, i):
            return begin, i, i + len(mark)
        else:
            i += 1
    return begin, len(text), len(text)


def balanced(text, start):
    """Return the index after the bracket that closes the one at start."""
    depth, i = 0, start
    while i < len(text):
        c = text[i]
        if c in "\"`" or (c == "'" and quote_opens(text, i)):
            i = string_end(text, i)[2]
            continue
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return len(text)


def quote_opens(text, i):
    # A Rust lifetime such as &'a has no closing quote nearby.
    return text.find("'", i + 1) != -1 and not re.match(r"'[a-z_]+\b(?!')", text[i:i + 20]) or \
        re.match(r"'[^'\n]*'", text[i:]) is not None


def split_strings(text):
    """Separate code from string text. Interpolated expressions count as code."""
    code, literals, fields, i = [], [], [], 0
    while i < len(text):
        c = text[i]
        if c in "\"`" or (c == "'" and quote_opens(text, i)):
            begin, end, nxt = string_end(text, i)
            literal, j = [], begin
            while j < end:
                if text.startswith("${", j) or text.startswith("\\(", j):
                    close = balanced(text, j + 1)
                    code.append(" " + text[j + 2:close - 1] + " ")
                    j = close
                elif text[j] == "{" and (field := re.match(r"\{@?([^{}]*)\}", text[j:end])):
                    fields.append(field[0])
                    j += field.end()
                else:
                    literal.append(text[j])
                    j += 1
            literals.append("".join(literal))
            code.append(" _str_ ")
            i = nxt
        else:
            code.append(c)
            i += 1
    return "".join(code), literals, fields


def remove_masked(code):
    while match := MASK_CALL.search(code):
        code = code[:match.start()] + " " + code[balanced(code, match.end()):]
    return code


def inspect(arguments, language, formats=()):
    """Return {(level, kind, name)} for one log call's arguments."""
    extra = [(f["level"], f["name"], phrase) for f in formats for phrase in f["phrases"]]
    found = set()
    code, literals, fields = split_strings(arguments)
    for literal in literals:
        if SSN_VALUE.search(literal):
            found.add(("high", "social security number", "value written in the code"))
        if any(luhn(m[0]) for m in CARD_VALUE.finditer(literal)):
            found.add(("high", "card number", "value written in the code"))
        for f in formats:
            if f["pattern"].search(literal):
                found.add((f["level"], f["name"], "value written in the code"))
    for field in fields:
        inner = field.strip("{}")
        if inner.startswith("@"):
            found.add(("review", "whole object", inner[1:]))
        if language == "rust":
            inner = inner.split(":")[0]
        code += " " + re.split(r"[:!](?!=)", inner)[0] + " "
    code = remove_masked(code)
    if language == "swift":
        # Keep only what Swift would write in clear text or might by default.
        code = re.sub(r"([\w.]+)\s*,\s*privacy:\s*\.(?:private|sensitive)(?:\([^)]*\))?", " ", code)
    for match in IDENTIFIER.finditer(code):
        name = match[0]
        before, after = code[:match.start()].rstrip(), code[match.end():].lstrip()
        if result := classify(name, extra):
            if not after.startswith("("):
                found.add((*result, name))
            continue
        # A bare object: not "user.id", not "user(", not the key in "user: x".
        if after[:1] in (".", "(", "[", ":", "=") and not after.startswith("==") or after.startswith("?."):
            continue
        parts = words(name)
        if parts and parts[-1] in OBJECTS and not SAFE_WORDS & set(parts):
            # "x.status" has already been read as a field, so only objects reach here.
            found.add(("review", "whole object", name))
        elif name.lower() in ERRORS and not before.endswith("."):
            found.add(("review", "error object", name))
    # A template field and its argument, such as {Email} and email, are one finding.
    unique = {}
    for level, kind, name in sorted(found, reverse=True):
        unique[(level, kind, "".join(words(name)))] = (level, kind, name)
    return set(unique.values())


def blank_comments(text, language):
    """Replace comments with spaces so that line numbers stay the same."""
    out, i = list(text), 0
    while i < len(text):
        c = text[i]
        if c in "\"`" or (c == "'" and quote_opens(text, i)):
            i = max(string_end(text, i)[2], i + 1)
            continue
        end = None
        if language == "python":
            if c == "#":
                end = text.find("\n", i)
        elif text.startswith("//", i):
            end = text.find("\n", i)
        elif text.startswith("/*", i):
            end = text.find("*/", i)
            end = end + 2 if end != -1 else -1
        if end is not None:
            end = len(text) if end == -1 else end
            for j in range(i, end):
                if out[j] != "\n":
                    out[j] = " "
            i = end
        else:
            i += 1
    return "".join(out)


def scan_text(text, language, formats=()):
    text = blank_comments(text, language)
    calls, findings = 0, []
    for match in CALL_PATTERNS[language].finditer(text):
        calls += 1
        end = balanced(text, match.end())
        for level, kind, name in inspect(text[match.end() + 1:end - 1], language, formats):
            findings.append({"line": text.count("\n", 0, match.start()) + 1, "call": match[0].strip(),
                             "level": level, "kind": kind, "name": name})
    return calls, findings


def load_formats(path):
    """Read a formats file written by the identifier-formats-setup skill."""
    formats = []
    for item in json.loads(path.read_text(encoding="utf-8"))["formats"]:
        formats.append({"name": item["name"], "level": item.get("level", "high"),
                        "pattern": re.compile(item["regex"]),
                        "phrases": [" ".join(words(n)) for n in item.get("field_names", [])]})
        if formats[-1]["level"] not in ("high", "medium"):
            raise ValueError(f"{item['name']}: level must be high or medium")
    return formats


def source_files(root):
    if root.is_file():
        yield root
        return
    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(names):
            path = Path(folder, name)
            if path.suffix in LANGUAGES and not path.is_symlink():
                yield path


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", type=Path, help="file or folder to read")
    parser.add_argument("--json", action="store_true", help="print JSON")
    parser.add_argument("--fail-on", choices=["high", "medium", "review"],
                        help="exit with code 1 when a finding is at or above this level")
    parser.add_argument("--formats", type=Path, help="JSON file with your organization's own number formats")
    parser.add_argument("--show-errors", action="store_true", help="list each logged error object, not only the count")
    args = parser.parse_args()
    if not args.path.exists():
        parser.error(f"not found: {args.path}")

    try:
        formats = load_formats(args.formats) if args.formats else []
    except (OSError, ValueError, KeyError, TypeError, re.error) as error:
        parser.error(f"cannot use the formats file: {error}")

    order = ["high", "medium", "review"]
    files = calls = 0
    findings, skipped = [], []
    for path in source_files(args.path):
        if path.suffix not in LANGUAGES or path.stat().st_size > MAX_BYTES:
            skipped.append(str(path))
            continue
        files += 1
        count, found = scan_text(path.read_text(encoding="utf-8", errors="replace"),
                                 LANGUAGES[path.suffix], formats)
        calls += count
        findings += [{"file": str(path), **item} for item in found]
    findings.sort(key=lambda f: (order.index(f["level"]), f["file"], f["line"], f["name"]))

    if args.json:
        print(json.dumps({"files": files, "log_calls": calls, "skipped": skipped, "findings": findings}, indent=2))
    else:
        hidden = 0
        for f in findings:
            if f["kind"] == "error object" and not args.show_errors:
                hidden += 1
                continue
            print(f"{f['level'].upper():7}{f['file']}:{f['line']}  {f['call']}  {f['kind']}: {f['name']}")
        totals = ", ".join(f"{sum(f['level'] == level for f in findings)} {level}" for level in order)
        print(f"\n{files} files, {calls} log calls: {totals}")
        if hidden:
            print(f"{hidden} of the review items are logged error objects. Use --show-errors to list them.")
        for path in skipped:
            print(f"Not read: {path}")
    if args.fail_on and any(order.index(f["level"]) <= order.index(args.fail_on) for f in findings):
        sys.exit(1)


if __name__ == "__main__":
    main()
