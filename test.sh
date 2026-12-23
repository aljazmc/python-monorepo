#!/bin/bash

## Tests an app: the universal tests of tests/, which every app passes, each a
## program run with python3 tests/<test>.py <app>; then it builds and packs the
## app for its two targets with build.py, checks that each build answers
## --version with "<app> <version>", and runs its own tests, <app>/tests/ with
## pytest, on each target: the zipapp, on the path of Python, and the wheel,
## installed with pip into a virtual environment of its own, build/<app>/venv.
## Each test names the target in APP_TARGET.
##
##   ./test.sh <app>

set -euo pipefail

cd "$(dirname "$0")"

app=${1:-}
[ -n "$app" ] || { echo "usage: ./test.sh <app>" >&2; exit 1; }
[ -f "$app/pyproject.toml" ] || { echo "app not found: $app" >&2; exit 1; }
[ -d "$app/tests" ] || { echo "no $app/tests/" >&2; exit 1; }

version=$(.github/packages.sh version "$app")
package=${app//-/_}

## expect <target> <command...>: the build answers --version with
## "<app> <version>", as every app does, on its target
expect() {
    local target=$1 output
    shift
    output=$("$@" --version)
    [ "$output" = "$app $version" ] ||
        { echo "$app on $target: --version said \"$output\", not \"$app $version\"" >&2; exit 1; }
    echo "  $target: $output"
}

## own_tests <target> <python>: the tests of the app, on a target
own_tests() {
    APP_TARGET=$1 "$2" -m pytest --quiet -p no:cacheprovider "$app/tests"
}

for test in tests/*.py; do
    python3 "$test" "$app"
done

python3 build.py "$app"

pyz=build/$app/pyz/$app.pyz
expect pyz python3 "$pyz"
PYTHONPATH=$pyz own_tests pyz python3

# with the pytest of the system, which the wheel does not bring
venv=build/$app/venv
rm -rf "$venv"
python3 -m venv --system-site-packages "$venv"
"$venv/bin/pip" install --quiet --disable-pip-version-check --no-index --no-deps \
    "build/$app/wheel/$package-$version-py3-none-any.whl"
expect wheel "$venv/bin/$app"
own_tests wheel "$venv/bin/python"
echo "$app: ok"
