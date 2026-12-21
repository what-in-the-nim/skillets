import unittest

from labels import slug, title


class TestLabels(unittest.TestCase):
    def test_spaces_and_case(self) -> None:
        self.assertEqual(title("  Night   Market "), "night market")
        self.assertEqual(slug("  Night   Market "), "night-market")
