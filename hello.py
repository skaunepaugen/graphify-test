"""Print a greeting for the name given on the command line."""

import argparse
import sys
import unicodedata

DEFAULT_NAME = "Graphify"

# Control, format, space and combining characters show nothing on their own.
INVISIBLE_CATEGORIES = {"Cc", "Cf", "Zs", "Zl", "Zp", "Mn", "Me"}
# Letters and symbols that Unicode defines as blank.
BLANK_CHARACTERS = "\u115f\u1160\u2800\u3164\uffa0"


def is_visible(char: str) -> bool:
    """Return whether char shows up when printed on its own."""
    return (
        char not in BLANK_CHARACTERS
        and unicodedata.category(char) not in INVISIBLE_CATEGORIES
    )


def greet(name: str) -> str:
    """Return a greeting for name, ignoring surrounding whitespace.

    Raises ValueError if name has no visible characters.
    """
    name = name.strip()
    if not any(is_visible(char) for char in name):
        raise ValueError("name must not be empty")
    return f"Hello, {name}!"


def main(argv: list[str] | None = None) -> None:
    """Read the name from the command line and print the greeting."""
    parser = argparse.ArgumentParser(description="Print a greeting.")
    parser.add_argument(
        "name",
        nargs="?",
        default=DEFAULT_NAME,
        help="who to greet (default: %(default)s)",
    )
    args = parser.parse_args(argv)

    try:
        message = greet(args.name)
    except ValueError as error:
        parser.error(str(error))
    print(message)


if __name__ == "__main__":
    # Show characters the terminal can't encode as escapes instead of crashing.
    sys.stdout.reconfigure(errors="backslashreplace")
    main()
