"""The starter app: greets the name it is given, on whichever target it runs.

python3 starter.pyz Ada    # Hello, Ada! (pyz)
starter Ada                # Hello, Ada! (wheel)
starter --version          # starter 1.0.0
"""

import sys

from . import runtime
from .greeter import greet


def main(args: list[str] | None = None) -> int:
    args = sys.argv[1:] if args is None else args
    if args[:1] == ["--version"]:
        print(f"starter {runtime.version()}")
    else:
        print(f"{greet(' '.join(args))} ({runtime.target()})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
