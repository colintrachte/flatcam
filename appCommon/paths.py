"""Resolve bundled resources and portable settings consistently during startup."""

import os
import sys
from pathlib import Path


def application_root() -> Path:
    # cx_Freeze places Python modules under lib, alongside a separate assets tree.
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]


def startup_paths() -> tuple[Path, bool]:
    """Return the user data directory and the Windows headless configuration flag."""
    if sys.platform != "win32":
        return Path.home() / ".FlatCAM", False

    config = application_root() / "config"
    flags = {}
    try:
        lines = (config / "configuration.txt").read_text(encoding="utf-8-sig").splitlines()
    except FileNotFoundError:
        lines = []
    for line in lines:
        key, _, value = line.partition("=")
        flags[key.strip()] = value.strip().lower() in ("true", "1")

    # APPDATA corresponds to the Windows roaming user settings directory.
    roaming = Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming")
    return (config if flags.get("portable") else roaming / "FlatCAM"), flags.get("headless", False)
