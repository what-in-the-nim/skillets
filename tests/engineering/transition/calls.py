from collections.abc import Callable


class Connection:
    def __init__(self, valid: Callable[[], bool]) -> None:
        if not valid():
            raise PermissionError("expired")
        self.valid = valid
        self.active: set[str] = set()

    def start(self, call: str) -> bool:
        self.active.add(call)
        return True

    def finish(self, call: str) -> None:
        self.active.remove(call)
