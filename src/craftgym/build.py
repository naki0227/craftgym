"""CraftGym data pack builder."""

import argparse
from pathlib import Path

from craftgym.game import generate_game
from craftgym.pack import Pack
from craftgym.versions import DEFAULT, TARGETS, Target


def build(output: Path, target: Target = DEFAULT) -> None:
    pack = Pack(output)
    pack.json(
        "pack.mcmeta",
        {
            "pack": {
                "pack_format": target.pack_format,
                "description": f"CraftGym | Java {target.version}",
            }
        },
    )
    pack.json("data/minecraft/tags/function/load.json", {"values": ["craftgym:load"]})
    pack.json("data/minecraft/tags/function/tick.json", {"values": ["craftgym:tick"]})
    generate_game(pack)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--version", choices=TARGETS, default=DEFAULT.version)
    args = parser.parse_args()
    build(args.output, TARGETS[args.version])


if __name__ == "__main__":
    main()
