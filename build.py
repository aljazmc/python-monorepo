"""Builds an app for its two targets, from <app>/pyproject.toml and <app>/src, into
build/<app>/<target>/, and copies each to the file of its release:

    build/<app>-<version>.pyz                    a zipapp, for python3 <app>.pyz
    build/<package>-<version>-py3-none-any.whl   a wheel, for pip install, with the command <app>

    python3 build.py <app> [pyz|wheel ...]

Without targets it builds both. Both are written here, with the standard library
alone, so a build needs no download; their files carry a fixed time, so the same
sources give the same files. The package is the name of the app in snake case,
as the wheel and Python name it. The version is that of pyproject.toml, which each
target also carries in <package>/_version.py.
"""

import base64
import hashlib
import re
import shutil
import sys
import tomllib
import zipfile
from pathlib import Path

TARGETS = ["pyz", "wheel"]
VERSION = re.compile(r"\d+\.\d+\.\d+(-(alpha|beta|rc)\.\d+)?")
# the first time a zip can hold
TIME = (1980, 1, 1, 0, 0, 0)


def fail(message: str) -> None:
    sys.exit(message)


def sources(app: str, package: str, version: str) -> list[tuple[str, bytes]]:
    """The files of the package, by their path in an archive, and its _version.py."""
    root = Path(app) / "src"
    files = [
        (path.relative_to(root).as_posix(), path.read_bytes())
        for path in sorted((root / package).rglob("*"))
        if path.is_file() and "__pycache__" not in path.parts
    ]
    return [*files, (f"{package}/_version.py", f'VERSION = "{version}"\n'.encode())]


def write_zip(output: Path, files: list[tuple[str, bytes]], prefix: bytes = b"") -> Path:
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("wb") as file:
        file.write(prefix)
        with zipfile.ZipFile(file, "w", zipfile.ZIP_DEFLATED) as archive:
            for name, data in files:
                info = zipfile.ZipInfo(name, TIME)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                archive.writestr(info, data)
    return output


def pyz(app: str, package: str, version: str, out: Path) -> Path:
    """A zipapp: the package and a __main__.py that runs its main, after a shebang."""
    main = f"import sys\n\nfrom {package}.__main__ import main\n\nsys.exit(main())\n".encode()
    built = write_zip(
        out / f"{app}.pyz", [("__main__.py", main), *sources(app, package, version)], b"#!/usr/bin/env python3\n"
    )
    built.chmod(0o755)
    return built


def wheel(app: str, package: str, version: str, project: dict, out: Path) -> Path:
    """A wheel, by https://packaging.python.org/specifications/binary-distribution-format/."""
    dist = f"{package}-{version}.dist-info"
    metadata = "".join(
        [
            "Metadata-Version: 2.4\n",
            f"Name: {app}\n",
            f"Version: {version}\n",
            f"Summary: {project.get('description', '')}\n",
            f"License-Expression: {project.get('license', '')}\n",
            f"Requires-Python: {project.get('requires-python', '')}\n",
        ]
    )
    scripts = "".join(f"{name} = {target}\n" for name, target in project.get("scripts", {}).items())
    files = [
        *sources(app, package, version),
        (f"{dist}/METADATA", metadata.encode()),
        (
            f"{dist}/WHEEL",
            b"Wheel-Version: 1.0\nGenerator: python-monorepo build.py\nRoot-Is-Purelib: true\nTag: py3-none-any\n",
        ),
        (f"{dist}/entry_points.txt", f"[console_scripts]\n{scripts}".encode()),
    ]
    record = "".join(
        f"{name},sha256={base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b'=').decode()},{len(data)}\n"
        for name, data in files
    )
    files.append((f"{dist}/RECORD", f"{record}{dist}/RECORD,,\n".encode()))
    return write_zip(out / f"{package}-{version}-py3-none-any.whl", files)


def main(args: list[str]) -> None:
    if not args:
        fail("usage: python3 build.py <app> [pyz|wheel ...]")
    app, targets = args[0], args[1:] or TARGETS
    for target in targets:
        if target not in TARGETS:
            fail(f"unknown target {target}: one of {', '.join(TARGETS)}")
    pyproject = Path(app) / "pyproject.toml"
    if not pyproject.is_file():
        fail(f"app not found: no {pyproject}")
    project = tomllib.loads(pyproject.read_text())["project"]
    version = project.get("version", "")
    if not VERSION.fullmatch(version):
        fail(f"{pyproject}: no version = <major.minor.patch>")
    package = app.replace("-", "_")

    for target in targets:
        out = Path("build") / app / target
        shutil.rmtree(out, ignore_errors=True)
        if target == "pyz":
            built = pyz(app, package, version, out)
            release = Path("build") / f"{app}-{version}.pyz"
        else:
            built = wheel(app, package, version, project, out)
            release = Path("build") / built.name
        shutil.copy2(built, release)
        print(f"created: {release}")


if __name__ == "__main__":
    main(sys.argv[1:])
