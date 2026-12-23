#!/bin/bash

## The packages of python-monorepo, the units that are tested, versioned and
## released on their own, so that project.sh, the local CI and the release
## workflow agree on them. A package is a folder of the root with a
## pyproject.toml, an app; build/ and tests/ never have one. Its version is
## the version of that pyproject.toml.
##
##   .github/packages.sh list               the packages, one a line
##   .github/packages.sh path <package>     its folder
##   .github/packages.sh version <package>  its version
##   .github/packages.sh tag <package>      its release tag, <package>-v<version>
##   .github/packages.sh unreleased         the packages whose tag does not exist yet, as a JSON array
##   .github/packages.sh stale              the packages changed since their release, with its version still
##   .github/packages.sh notes <package>    the commits of the package since its last release, as Markdown
##
## Releases are tagged by the release workflow, .github/workflows/publish.yml,
## so a package is released by raising its version. unreleased, stale and
## notes read the tags of the local repository: fetch them first.

set -euo pipefail

cd "$(dirname "$0")/.."

packages() {
    local pyproject
    for pyproject in */pyproject.toml; do
        [ -f "$pyproject" ] && dirname "$pyproject"
    done
    return 0
}

path() {
    echo "$1"
}

version() {
    python3 -c 'import sys, tomllib; print(tomllib.load(open(sys.argv[1], "rb"))["project"].get("version", ""))' "$1/pyproject.toml"
}

## the package named, which must be one of list
known() {
    [ -n "${1:-}" ] || { echo "usage: .github/packages.sh $command <package>" >&2; exit 1; }
    # the whole list, as grep -q would stop reading it, which pipefail reports
    packages | grep -xF -- "$1" > /dev/null || { echo "packages.sh: no package $1" >&2; exit 1; }
}

version_of() {
    local version
    version=$(version "$1")
    [ -n "$version" ] || { echo "packages.sh: no version in $(path "$1")" >&2; exit 1; }
    echo "$version"
}

tag() {
    echo "$1-v$(version_of "$1")"
}

## the newest release tag of a package, if it has one
last_tag() {
    git tag --list "$1-v[0-9]*" --sort=-version:refname | head -n1
}

command=${1:-}
case "$command" in
    list)
        packages
        ;;
    path | version | tag | notes)
        known "${2:-}"
        case "$command" in
            path) path "$2" ;;
            version) version_of "$2" ;;
            tag) tag "$2" ;;
            notes)
                last=$(last_tag "$2")
                git log --no-merges --format='- %s (%h)' ${last:+"$last..HEAD"} -- "$(path "$2")"
                ;;
        esac
        ;;
    unreleased)
        json=""
        while IFS= read -r package; do
            # apart, so that a package without a version stops it
            tag=$(tag "$package")
            git rev-parse --quiet --verify "refs/tags/$tag" > /dev/null ||
                json="$json${json:+,}\"$package\""
        done < <(packages)
        echo "[$json]"
        ;;
    stale)
        while IFS= read -r package; do
            last=$(last_tag "$package")
            tag=$(tag "$package")
            [ "$last" = "$tag" ] || continue
            git diff --quiet "$last" HEAD -- "$(path "$package")" || echo "$package"
        done < <(packages)
        ;;
    *)
        echo "usage: .github/packages.sh list | path <package> | version <package> | tag <package> | unreleased | stale | notes <package>" >&2
        exit 1
        ;;
esac
