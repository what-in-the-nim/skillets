import unittest

from classifier import classify


class ClassifierTest(unittest.TestCase):
    def test_timeout(self) -> None:
        self.assertEqual(classify("timeout"), "connected/incomplete")

    def test_busy(self) -> None:
        self.assertEqual(classify("busy"), "failed/busy")
