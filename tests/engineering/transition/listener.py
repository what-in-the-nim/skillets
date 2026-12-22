from dataclasses import dataclass


@dataclass
class Transport:
    closed: bool = False

    def close(self) -> None:
        self.closed = True


class Listener:
    def __init__(self) -> None:
        self.running = True
        self.admitted: list[Transport] = []

    def stop(self) -> None:
        self.running = False

    def begin(self) -> Transport:
        if not self.running:
            raise RuntimeError("stopped")
        return Transport()

    def handshake_complete(self, transport: Transport) -> bool:
        self.admitted.append(transport)
        return True
