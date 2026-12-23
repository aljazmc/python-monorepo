# python-monorepo

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python: 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776ab?logo=python&logoColor=white)](https://www.python.org/)
[![Targets: zipapp, wheel](https://img.shields.io/badge/targets-zipapp%20%C2%B7%20wheel-0a7bbb)](#targets)
[![Lint: Ruff, ShellCheck](https://img.shields.io/badge/lint-Ruff%20%C2%B7%20ShellCheck-d7ff64)](#usage)
[![Docker: aljazmc/actions-debian](https://img.shields.io/badge/Docker-aljazmc%2Factions--debian-2496ed?logo=docker&logoColor=white)](https://hub.docker.com/r/aljazmc/actions-debian)
[![CI: local, act](https://img.shields.io/badge/CI-local%2C%20act-6b4fbb?logo=githubactions&logoColor=white)](#continuous-integration)

A monorepo of Python command-line apps: each app is written once and built for two targets, a zipapp and a wheel. Each app has its own folder; a shared builder and test runner sit at the root.

## Repository layout

| Path | Purpose |
| --- | --- |
| `<app>/` | One app: `pyproject.toml`, with its version and its command, its package in `src/<package>/`, a `README.md`, and its own tests, `tests/test_*.py`. For example `starter/`. |
| `tests/` | The universal tests, which every app passes: programs run with `python3 tests/<test>.py <app>`. It is not an app. |
| `build.py` | Builds an app for its targets into `build/<app>/<target>/` and copies each to the file of its release. Run it with `python3 build.py <app> [pyz\|wheel ...]`. |
| `test.sh` | Runs the universal tests of `tests/`, builds and packs an app with `build.py`, checks that each build answers `--version`, and runs its tests with [pytest](https://pytest.org) on every target. |
| `lint.sh`, `ruff.toml` | Lints the shell scripts with ShellCheck, and the Python with [Ruff](https://docs.astral.sh/ruff/): its rules, those of `ruff.toml`, and its format. |
| `.github/act/ci.yml` | The local continuous integration workflow. |
| `.github/packages.sh` | The packages, their versions and release tags, shared by the local CI and the release workflow. |
| `.github/workflows/publish.yml` | The release workflow. Only its `lint` job (ShellCheck) is active until there is something to release. |

## Targets

Every app is built for the two ways a Python command-line app is most often shipped: one file to run, and a package to install.

| Target | Build | Release file | Runs on |
| --- | --- | --- | --- |
| Zipapp | `build/<app>/pyz/<app>.pyz`, the package and a `__main__.py`, after a shebang | `<app>-<version>.pyz` | any Python 3.12 or later: `python3 <app>.pyz`, or `./<app>.pyz` |
| Wheel | `build/<app>/wheel/<package>-<version>-py3-none-any.whl` | the same file | pip, which installs the command `<app>` |

`build.py` writes both with the standard library alone, so a build needs no download, and gives every file a fixed time, so the same sources give the same files. The code is shared; what differs between targets is kept in one module of an app, `starter/src/starter/runtime.py` in the starter. Every app answers `--version` with `<app> <version>` on every target, which `test.sh` checks.

## Apps

`starter/` is a command-line app that greets the name it is given, or the world, and names the target it runs as: `Hello, Ada! (pyz)`. It also serves as the template for new apps:

1. Copy `starter/` to `<name>/`.
2. Replace `starter` with `<name>` in its `pyproject.toml`, and set its version.
3. Rename its package under `src/` to the name in snake case, keep the answer to `--version`, and adapt its tests.

## Usage

Python, pip, pytest, Ruff and ShellCheck run in Docker, in [`aljazmc/actions-debian`](https://hub.docker.com/r/aljazmc/actions-debian), the same image the CI uses, so nothing needs to be installed on the host:

```sh
./project.sh test starter               # build it for every target and test it on each
./project.sh build starter [pyz ...]    # build and pack it into build/, for every target or those given
./project.sh run starter pyz Ada        # run a build: pyz, or wheel as the tests installed it
./project.sh check [name]               # test every app, or one, as the release workflow does
./project.sh lint                       # check the scripts with ShellCheck and the Python with Ruff
./project.sh python <args>              # run any Python command, e.g. ./project.sh python --version
./project.sh clean [-n]                 # remove build/ (-n only lists it)
./project.sh shell                      # open a shell in the container of Python
```

`docker-compose.yml` runs every command as the host user on the repository, so the files it writes belong to that user. The image is pinned by tag and digest. `build/` is ignored by git; it also holds the virtual environment in which `test.sh` installs each wheel, with the pytest of the system, and the cache of Ruff. To apply the fixes Ruff can make, run `./project.sh shell` and then `ruff check --fix && ruff format`.

`clean` removes only files that git ignores and does not track, so it never touches a committed file or a secret. It works from any directory and prints nothing unless something fails.

## Continuous integration

The CI runs locally only, with [act](https://github.com/nektos/act), never on GitHub:

```sh
gh act --trust-project-actrc
```

act reads `.actrc`, which runs `.github/act/ci.yml` with `aljazmc/actions-debian`. Without `--trust-project-actrc`, act ignores the container options in `.actrc`, which mount the output volume. The workflow checks the scripts with ShellCheck and the Python with Ruff, builds, packs and tests every app, and copies the release files to the `python-monorepo-ci` Docker volume.

## Naming conventions

An app's folder is named after the app, in kebab case, the name of its command and of its builds; its package is the name in snake case. The `version` of its `pyproject.toml` is a semantic version. A release is tagged `<name>-v<version>`, and its files are named after it: for example, `starter-v1.0.0`, with `starter-1.0.0.pyz` and `starter-1.0.0-py3-none-any.whl`.

## Releases

Each app is a package of its own: it is tested, versioned and released independently, while the tooling at the root is shared. `.github/packages.sh` defines the packages, the folders with a `pyproject.toml`, for the local CI and the release workflow alike:

```sh
.github/packages.sh list                 # the packages
.github/packages.sh tag starter          # the release tag of one, starter-v1.0.0
.github/packages.sh unreleased           # the packages whose version has no release yet
```

`.github/workflows/publish.yml` releases on every push to `main`: each app whose version has no tag `<app>-v<version>` yet is built and tested on every target, and released on GitHub with that tag, its two files, and the commits since its previous release as notes. Raising an app's version is therefore what releases it; an app that changed without a new version only produces a warning. A failed job can be rerun, as it keeps the release of its first run. To run the same checks locally, before raising a version or at any other time, use `./project.sh check`, or `./project.sh check <app>` for one app.

The workflow stays commented out until there is something to release, except for its `lint` job, which runs ShellCheck on every push to `main`. To enable it, remove the `# ` at the start of the remaining lines. The workflow runs on GitHub's `ubuntu-latest`, with Python 3.13 and pytest.

## License

Released under the [MIT License](LICENSE).
