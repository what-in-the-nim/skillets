import argparse
import json
import subprocess
import sys
from pathlib import Path


def export_size(checkout: Path) -> int:
    return len(subprocess.check_output(
        [sys.executable, str(checkout / "export.py"), "--packed", "3", "5"],
        cwd=checkout,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("baseline", type=Path)
    args = parser.parse_args()
    print(json.dumps({
        "baseline": export_size(args.baseline.resolve()),
        "current": export_size(Path(__file__).resolve().parent),
    }))
