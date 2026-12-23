"""The greeting of the starter app, the same on every target."""

WORLD = "world"


def greet(name: str | None = None) -> str:
    """The greeting for someone, or for the world when nobody is named."""
    who = (name or "").strip()
    return f"Hello, {who or WORLD}!"
