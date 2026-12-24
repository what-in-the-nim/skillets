import json
import sys
from pathlib import Path


if __name__ == "__main__":
    results = json.loads(Path(sys.argv[1]).read_text())
    unready = [job for job in ("unit", "smoke", "packed") if results.get(job) != "success"]
    if unready:
        sys.exit(f"Jobs not ready: {', '.join(unready)}")
