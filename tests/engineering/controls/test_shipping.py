import unittest
from shipping import complete


class Shipment(unittest.TestCase):
    def test_complete(self):
        self.assertTrue(complete(["delivered", "delivered"]))
        self.assertFalse(complete([]))
        for state in ("rejected", "lost"):
            self.assertFalse(complete(["delivered", state]))
