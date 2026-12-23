"""A universal test, for every app: its pyproject.toml names it after its folder,
gives it a semantic version and a command of its name that runs the main of its
package, in <app>/src; and it has a README.md and its own tests.

    python3 tests/app_project.py <app>
"""

import re
import sys
import tomllib
from pathlib import Path


def check(condition: bool, message: str) -> None:
    if not condition:
        sys.exit(f"app_project: {message}")


def main(app: str) -> None:
    folder = Path(app)
    project = tomllib.loads((folder / "pyproject.toml").read_text())["project"]
    check(project["name"] == app, f"pyproject.toml names it {project['name']}, not {app}")
    check(re.fullmatch(r"\d+\.\d+\.\d+(-(alpha|beta|rc)\.\d+)?", project["version"]) is not None, "no semantic version")
    package = app.replace("-", "_")
    check(
        project.get("scripts", {}).get(app) == f"{package}.__main__:main", f"no command {app} = {package}.__main__:main"
    )
    check((folder / "src" / package / "__main__.py").is_file(), f"no {app}/src/{package}/__main__.py, the main")
    check((folder / "README.md").is_file(), "no README.md")
    check(any((folder / "tests").glob("test_*.py")), f"no tests in {app}/tests/")
    print("  app_project: ok")


if __name__ == "__main__":
    main(sys.argv[1])
