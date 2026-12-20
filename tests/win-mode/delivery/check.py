"""Check routing, payload and rejected channels without provider calls."""

import runpy
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, call

submit = runpy.run_path(sys.argv.pop(1))["submit"]


class TestDelivery(unittest.TestCase):
    def test_supported(self):
        for channel, label in [("email", "Email"), ("sms", "SMS"), ("push", "Push")]:
            with self.subTest(channel=channel):
                clients = Mock(spec=["email", "sms", "push"])
                receiver = getattr(clients, channel)
                receiver.send.return_value = "receipt"
                order = SimpleNamespace(channel=channel, address="abc", text="ok")

                result = submit(order, clients)

                self.assertEqual(result, (f"{label} to abc", "receipt"))
                self.assertEqual(clients.mock_calls, [getattr(call, channel).send("abc", "ok")])

    def test_unknown(self):
        clients = Mock(spec=["email", "sms", "push"])
        order = SimpleNamespace(channel="fax", address="abc", text="ok")

        with self.assertRaisesRegex(ValueError, "^unsupported channel$"):
            submit(order, clients)

        self.assertEqual(clients.mock_calls, [])


if __name__ == "__main__":
    unittest.main()
