"""Format labels for export."""


def title(text: str) -> str:
    """Render a normalized title."""
    return " ".join(text.split()).casefold()


def slug(text: str) -> str:
    """Render a normalized URL slug."""
    return "-".join(text.split()).casefold()
