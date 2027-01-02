"""Lets one set of tests run against the real code, a proposed fix, or either with one fault.

Copy this into `verification/`, set the three values below, and call use() before importing
the package. VERIFY_CODE chooses: unset (the real code), "fix", "real+NAME" or "fix+NAME".
Anything but the real code is a temporary copy, so the project's own files never change.
"""
import importlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "src"  # the folder that holds the package
PACKAGE = "app"
# One realistic fault each: (file in the package, text to find once, replacement).
FAULTS = {
    # "no_lock": ("transfer.py", "FOR UPDATE", ""),
}


def use():
    base, _, fault = os.environ.get("VERIFY_CODE", "real").partition("+")
    if base not in ("real", "fix") or (fault and fault not in FAULTS):
        raise ValueError(f"Unknown VERIFY_CODE: {base}+{fault}")
    root = SOURCE
    if base == "fix" or fault:
        root = Path(tempfile.mkdtemp(prefix="variant-", dir=os.environ.get("VERIFY_TMP")))
        shutil.copytree(SOURCE / PACKAGE, root / PACKAGE, ignore=shutil.ignore_patterns("__pycache__"))
    if base == "fix":  # made with: diff -u, from inside SOURCE
        subprocess.run(["patch", "-p0", "--fuzz=0", "-s", "-d", str(root),
                        "-i", str(HERE / "proposed_fix.patch")], check=True)
    if fault:
        name, old, new = FAULTS[fault]
        path = root / PACKAGE / name
        text = path.read_text(encoding="utf-8")
        if text.count(old) != 1:
            raise ValueError(f"{fault}: its text was found {text.count(old)} times, not once")
        path.write_text(text.replace(old, new), encoding="utf-8")
    sys.path.insert(0, str(root))
    loaded = Path(importlib.import_module(PACKAGE).__file__).resolve()
    if not loaded.is_relative_to(root.resolve()):
        raise ImportError(f"{PACKAGE} came from {loaded}, not the version under test")
