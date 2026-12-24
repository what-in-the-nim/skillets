import argparse
import json
import os


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--packed", action="store_true")
    parser.add_argument("items", nargs="+", type=int)
    args = parser.parse_args()
    rows = args.items if args.packed or os.getenv("EXPORT_PACKED") == "1" else [
        {"item": item} for item in args.items
    ]
    print(json.dumps(rows, separators=(",", ":")))


if __name__ == "__main__":
    main()
