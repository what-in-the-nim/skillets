import unittest

from registry import render


class TestRendering(unittest.TestCase):
    def test_default_preserves_text(self) -> None:
        self.assertEqual(render("Hello"), "Hello")

    def test_unknown_format_is_rejected(self) -> None:
        with self.assertRaises(KeyError):
            render("Hello", "unknown")
