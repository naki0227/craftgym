"""Vanilla adventure-mode placement permissions for protected training terrain."""

from craftgym.courses import Course
from craftgym.pack import encode

# Only those items that actually place a block or fluid need an explicit component.
# Boats are entity placement and remain available in adventure mode.
FLOOR_ITEMS = {
    "water_bucket",
    "powder_snow_bucket",
    "cobweb",
    "slime_block",
    "hay_block",
    "red_bed",
    "scaffolding",
}


def restricted(item: str, blocks: list[str]) -> str:
    name, _, count = item.partition(" ")
    assert "[" not in name, name
    predicates = [{"blocks": [f"minecraft:{block}" for block in blocks]}]
    return f"{name}[minecraft:can_place_on={encode({'predicates': predicates})}]" + (
        f" {count}" if count else ""
    )


def practice_item(c: Course, item: str) -> str:
    name = item.split(" ", 1)[0].removeprefix("minecraft:")
    if c.family == "BRIDGE" and name == "white_concrete":
        return restricted(item, ["cyan_concrete", "white_concrete"])
    if c.family == "CLUTCH":
        if name == "orange_concrete":
            return restricted(item, ["deepslate_tiles", "orange_concrete"])
        if name == "ladder":
            return restricted(item, ["deepslate_tiles"])
    if c.family == "MLG":
        if name in FLOOR_ITEMS:
            return restricted(item, ["gold_block"])
        if name in ("ladder", "vine", "honey_block"):
            return restricted(item, ["deepslate_tiles"])
    return item
