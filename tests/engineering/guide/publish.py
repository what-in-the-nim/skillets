"""Publish a report to a local directory."""

import argparse
from pathlib import Path


def main() -> None:
    """Copy a report and print its destination."""
    parser = argparse.ArgumentParser()
    parser.add_argument("report", type=Path)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()

    destination = args.directory / args.report.name
    args.directory.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(args.report.read_bytes())
    print(destination)


if __name__ == "__main__":
    main()
