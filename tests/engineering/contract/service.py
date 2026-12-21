import os


def select(model: str | None = None) -> str:
    return os.environ["MODEL"]
