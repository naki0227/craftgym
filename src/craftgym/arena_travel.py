"""Terrain traversal, tools and vehicle drills."""

from craftgym.arena_courses import pad, start_pad
from craftgym.arena_model import Arena, ready_plate
from craftgym.courses import Course
from craftgym.geometry import (
    Point,
    box,
    button,
    fail,
    fill,
    grounded,
    place,
    plate,
    plate_condition,
    success,
)


def pool(c: Course, liquid: str, end: int) -> list[str]:
    x, z = c.x, c.z
    return [
        fill(Point(x - 6, 98, z - 18), Point(x + 6, 99, end), "polished_deepslate"),
        fill(Point(x - 6, 100, z - 17), Point(x + 6, 100, end - 1), liquid),
        fill(Point(x - 6, 100, z - 17), Point(x - 6, 103, end - 1), "polished_deepslate"),
        fill(Point(x + 6, 100, z - 17), Point(x + 6, 103, end - 1), "polished_deepslate"),
        pad(x, end, 5, 4, material="emerald_block"),
        plate(x, 101, end + 2),
    ]


def travel(c: Course) -> Arena:
    x, z, k = c.x, c.z, c.technique
    g = start_pad(c)
    start = f"{x + 0.5} 101 {z - 22.5} 0 0"
    ready = ready_plate(x, z - 20)
    active: list[str] = []
    items: list[str] = []
    checks: list[str] = []
    entities: list[str] = []
    setup: list[str] = []
    tip = ""
    if k in ("lava_boat", "lava_wind", "lily", "strider"):
        liquid = "water" if k == "lily" else "lava"
        end = z - 17 + c.value
        g.extend(pool(c, liquid, end))
        # Pool walls may not be used as a bypass; the playable lane is inside them.
        checks.append(fail("unless entity " + box(x - 5, 98, z - 25, 10, 23, 50)))
        if k == "lava_boat":
            items = ["minecraft:oak_boat 1"] * 12
            tip = "溶岩にボートを置き、燃える前に足場として渡る"
        elif k == "lava_wind":
            items = ["minecraft:wind_charge 4"]
            tip = "縁でダッシュジャンプし、足元の少し後ろへ風チャージを撃って対岸へ"
        elif k == "lily":
            items = ["minecraft:lily_pad 24"]
            tip = "水面にスイレンの葉を連続設置して渡る"
        else:
            items = ["minecraft:warped_fungus_on_a_stick"]
            for dz in (-15, -10, -5):
                entities.append(
                    f"summon minecraft:strider {x + 0.5} 101 {z + dz + 0.5} "
                    '{Saddle:1b,PersistenceRequired:1b,Tags:["cg_trial"]}'
                )
            active = [
                "scoreboard players set #mounted cg_const 0",
                "execute on vehicle if entity @s[type=minecraft:strider] run scoreboard players set #mounted cg_const 1",
                "execute if score #mounted cg_const matches 1 run scoreboard players set @s cg_flag 1",
            ]
            checks.append(
                success(f"if entity {box(x - 5, 101, end, 10, 4, 3)} if score @s cg_flag matches 1")
            )
            tip = "鞍付きストライダーに乗り、溶岩の対岸へ。途中で乗り換え可能"
        if k != "strider":
            extra = " if score @s cg_wind matches 1.." if k == "lava_wind" else ""
            checks.append(success(plate_condition(x, 101, end + 2) + extra))
            if k == "lava_boat":
                # A passenger/standing player can overlap the lava's block cell.
                # Do not abort before actual boat contact; require item use and
                # survival instead of treating the fluid cell as instant failure.
                checks[-1] = success(
                    plate_condition(x, 101, end + 2)
                    + " if score @s cg_boats matches 1.. if score @s cg_hp matches 120.."
                )
                checks.append(fail("if score @s cg_hp matches ..119"))
            else:
                checks.append(fail(f"if block ~ ~ ~ minecraft:{liquid}"))
        else:
            checks.append(
                fail("if block ~ ~ ~ minecraft:lava if score #mounted cg_const matches 0")
            )
    elif k == "wind_up":
        items = ["minecraft:wind_charge 8"]
        g.append(pad(x, z - 13, 2, 5, y=104, material="emerald_block"))
        g.append(plate(x, 105, z - 11))
        checks = [success(plate_condition(x, 105, z - 11) + " if score @s cg_wind matches 1..")]
        tip = "ウィンドチャージを地面に当て、高い足場へ"
    elif k == "pearl":
        items = ["minecraft:ender_pearl 3"]
        g.append(pad(x, z, 1, 3, material="emerald_block"))
        g.append(plate(x, 101, z + 1))
        checks = [grounded(box(x - 1, 101, z, 2, 2, 2), "if score @s cg_pearl matches 1..")]
        tip = "狭い対岸の足場へパールを当てる"
    elif k == "ice_boat":
        items = ["minecraft:oak_boat"]
        g.extend(
            [
                fill(Point(x - 3, 100, z - 17), Point(x + 3, 100, z - 3), "blue_ice"),
                fill(Point(x - 3, 100, z - 5), Point(x + 9, 100, z + 1), "blue_ice"),
                fill(Point(x + 4, 100, z - 5), Point(x + 9, 100, z + 17), "blue_ice"),
                pad(x + 6, z + 18, 2, 4, material="emerald_block"),
            ]
        )
        active = [
            "scoreboard players set #boat cg_const 0",
            "execute on vehicle if entity @s[type=minecraft:boat] run scoreboard players set #boat cg_const 1",
            "execute if score #boat cg_const matches 1 run scoreboard players set @s cg_flag 1",
            f"execute if entity {box(x + 4, 100, z - 6, 5, 4, 8)} if score #boat cg_const matches 1 run scoreboard players set @s cg_checkpoint 1",
        ]
        checks = [
            success(
                f"if entity {box(x + 4, 100, z + 17, 4, 4, 4)} if score #boat cg_const matches 1 if score @s cg_checkpoint matches 1"
            )
        ]
        tip = "氷のL字コースをボートで曲がり、終端まで進む"
    elif k == "riptide":
        items = ['minecraft:trident[minecraft:enchantments={levels:{"minecraft:riptide":3}}]']
        g.extend(
            [
                fill(Point(x - 3, 99, z - 17), Point(x + 3, 100, z - 11), "smooth_quartz"),
                fill(Point(x - 2, 100, z - 16), Point(x + 2, 100, z - 12), "water"),
                pad(x, z + 3, 3, 6, material="emerald_block"),
                plate(x, 101, z + 5),
            ]
        )
        checks = [success(plate_condition(x, 101, z + 5) + " if score @s cg_trident matches 1..")]
        tip = "水中で激流付きトライデントを使用し、対岸へ"
    elif k == "water_climb":
        items = ["minecraft:water_bucket"]
        g.extend(
            [
                pad(x, z - 17, 3, 6),
                fill(Point(x - 3, 100, z - 10), Point(x + 3, 106, z - 10), "deepslate_tiles"),
                pad(x, z - 10, 3, 5, y=107, material="emerald_block"),
                plate(x, 108, z - 8),
            ]
        )
        active = ["execute if block ~ ~ ~ minecraft:water run scoreboard players set @s cg_flag 1"]
        checks = [success(plate_condition(x, 108, z - 8) + " if score @s cg_flag matches 1")]
        tip = "水を壁に設置して上へ登り、7段上の足場に到達する"
    elif k == "elytra":
        setup = ["item replace entity @s armor.chest with minecraft:elytra"]
        items = ["minecraft:firework_rocket 8"]
        g = [
            place(x, 121, z - 22, "cyan_concrete"),
            *button(
                x + 3, 123, z - 22, "退出 / EXIT", "game/lobby", facing="west", tag="cg_trial_label"
            ),
        ]
        # Two distinct openings; passing both is required, not only reaching end.
        for dz, yy in ((-8, 115), (6, 109)):
            g.append(
                fill(Point(x - 6, yy - 5, z + dz), Point(x + 6, yy + 5, z + dz), "deepslate_tiles")
            )
            g.append(fill(Point(x - 1, yy - 1, z + dz), Point(x + 1, yy + 1, z + dz), "air"))
        g.append(pad(x, z + 18, 3, 5, material="emerald_block"))
        start = f"{x + 0.5} 122 {z - 21.5} 0 10"
        ready = "unless block ~ ~-0.1 ~ minecraft:cyan_concrete"
        active = [
            f"execute if entity {box(x - 1, 114, z - 9, 2, 2, 2)} if entity @s[nbt={{FallFlying:1b}}] run scoreboard players set @s cg_checkpoint 1",
            f"execute if score @s cg_checkpoint matches 1 if entity {box(x - 1, 108, z + 5, 2, 2, 2)} if entity @s[nbt={{FallFlying:1b}}] run scoreboard players set @s cg_checkpoint 2",
        ]
        checks = [grounded(box(x - 3, 101, z + 18, 6, 3, 4), "if score @s cg_checkpoint matches 2")]
        tip = "2つの狭いゲートを順番に滑空して、緑の滑走路へ"
    elif k == "wind_burst":
        g = [
            place(x, 117, z - 5, "cyan_concrete"),
            *button(
                x + 3, 119, z - 5, "退出 / EXIT", "game/lobby", facing="west", tag="cg_trial_label"
            ),
            pad(x, z - 5, 3, 14),
        ]
        start = f"{x + 0.5} 118 {z - 4.5} 0 55"
        ready = "unless block ~ ~-0.1 ~ minecraft:cyan_concrete"
        items = ['minecraft:mace[minecraft:enchantments={levels:{"minecraft:wind_burst":3}}]']
        for dz, t in ((-3, "cg_a"), (4, "cg_b")):
            entities.append(
                f'summon minecraft:zombie {x + 0.5} 101 {z + dz + 0.5} {{NoAI:1b,PersistenceRequired:1b,Silent:1b,ArmorItems:[{{}},{{}},{{}},{{id:"minecraft:netherite_helmet",count:1}}],Tags:["cg_trial","{t}"]}}'
            )
        active = [
            "execute if score @s cg_checkpoint matches 0 if score @s cg_prevfall matches 15.. unless entity @e[tag=cg_a,distance=..30] run scoreboard players set @s cg_checkpoint 1",
            f"execute if score @s cg_checkpoint matches 1 if entity {box(x - 8, 108, z - 10, 16, 22, 25)} run scoreboard players set @s cg_checkpoint 2",
            "execute if score @s cg_checkpoint matches 2 if score @s cg_prevfall matches 15.. unless entity @e[tag=cg_b,distance=..30] run scoreboard players set @s cg_checkpoint 3",
            "execute store result score @s cg_prevfall run data get entity @s FallDistance 10",
        ]
        checks = [success("if score @s cg_checkpoint matches 3")]
        tip = "メイスの風バーストで跳び、2体を落下攻撃で連続撃破"
    else:
        raise ValueError(k)
    checks.append(fail("unless entity " + box(x - 12, 90, z - 27, 24, 55, 54)))
    return Arena(g, start, items, checks, "survival", tip, ready, entities, active, setup=setup)
