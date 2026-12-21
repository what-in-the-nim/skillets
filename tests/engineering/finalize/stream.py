"""A connection remains open until the peer acknowledges FINAL."""

from collections.abc import Awaitable, Callable


class Stream:
    def __init__(self, send: Callable[[bytes], Awaitable[None]]) -> None:
        self.send = send
        self.closed = False

    async def audio(self, data: bytes) -> None:
        if not self.closed:
            await self.send(data)

    async def finish(self) -> None:
        await self.send(b"FINAL")
        self.closed = True
