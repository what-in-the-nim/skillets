from collections.abc import Callable

_formatters: dict[str, Callable[[str], str]] = {"plain": str}


def register(name: str, formatter: Callable[[str], str]) -> None:
    _formatters[name] = formatter


def render(text: str, name: str = "plain") -> str:
    return _formatters[name](text)
