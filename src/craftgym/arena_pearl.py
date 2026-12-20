"""Variable-distance precision throws: exactly one visible target per attempt."""

from craftgym.arena_courses import pad, start_pad
from craftgym.arena_model import Arena, ready_plate
from craftgym.courses import Course
from craftgym.geometry import box, fail, grounded

# Short, medium, far, elevated, lowered and diagonal positions.
TARGETS = ((0, -7, 100), (-6, -1, 100), (6, 10, 100), (0, 17, 104), (-7, 13, 96), (7, 3, 106))


def pearl(c: Course) -> Arena:
    x, z = c.x, c.z
    half = 1 if c.level == 1 else 0
    setup = [
        "scoreboard players add @s cg_variant 0",
        "scoreboard players operation @s cg_choice = @s cg_variant",
        "execute store result score @s cg_variant run random value 1..6",
        "execute if score @s cg_variant = @s cg_choice run scoreboard players add @s cg_variant 1",
        "execute if score @s cg_variant matches 7 run scoreboard players set @s cg_variant 1",
    ]
    checks = []
    for i, (dx, dz, y) in enumerate(TARGETS, 1):
        condition = f"if score @s cg_variant matches {i}"
        setup.append(
            f"execute {condition} run "
            + pad(x + dx, z + dz - half, half, half * 2 + 1, y=y, material="emerald_block")
        )
        target = box(x + dx - half, y + 1, z + dz - half, half * 2, 0, half * 2)
        checks.append(
            grounded(
                target,
                condition
                + " if score @s cg_pearl matches 1 if block ~ ~-0.1 ~ minecraft:emerald_block",
            )
        )
    # If the one pearl has resolved and the player has landed elsewhere, end
    # the attempt rather than leaving them waiting for the timeout.
    active = [
        "execute if score @s cg_pearl matches 1.. unless entity @e[type=minecraft:ender_pearl,distance=..75] if entity @s[nbt={OnGround:1b}] run scoreboard players add @s cg_checkpoint 1",
        "execute if entity @e[type=minecraft:ender_pearl,distance=..75] run scoreboard players set @s cg_checkpoint 0",
    ]
    checks.extend(
        [
            fail("if score @s cg_checkpoint matches 5.."),
            fail("unless entity " + box(x - 11, 85, z - 27, 22, 45, 54)),
        ]
    )
    return Arena(
        start_pad(c),
        f"{x + 0.5} 101 {z - 22.5} 0 0",
        ["minecraft:ender_pearl"],
        checks,
        "adventure",
        f"毎回違う距離・高さの緑の{half * 2 + 1}×{half * 2 + 1}足場へ1投で着地。",
        ready_plate(x, z - 20),
        active=active,
        setup=setup,
    )
