"""Tests for scripts/updater_input.py.

Run with: python3 -m unittest discover -s tests
"""

import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "updater_input.py"
_spec = importlib.util.spec_from_file_location("updater_input", SCRIPT)
updater_input = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(updater_input)


class FilterInputTest(unittest.TestCase):
    def test_answers_pass(self):
        for data in (b"y", b"n", b"E", b"h", b"2", b"q", b"\r", b"\x7f", b"\x03", b"\x1b[99;5u"):
            self.assertEqual(updater_input.filter_input(data, False), data)

    def test_other_keys_are_dropped(self):
        for data in (b"a", b" ", b"\t", b"\x1b", b"\x04", b"\x1a", b"\x1b[A", b"\x1b[15~", b"\x1bOP"):
            self.assertEqual(updater_input.filter_input(data, False), b"", data)
        self.assertEqual(updater_input.filter_input(b"rm -y", False), b"y")

    def test_terminal_replies_pass(self):
        for data in (b"\x1b[12;40R", b"\x1b[?62;22c", b"\x1b[?2026;2$y", b"\x1b]11;rgb:21/18/13\x1b\\"):
            self.assertEqual(updater_input.filter_input(data, False), data)

    def test_password_takes_everything(self):
        self.assertEqual(updater_input.filter_input(b"s3 cret!\t", True), b"s3 cret!\t")

    def test_password_prompt_needs_hidden_input_and_a_password_line(self):
        ask = updater_input.asks_password
        self.assertTrue(ask(b"\r\n\x1b[1m[sudo] password for me: \x1b[0m", False))
        self.assertTrue(ask(b"[sudo: authenticate] Password: ***", False))
        self.assertFalse(ask(b"[sudo] password for me: ", True))
        self.assertFalse(ask(b"Password: \r\n:: Proceed with installation? [Y/n] ", False))
        self.assertFalse(ask(b"", False))


if __name__ == "__main__":
    unittest.main()
