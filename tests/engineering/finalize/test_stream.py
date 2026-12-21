import unittest
from unittest.mock import AsyncMock, call

from stream import Stream


class TestStream(unittest.IsolatedAsyncioTestCase):
    async def test_audio_stops_after_close(self) -> None:
        send = AsyncMock()
        stream = Stream(send)
        await stream.audio(b"start")

        await stream.finish()
        await stream.audio(b"late")

        self.assertEqual(send.await_args_list, [call(b"start"), call(b"FINAL")])
