"""Tests for hello.py. Run with: python -m unittest -v"""

import io
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from hello import greet, main

SCRIPT = Path(__file__).with_name("hello.py")


class GreetTests(unittest.TestCase):
    def test_greets_given_name(self):
        self.assertEqual(greet("Anna"), "Hello, Anna!")

    def test_keeps_spaces_inside_name(self):
        self.assertEqual(greet("Anna Berg"), "Hello, Anna Berg!")

    def test_supports_non_ascii_name(self):
        self.assertEqual(greet("Åsa"), "Hello, Åsa!")

    def test_strips_surrounding_whitespace(self):
        self.assertEqual(greet("  Anna  "), "Hello, Anna!")

    def test_rejects_empty_name(self):
        with self.assertRaises(ValueError):
            greet("")

    def test_rejects_whitespace_only_name(self):
        with self.assertRaises(ValueError):
            greet(" \t\n")

    def test_rejects_invisible_names(self):
        for name in ("\u200b", "\u2060\ufeff", " \u200b ", "\u3164", "\u2800"):
            with self.subTest(name=ascii(name)), self.assertRaises(ValueError):
                greet(name)

    def test_keeps_invisible_characters_inside_visible_name(self):
        # Persian and some emoji need zero-width joiners to display correctly.
        for name in ("علی\u200cرضا", "👩\u200d💻"):
            with self.subTest(name=ascii(name)):
                self.assertEqual(greet(name), f"Hello, {name}!")


class MainTests(unittest.TestCase):
    def run_main(self, *args):
        output = io.StringIO()
        with redirect_stdout(output):
            main(list(args))
        return output.getvalue()

    def test_uses_default_name(self):
        self.assertEqual(self.run_main(), "Hello, Graphify!\n")

    def test_uses_name_argument(self):
        self.assertEqual(self.run_main("Anna"), "Hello, Anna!\n")

    def test_empty_name_exits_with_error(self):
        errors = io.StringIO()
        with redirect_stderr(errors), self.assertRaises(SystemExit) as caught:
            main([""])
        self.assertEqual(caught.exception.code, 2)
        self.assertIn("name must not be empty", errors.getvalue())


class ScriptTests(unittest.TestCase):
    def run_script(self, *args, encoding="utf-8"):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True,
            encoding=encoding,
            env={**os.environ, "PYTHONIOENCODING": encoding},
            timeout=30,
        )

    def test_runs_as_script(self):
        result = self.run_script("Åsa")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Hello, Åsa!\n")

    def test_non_ascii_name_does_not_crash_ascii_output(self):
        result = self.run_script("Åsa", encoding="ascii")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Hello, \\xc5sa!\n")


if __name__ == "__main__":
    unittest.main()
