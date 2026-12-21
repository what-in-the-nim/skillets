"""Render a batch of records as JSON."""

import json
import os


def render(records: list[str]) -> str:
    """Render the configured number of records."""
    limit = int(os.getenv("EXPORT_LIMIT", "100"))
    ascii_only = os.getenv("EXPORT_ASCII", "false") == "true"
    return json.dumps(records[:limit], ensure_ascii=ascii_only)
