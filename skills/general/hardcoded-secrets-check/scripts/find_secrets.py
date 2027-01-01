#!/usr/bin/env python3
"""Find connection strings, passwords, keys and tokens written in files.

Standard library only. Makes no network calls and writes no files. Output
gives the file, line and kind of secret, never the value. It reads the files
as they are now. Use a history scanner for secrets in earlier commits.
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "dist", "build", "out", "bin", "obj", "target", "vendor", "venv", ".venv",
             "__pycache__", "Pods", "DerivedData", ".next", "coverage"}
SKIP_NAMES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "Cargo.lock", "poetry.lock", "uv.lock", "go.sum"}
SKIP_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip", ".gz", ".woff", ".woff2", ".ttf",
                 ".map", ".svg", ".dll", ".exe", ".so", ".dylib", ".mp4", ".sqlite", ".db"}
KEY_FILES = {".pem", ".key", ".p12", ".pfx", ".jks", ".keystore", ".p8", ".mobileprovision"}
MAX_BYTES = 2_000_000

# (kind, pattern). A group named "value" is checked for placeholders.
PATTERNS = [
    ("private key", r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----"),
    ("database URL with password",
     r"\b(?:postgres(?:ql)?|mysql|mariadb|mongodb(?:\+srv)?|redis|rediss|amqps?|mssql|sqlserver|oracle)"
     r"(?:\+\w+)?://[^\s:/@'\"]*:(?P<value>[^\s@'\"]+)@"),
    ("connection string with password",
     r"(?i)\b(?:server|data source|host|addr(?:ess)?|user id|uid|initial catalog|database)\s*=[^'\"\n]*?"
     r";\s*(?:password|pwd)\s*=\s*(?P<value>[^;'\"\n]+)"),
    ("connection string with password",
     r"(?i)\b(?:password|pwd)\s*=\s*(?P<value>[^;'\"\n]+);[^'\"\n]*\b(?:server|data source|host|user id|uid|database)\s*="),
    ("JDBC URL with password", r"(?i)\bjdbc:[^\s'\"]+[?;&]password=(?P<value>[^\s&;'\"]+)"),
    ("Azure storage or service bus key", r"\b(?:AccountKey|SharedAccessKey)=(?P<value>[A-Za-z0-9+/]{30,}={0,2})"),
    ("URL with password", r"\bhttps?://[^\s:/@'\"]+:(?P<value>[^\s/@'\"]+)@"),
    ("AWS access key", r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    ("GitHub token", r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_\w{60,})"),
    ("GitLab token", r"\bglpat-[\w-]{20,}"),
    ("Slack token", r"\bxox[abposr]-[\w-]{20,}"),
    ("Stripe live key", r"\b[sr]k_live_[A-Za-z0-9]{16,}"),
    ("Google API key", r"\bAIza[\w-]{35}"),
    ("Anthropic API key", r"\bsk-ant-[\w-]{20,}"),
    ("OpenAI API key", r"\bsk-(?:proj-|svcacct-)[\w-]{20,}"),
    ("SendGrid key", r"\bSG\.[\w-]{20,}\.[\w-]{20,}"),
    ("npm token", r"\bnpm_[A-Za-z0-9]{36}\b"),
    ("signed token (JWT)", r"\beyJ[\w-]{10,}\.eyJ[\w-]{10,}\.[\w-]{10,}"),
    ("bearer token", r"(?i)\bauthorization['\"]?\s*[:=]\s*['\"`]?(?:bearer|basic)\s+(?P<value>[\w.~+/=-]{16,})"),
]
PATTERNS = [(kind, re.compile(pattern)) for kind, pattern in PATTERNS]

SECRET_NAME = (r"[\w.-]*(?:password|passwd|passphrase|pwd|secret|api[_-]?key|access[_-]?key|private[_-]?key|"
               r"auth[_-]?token|access[_-]?token|refresh[_-]?token|client[_-]?secret|encryption[_-]?key|"
               r"connection[_-]?string)")
# name = "value", "name": "value", name: 'value'
QUOTED = re.compile(rf"(?i)(?P<name>{SECRET_NAME})[\"']?\s*(?::\s*[\w?<>&' ]+\s*)?(?:=>|:=|[:=])\s*[@$brf]*(?P<q>[\"'`])(?P<value>[^\"'`\n]+)(?P=q)")
# NAME=value in settings files
UNQUOTED = re.compile(rf"(?im)^\s*(?:export\s+|-\s+)?(?P<name>{SECRET_NAME})\s*[:=]\s*(?P<value>[^\s\"'#][^\s#]*)")
SETTINGS = {".env", ".ini", ".cfg", ".conf", ".properties", ".yml", ".yaml", ".toml", ".tfvars"}
# XML and .NET config: <add key="DbPassword" value="..." />
XML = re.compile(rf"(?i)(?:key|name)\s*=\s*\"(?P<name>{SECRET_NAME})\"\s+(?:value|connectionString)\s*=\s*\"(?P<value>[^\"]+)\"")

PLACEHOLDER = re.compile(
    r"(?i)^(?:$|null|none|nil|true|false|undefined|string|password|passwd|pwd|secret|token|user|test|example|"
    r"\*+|x+|\.+|-+)$|\$\{|\$\(|\{\{|%\(|%[\w]+%|^\$\w+|^<.*>$|^\{.*\}$|^\[.*\]$|^#\{|\{\w*\}|"
    r"your[_ -]|change[_ -]?me|change[_ -]?it|replace[_ -]?me|placeholder|redacted|dummy|example|"
    r"^process\.env|^os\.environ|^env[.:(]|^secrets\.|keyvault|^arn:|^vault:|^projects/|^!")


def entropy(text):
    return -sum(n / len(text) * math.log2(n / len(text)) for n in Counter(text).values())


def looks_like_text(value):
    """Labels, messages and identifiers such as "Enter your password" or "auth.password"."""
    return " " in value.strip() or re.fullmatch(r"[a-z]+(?:[._/-][a-z]+)+", value) is not None \
        or value.startswith(("/", "./", "http://", "https://"))


def scan_text(text, settings=False):
    """Return sorted [(line, kind, name)] for one file."""
    found = {}

    def add(position, kind, name=""):
        line = text.count("\n", 0, position) + 1
        # The most specific kind comes first and wins for the line.
        found.setdefault(line, (kind, name))

    for kind, pattern in PATTERNS:
        for match in pattern.finditer(text):
            value = match.groupdict().get("value")
            if value is None or not PLACEHOLDER.search(value.strip()):
                add(match.start(), kind)
    for pattern in (QUOTED, XML) + ((UNQUOTED,) if settings else ()):
        for match in pattern.finditer(text):
            value = match["value"].strip()
            if len(value) < 6 or PLACEHOLDER.search(value) or looks_like_text(value):
                continue
            # A plain word is usually a label. Passwords rarely are one.
            if value.isalpha() and (value.islower() or value.istitle() or value.isupper()) and entropy(value) < 3.3:
                continue
            if words_match(match["name"], value):
                continue
            add(match.start("name"), "hardcoded secret", match["name"])
    return [(line, *found[line]) for line in sorted(found)]


def words_match(name, value):
    """True for password = "userPassword" and similar, where the value is only a field name."""
    def simple(text):
        return re.sub(r"[^a-z]", "", text.lower())
    short, long = sorted((simple(name), simple(value)), key=len)
    return not re.search(r"\d", value) and short != "" and (short in long) and re.fullmatch(r"[\w.-]+", value) is not None


def is_settings(path):
    return path.suffix in SETTINGS or path.name.startswith(".env") or ".env." in path.name


def source_files(root):
    if root.is_file():
        yield root
        return
    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(names):
            path = Path(folder, name)
            if name not in SKIP_NAMES and path.suffix.lower() not in SKIP_SUFFIXES and not path.is_symlink():
                yield path


def tracked_files(root):
    """Return the files git tracks under root, or None outside a repository."""
    folder = root if root.is_dir() else root.parent
    try:
        result = subprocess.run(["git", "-C", str(folder), "ls-files", "-z"], capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    return {(folder / os.fsdecode(name)).resolve() for name in result.stdout.split(b"\0") if name}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", type=Path, help="file or folder to read")
    parser.add_argument("--json", action="store_true", help="print JSON")
    args = parser.parse_args()
    if not args.path.exists():
        parser.error(f"not found: {args.path}")

    tracked = tracked_files(args.path)
    files, findings, skipped = 0, [], []
    for path in source_files(args.path):
        in_git = None if tracked is None else path.resolve() in tracked
        if path.suffix.lower() in KEY_FILES and path.suffix.lower() != ".pem":
            findings.append({"file": str(path), "line": 0, "kind": "key or certificate file", "name": "", "in_git": in_git})
            continue
        if path.stat().st_size > MAX_BYTES:
            skipped.append(str(path))
            continue
        data = path.read_bytes()
        if b"\0" in data[:4096] and not data.startswith((b"\xff\xfe", b"\xfe\xff")):
            continue
        encoding = "utf-16" if data.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8"
        files += 1
        for line, kind, name in scan_text(data.decode(encoding, errors="replace"), is_settings(path)):
            findings.append({"file": str(path), "line": line, "kind": kind, "name": name, "in_git": in_git})

    if args.json:
        print(json.dumps({"files": files, "skipped": skipped, "findings": findings}, indent=2))
    else:
        for f in findings:
            state = {True: "in git", False: "not in git", None: "no git"}[f["in_git"]]
            print(f"{f['file']}:{f['line']}  {f['kind']}{': ' + f['name'] if f['name'] else ''}  ({state})")
        print(f"\n{files} files read, {len(findings)} possible secrets")
        for path in skipped:
            print(f"Not read, too large: {path}")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
