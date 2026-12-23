# starter

The template for new apps in [python-monorepo](https://github.com/aljazmc/python-monorepo): a command-line app that greets a given name, or the world when no name is given, built from the same Python code for two targets.

| Target | Release file | Run it with |
| --- | --- | --- |
| A zipapp, one file for any Python 3.12 or later | `starter-<version>.pyz` | `python3 starter-<version>.pyz Ada` |
| A wheel, to install with pip | `starter-<version>-py3-none-any.whl` | `pip install starter-<version>-py3-none-any.whl`, then `starter Ada` |

```text
$ python3 starter-1.0.0.pyz Ada
Hello, Ada! (pyz)
$ starter --version
starter 1.0.0
```

`src/starter/runtime.py` holds what differs between the targets; the rest of the code is shared.
