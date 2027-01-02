#!/usr/bin/env python3
"""Run the checks in an invariant registry, and report what the evidence supports.

  verify.py digest REGISTRY          print the value an approval must quote
  verify.py run REGISTRY [--only ID] run the checks and save receipts
  verify.py check REGISTRY           compare receipts with the files as they are now

`run` starts the commands listed in the registry, without a shell. Read them first.
Exit codes for `check`: 0 gate passed, 1 gate failed, 2 registry is not valid.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

LABELS = {"proof": "Proven", "model-check": "Model checked", "test": "Tested"}
MEANING = ("id", "statement", "property", "scope", "assumptions", "exclusions")
TEXT = ("id", "name", "statement", "property", "scope", "source", "owner")


def digest(value):
    text = json.dumps(value, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def meaning(invariant):
    return digest({field: invariant[field] for field in MEANING})


def problems(registry):
    found, seen = [], set()
    invariants = registry.get("invariants")
    if not isinstance(invariants, list) or not invariants:
        return ["invariants: at least one is needed"]
    for invariant in invariants:
        name = invariant.get("id", "(no id)")
        if name in seen:
            found.append(f"{name}: id is used twice")
        seen.add(name)
        for field in TEXT:
            if not isinstance(invariant.get(field), str) or not invariant[field].strip():
                found.append(f"{name}: {field} is missing")
        for field in ("assumptions", "exclusions", "checks"):
            if not isinstance(invariant.get(field), list):
                found.append(f"{name}: {field} must be a list")
        if invariant.get("criticality") not in ("critical", "normal"):
            found.append(f"{name}: criticality must be critical or normal")
        approval = invariant.get("approval")
        if approval is not None and (not isinstance(approval, dict) or not all(
                approval.get(field) for field in ("by", "role", "date", "digest"))):
            found.append(f"{name}: approval needs by, role, date and digest")
        ids = set()
        for check in invariant.get("checks") or []:
            label = f"{name}/{check.get('id', '(no id)')}"
            if not check.get("id") or check["id"] in ids:
                found.append(f"{label}: id is missing or used twice")
            ids.add(check.get("id"))
            if check.get("method") not in LABELS:
                found.append(f"{label}: method must be one of {', '.join(LABELS)}")
            if check.get("target") not in ("model", "implementation"):
                found.append(f"{label}: target must be model or implementation")
            for field in ("command", "files"):
                if not isinstance(check.get(field), list) or not check[field]:
                    found.append(f"{label}: {field} must be a list with at least one item")
            if not check.get("limits"):
                found.append(f"{label}: limits is missing. Say what the check does not cover")
            sign = check.get("counterexample")
            if not isinstance(sign, dict) or not sign.get("exit_codes") or not sign.get("text"):
                found.append(f"{label}: counterexample needs exit_codes and text")
            elif 0 in sign["exit_codes"]:
                found.append(f"{label}: exit code 0 cannot mean a counterexample")
            control = check.get("control")
            if control is not None and (not isinstance(control, dict) or not control.get("command")):
                found.append(f"{label}: control needs a command")
    return found


def file_hashes(root, names):
    hashes = {}
    for name in names:
        path = root / name
        hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
    return hashes


def execute(root, check, spec):
    """Return (outcome, exit code, output). Only a recognized result is conclusive."""
    with tempfile.TemporaryDirectory() as scratch:
        env = {**os.environ, "VERIFY_TMP": scratch, "PYTHONDONTWRITEBYTECODE": "1",
               **spec.get("env", {})}
        command = []
        for part in spec["command"]:
            part = part.replace("{python}", sys.executable)
            for key, value in env.items():
                part = part.replace("${" + key + "}", value)
            if "${" in part:
                return "inconclusive", None, f"Not run: {part} is not set"
            command.append(part)
        try:
            done = subprocess.run(command, cwd=root, env=env, text=True, errors="replace",
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  stdin=subprocess.DEVNULL,
                                  timeout=check.get("timeout_seconds", 300))
        except subprocess.TimeoutExpired:
            return "inconclusive", None, "Stopped: time limit reached"
        except OSError as error:
            return "inconclusive", None, f"Not run: {error}"
    sign = check["counterexample"]
    if done.returncode == 0:
        return "holds", 0, done.stdout
    if done.returncode in sign["exit_codes"] and sign["text"] in done.stdout:
        return "counterexample", done.returncode, done.stdout
    return "inconclusive", done.returncode, done.stdout


def commit(root):
    try:
        done = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, text=True,
                              capture_output=True)
    except OSError:
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def run(registry, root, receipts, only):
    for invariant in registry["invariants"]:
        if only and invariant["id"] != only:
            continue
        for check in invariant["checks"]:
            key = f"{invariant['id']}/{check['id']}"
            before = file_hashes(root, check["files"])
            start = time.monotonic()
            outcome, code, output = execute(root, check, check)
            receipt = {
                "outcome": outcome, "exit_code": code, "output": output[-3000:],
                "control": None, "check": digest(check), "meaning": meaning(invariant),
                "files": before, "commit": commit(root),
                "ran_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            }
            if check.get("control"):
                caught, _, told = execute(root, check, check["control"])
                receipt["control"] = "caught" if caught == "counterexample" else "missed"
                receipt["control_output"] = told[-3000:]
            if file_hashes(root, check["files"]) != before:
                receipt["outcome"] = "inconclusive"
                receipt["output"] = "A listed file changed during the run"
            receipt["seconds"] = round(time.monotonic() - start, 1)
            receipts[key] = receipt
            print(f"{key}: {receipt['outcome']}, broken version: {receipt['control'] or 'none'} "
                  f"({receipt['seconds']} s)")
            if outcome == "inconclusive" or receipt["control"] == "missed":
                shown = output if outcome == "inconclusive" else receipt["control_output"]
                print("  " + "\n  ".join(shown.strip().splitlines()[-8:]))


def label(root, invariant, check, receipt):
    """Return (label, whether it supports the invariant)."""
    if receipt is None:
        return "Not run", False
    if (receipt["check"] != digest(check) or receipt["meaning"] != meaning(invariant)
            or receipt["files"] != file_hashes(root, check["files"])
            or None in receipt["files"].values()):
        return "Out of date", False
    if receipt["outcome"] == "counterexample":
        return "Disproven", False
    if receipt["outcome"] != "holds":
        return "Inconclusive", False
    if receipt["control"] == "missed":
        return "Inconclusive (missed the broken version)", False
    if receipt["control"] is None:
        return f"{LABELS[check['method']]}, never shown to fail", invariant["criticality"] != "critical"
    return LABELS[check["method"]], True


def assess(registry, root, receipts):
    rows, failures = [], []
    for invariant in registry["invariants"]:
        name, critical = invariant["id"], invariant["criticality"] == "critical"
        approval = invariant.get("approval")
        if not approval:
            state = "Not approved"
        elif approval["digest"] != meaning(invariant):
            state = "Changed since approval"
        else:
            state = f"Approval recorded: {approval['by']}, {approval['date']}"
        if critical and not state.startswith("Approval"):
            failures.append(f"{name}: {state.lower()}")
        covered = False
        for check in invariant["checks"]:
            text, good = label(root, invariant, check, receipts.get(f"{name}/{check['id']}"))
            rows.append((name, state, check["id"], check["target"], text, check["limits"]))
            covered |= good and check["target"] == "implementation"
            if text == "Disproven" or (critical and not good):
                failures.append(f"{name}/{check['id']}: {text.lower()}")
        if not invariant["checks"]:
            rows.append((name, state, "none", "none", "Not run", "No checks"))
        if critical and not covered:
            failures.append(f"{name}: nothing current supports it in the running code")
    return rows, failures


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=("digest", "run", "check"))
    parser.add_argument("registry", type=Path)
    parser.add_argument("--only", metavar="ID", help="run the checks for one invariant")
    args = parser.parse_args()
    try:
        registry = json.loads(args.registry.read_text(encoding="utf-8"))
        found = problems(registry)
    except (OSError, ValueError, AttributeError, TypeError) as error:
        found = [str(error)]
    if found:
        print("Registry is not valid:\n- " + "\n- ".join(found))
        return 2
    root = args.registry.resolve().parent
    saved = root / "receipts.json"
    if args.action == "digest":
        for invariant in registry["invariants"]:
            print(invariant["id"], meaning(invariant))
        return 0
    receipts = json.loads(saved.read_text(encoding="utf-8")) if saved.is_file() else {}
    if args.action == "run":
        if args.only and args.only not in {i["id"] for i in registry["invariants"]}:
            print(f"No invariant named {args.only}")
            return 2
        run(registry, root, receipts, args.only)
        saved.write_text(json.dumps(receipts, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print()
    rows, failures = assess(registry, root, receipts)
    print("| Rule | Approval | Check | Covers | Evidence | Limits |\n|---|---|---|---|---|---|")
    for row in rows:
        print("| " + " | ".join(cell.replace("|", "\\|") for cell in row) + " |")
    print("\nGate: " + ("FAILED\n- " + "\n- ".join(failures) if failures else "passed"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
