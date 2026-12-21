"""Prepare audio requests with a preloaded model."""

from functools import cache
from pathlib import Path

LIMIT = 64 * 1024


@cache
def load_model(data: bytes) -> str:
    return data.decode()


class Session:
    def __init__(self, path: Path, token: str | None = None) -> None:
        self.path = path
        self.model = load_model(path.read_bytes())
        self.token = token

    def request(self, packet: bytes) -> dict[str, str]:
        if len(packet) > LIMIT:
            raise ValueError("packet too large")
        headers = {"Model": self.model}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers
