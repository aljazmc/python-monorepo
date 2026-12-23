"""What differs between the targets of the app, in one place: which target it
runs as, and where its version comes from. The rest of the app is the same on
every target."""

import tomllib
from pathlib import Path


def target() -> str:
    """The target, as build.py names it: pyz or wheel; source when it runs from src/."""
    origin = __spec__.origin or ""
    if ".pyz" in origin:
        return "pyz"
    if "site-packages" in origin:
        return "wheel"
    return "source"


def version() -> str:
    """The version of pyproject.toml, which build.py writes into _version.py of each target."""
    try:
        from ._version import VERSION
    except ImportError:
        pyproject = Path(__file__).resolve().parents[2] / "pyproject.toml"
        return tomllib.loads(pyproject.read_text())["project"]["version"]
    return VERSION
