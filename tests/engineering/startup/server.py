"""Report the startup port and documentation route status."""

import os
from configparser import ConfigParser, SectionProxy
from pathlib import Path


def settings() -> SectionProxy:
    """Resolve launch settings."""
    path = Path(".env")
    config = ConfigParser(interpolation=None)
    config.read_string("[server]\n" + (path.read_text() if path.exists() else ""))
    config["server"].update(os.environ)
    return config["server"]


launch = settings()
DOCS_STATUS = 404

if __name__ == "__main__":
    print(launch.get("PORT", "8000"), DOCS_STATUS)
