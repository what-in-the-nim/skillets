import unittest

from registry import register, render


class TestFormatters(unittest.TestCase):
    def test_registration_replaces_existing_format(self) -> None:
        register("plain", str.upper)

        self.assertEqual(render("Hello"), "HELLO")
