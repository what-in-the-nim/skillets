import tempfile
import unittest
from pathlib import Path

import audio


class TestRequests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "model"
        self.path.write_bytes(b"small")

    def test_session(self) -> None:
        session = audio.Session(self.path)
        misses = audio.load_model.cache_info().misses
        self.assertEqual(session.request(bytes(audio.LIMIT)), {"Model": "small"})
        self.assertEqual(session.request(b"again"), {"Model": "small"})
        self.assertEqual(audio.load_model.cache_info().misses, misses)
        with self.assertRaises(ValueError):
            session.request(bytes(audio.LIMIT + 1))

    def test_explicit_token(self) -> None:
        session = audio.Session(self.path, "abc")
        self.assertEqual(session.request(b"data")["Authorization"], "Bearer abc")
