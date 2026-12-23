#!/bin/bash

## Lints the repository, as the CI does: the shell scripts with ShellCheck, and
## the Python of every app, its tests, the universal tests and build.py with
## Ruff, by ruff.toml: its rules, and its format.
##
##   ./lint.sh

set -euo pipefail

cd "$(dirname "$0")"

shellcheck lint.sh project.sh test.sh .github/packages.sh
ruff check
ruff format --check
