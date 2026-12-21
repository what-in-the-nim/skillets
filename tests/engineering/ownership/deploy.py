"""Map deployment documents to service environments."""


def environment(service: str, documents: dict[str, dict[str, str]]) -> dict[str, str]:
    """Return only settings visible to this service."""
    return documents[service].copy()
