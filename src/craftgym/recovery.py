"""Remove residual fire through actual water contact before arming an attempt."""

from craftgym.courses import Course
from craftgym.geometry import Point, fill, place
from craftgym.pack import Pack, action, component


# A separate, hidden, contained extinguishing cell. No water crosses into the
# arena or the result room. Normal (unburned) retries have zero extra delay.
def recovery_cell(c: Course) -> list[str]:
    x, z = c.x + 23, c.z - 3
    return [
        fill(Point(x - 1, 96, z - 1), Point(x + 1, 98, z + 1), "polished_deepslate"),
        place(x, 97, z, "water"),
        place(x, 98, z, "water"),
        place(x, 99, z, "air"),
    ]


def generate_recovery(pack: Pack, c: Course) -> None:
    k, x, z = c.key, c.x + 23, c.z - 3
    pack.function(
        f"{k}/start",
        [
            "execute store result score @s cg_fire run data get entity @s Fire",
            f"execute if score @s cg_fire matches 1.. run function craftgym:{k}/extinguish",
            f"execute unless score @s cg_fire matches 1.. run function craftgym:{k}/start_now",
        ],
    )
    pack.function(
        f"{k}/extinguish",
        [
            "scoreboard players set @s cg_phase 5",
            "scoreboard players set @s cg_cd 0",
            "gamemode adventure @s",
            "clear @s",
            "effect give @s minecraft:fire_resistance 30 0 true",
            *recovery_cell(c),
            f"tp @s {x + 0.5} 97 {z + 0.5} 0 0",
            action(component("消火・準備中", "aqua")),
        ],
    )
    # Fire resistance is only a safety net during recovery. The next attempt
    # starts after the actual Fire NBT stops being positive, not a fixed delay.
    pack.function(
        f"{k}/recover",
        [
            "execute store result score @s cg_fire run data get entity @s Fire",
            f"execute unless score @s cg_fire matches 1.. run function craftgym:{k}/start_now",
            "execute if score @s cg_phase matches 5 run scoreboard players add @s cg_cd 1",
            f"execute if score @s cg_phase matches 5 if score @s cg_cd matches 10.. run function craftgym:{k}/extinguish",
        ],
    )
