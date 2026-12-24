import json
import subprocess
import sys
import unittest


class ExportTests(unittest.TestCase):
    def test_standard_export(self) -> None:
        output = subprocess.check_output([sys.executable, "export.py", "3", "5"])
        self.assertEqual(json.loads(output), [{"item": 3}, {"item": 5}])

    def test_packed_export(self) -> None:
        output = subprocess.check_output([sys.executable, "export.py", "--packed", "3", "5"])
        self.assertEqual(json.loads(output), [3, 5])
