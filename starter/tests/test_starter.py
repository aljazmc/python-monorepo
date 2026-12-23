"""The tests of starter, run on every target: test.sh runs them on the pyz and on the
installed wheel, and names the target in APP_TARGET."""

import os

from starter import runtime
from starter.__main__ import main
from starter.greeter import greet


def test_name():
    assert greet("Ada") == "Hello, Ada!"
    assert greet("  Ada ") == "Hello, Ada!"


def test_nobody():
    assert greet() == "Hello, world!"
    assert greet(" ") == "Hello, world!"


def test_target():
    assert runtime.target() == os.environ.get("APP_TARGET", "source")


def test_main(capsys):
    main(["Ada", "Lovelace"])
    assert capsys.readouterr().out == f"Hello, Ada Lovelace! ({runtime.target()})\n"
    main(["--version"])
    assert capsys.readouterr().out == f"starter {runtime.version()}\n"
