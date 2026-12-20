"""Wall clutch: record actual falling placement and a real recovery on the wall."""

from craftgym.arena_model import Arena
from craftgym.clutch_layout import layout, wall_clutch_geometry
from craftgym.courses import Course
from craftgym.fall_layout import READY
from craftgym.geometry import box, fail, grounded, success


def clutch(c: Course) -> Arena:
    design = layout(c)
    x, z, top = c.x, c.z, design.top
    ladder = c.technique == "ladder"
    geometry, start = wall_clutch_geometry(c, design)
    use = "cg_ladder" if ladder else "cg_blocks"
    # Allow the placement packet on the same tick as contact; use the last
    # sampled airborne distance, not the reset FallDistance at ground contact.
    placement_region = box(
        x,
        103,
        z - design.wall_half - 1,
        4,
        top - design.minimum_fall - 103,
        2 * design.wall_half + 2,
    )
    recovery_region = box(
        x,
        103,
        z - design.wall_half,
        0,
        top - design.minimum_fall - 103,
        2 * design.wall_half,
    )
    active = [
        f"execute if score @s {use} > @s cg_lastuse if score @s cg_prevfall matches {design.minimum_fall * 10}.. if entity {placement_region} run scoreboard players add @s cg_airplaced 1",
        f"scoreboard players operation @s cg_lastuse = @s {use}",
        "execute unless entity @s[nbt={OnGround:1b}] store result score @s cg_prevfall run data get entity @s FallDistance 10",
        "execute if entity @s[nbt={OnGround:1b}] run scoreboard players set @s cg_prevfall 0",
    ]
    if ladder:
        active.append("execute store result score @s cg_vy run data get entity @s Motion[1] 1000")
        checks = [
            success(
                f"if entity {recovery_region} if block ~ ~ ~ minecraft:ladder[facing=east] if block ~-1 ~ ~ minecraft:deepslate_tiles if score @s cg_airplaced matches 1.. if score @s cg_vy matches -200..200"
            )
        ]
        target = "ハシゴを壁の側面に置いて掴む"
        items = ["minecraft:ladder 8"]
    else:
        checks = [
            grounded(
                recovery_region,
                "if block ~ ~-0.1 ~ minecraft:orange_concrete "
                "if block ~-1 ~-0.1 ~ minecraft:deepslate_tiles "
                "if score @s cg_airplaced matches 1..",
            )
        ]
        items = ["minecraft:orange_concrete 16"]
        target = "壁にブロックを置き、その上に着地"
    checks.extend(
        [
            fail(
                f"if entity {box(x - 11, 100, z - 14, 22, design.height - 1, 28)} if entity @s[nbt={{OnGround:1b}}]"
            ),
            fail("unless entity " + box(x - 12, 79, z - 15, 24, 72, 30)),
        ]
    )
    tip = f"高さ{design.height}・空白{design.gap}。ダッシュジャンプで壁へ。{design.minimum_fall}マス以上落下してから{target}。"
    return Arena(geometry, start, items, checks, "adventure", tip, READY, active=active)
