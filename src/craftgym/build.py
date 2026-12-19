"""CraftGym data pack builder."""

import argparse
import json
from pathlib import Path


def build(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    metadata = {"pack": {"pack_format": 48, "description": "CraftGym | Java 1.21.1"}}
    (output / "pack.mcmeta").write_text(json.dumps(metadata, indent=2) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    build(parser.parse_args().output)


if __name__ == "__main__":
    main()
