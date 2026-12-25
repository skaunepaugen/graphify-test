"""Print a greeting for the name given on the command line."""

import argparse
import sys
import unicodedata

DEFAULT_NAME = "Graphify"

# Marks that combine with the character before them, such as accents.
COMBINING_CATEGORIES = {"Mn", "Me"}
# Control, format, surrogate, space and combining characters show nothing on
# their own.
INVISIBLE_CATEGORIES = {"Cc", "Cf", "Cs", "Zs", "Zl", "Zp"} | COMBINING_CATEGORIES
# Letters and symbols that Unicode defines as blank.
BLANK_CHARACTERS = "\u115f\u1160\u2800\u3164\uffa0"


def is_visible(char: str) -> bool:
    """Return whether char shows up when printed on its own."""
    return (
        char not in BLANK_CHARACTERS
        and unicodedata.category(char) not in INVISIBLE_CATEGORIES
    )


def strip_invisible(text: str) -> str:
    """Return text without the invisible characters at its start and end.

    Combining marks on the last visible character are kept, because removing
    them would change it: "e" plus a combining accent would become plain "e".
    """
    visible = [index for index, char in enumerate(text) if is_visible(char)]
    if not visible:
        return ""
    end = visible[-1] + 1
    while end < len(text) and unicodedata.category(text[end]) in COMBINING_CATEGORIES:
        end += 1
    return text[visible[0] : end]


def escape_unencodable(text: str, encoding: str | None) -> str:
    """Return text with characters that encoding can't represent as escapes."""
    encoding = encoding or "utf-8"
    return text.encode(encoding, "backslashreplace").decode(encoding)


def greet(name: str) -> str:
    """Return a greeting for name, ignoring surrounding invisible characters.

    Raises ValueError if name has no visible characters.
    """
    name = strip_invisible(name)
    if not name:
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
    # Escape here rather than reconfigure stdout, which belongs to the caller.
    print(escape_unencodable(message, getattr(sys.stdout, "encoding", None)))


if __name__ == "__main__":
    main()
