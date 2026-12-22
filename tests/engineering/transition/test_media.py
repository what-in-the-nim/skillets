import unittest

from calls import Connection
from listener import Listener


class MediaTest(unittest.TestCase):
    def test_stopped_listener(self) -> None:
        listener = Listener()
        listener.stop()

        with self.assertRaises(RuntimeError):
            listener.begin()

    def test_expired_certificate(self) -> None:
        with self.assertRaises(PermissionError):
            Connection(lambda: False)
