"""Survival mechanics used in speedrun preparation, not prebuilt runs."""

from craftgym.arena_courses import pad, start_pad
from craftgym.arena_model import Arena, ready_plate
from craftgym.courses import Course
from craftgym.geometry import Point, box, fail, fill, grounded, success


def rta(c: Course) -> Arena:
    x, z, k = c.x, c.z, c.technique
    g = start_pad(c)
    items: list[str] = []
    entities: list[str] = []
    active: list[str] = []
    checks: list[str] = []
    setup: list[str] = []
    tip = ""
    if k == "portal":
        g.extend(
            [
                pad(x, z - 17, 9, 30),
                fill(Point(x - 8, 100, z - 4), Point(x - 3, 100, z + 2), "lava"),
                fill(Point(x - 9, 101, z - 5), Point(x - 9, 101, z + 3), "deepslate_tiles"),
                fill(Point(x - 2, 101, z - 5), Point(x - 2, 101, z + 3), "deepslate_tiles"),
                fill(Point(x - 9, 101, z - 5), Point(x - 2, 101, z - 5), "deepslate_tiles"),
                fill(Point(x - 9, 101, z + 3), Point(x - 2, 101, z + 3), "deepslate_tiles"),
                fill(Point(x + 1, 100, z), Point(x + 4, 100, z), "gold_block"),
            ]
        )
        items = [
            "minecraft:bucket",
            "minecraft:water_bucket",
            "minecraft:flint_and_steel",
            "minecraft:cobblestone 32",
        ]
        # The yellow marker is a suggested rectangular frame; a real lit portal at the marker wins.
        checks = [
            success(
                f"if block {x + 2} 102 {z} minecraft:nether_portal[axis=x] if block {x + 3} 104 {z} minecraft:nether_portal[axis=x]"
            )
        ]
        tip = "金色の床の上に、溶岩源と水で黒曜石の枠を作り点火（角は不要）"
    elif k == "craft":
        g.append(pad(x, z - 17, 4, 13))
        items = ["minecraft:oak_log 2", "minecraft:iron_ingot 3"]
        checks = [success('if entity @s[nbt={Inventory:[{id:"minecraft:iron_pickaxe"}]}]')]
        tip = "原木から板材・作業台・棒を作り、鉄のツルハシを完成させる"
    elif k == "combat":
        g.extend(
            [
                pad(x, z - 17, 6, 32),
                fill(Point(x - 6, 101, z - 17), Point(x - 6, 102, z + 14), "deepslate_tiles"),
                fill(Point(x + 6, 101, z - 17), Point(x + 6, 102, z + 14), "deepslate_tiles"),
            ]
        )
        items = ["minecraft:iron_axe", "minecraft:iron_sword", "minecraft:shield"]
        for dx, dz in ((0, -4), (-3, 3), (3, 5)):
            entities.append(
                f'summon minecraft:husk {x + dx + 0.5} 101 {z + dz + 0.5} {{NoAI:1b,PersistenceRequired:1b,Silent:1b,Tags:["cg_trial","cg_target"]}}'
            )
        checks = [success("unless entity @e[tag=cg_target,distance=..40]")]
        tip = "攻撃ゲージを見て満タンで攻撃。3体のハスクを倒す（タイム比較）"
    elif k == "barter":
        g.extend(
            [
                pad(x, z - 17, 5, 18),
                fill(Point(x - 4, 101, z - 6), Point(x + 4, 101, z - 6), "oak_fence"),
                fill(Point(x - 4, 101, z + 1), Point(x + 4, 101, z + 1), "oak_fence"),
                fill(Point(x - 4, 101, z - 6), Point(x - 4, 101, z + 1), "oak_fence"),
                fill(Point(x + 4, 101, z - 6), Point(x + 4, 101, z + 1), "oak_fence"),
            ]
        )
        items = ["minecraft:gold_ingot 32"]
        setup = ["item replace entity @s armor.feet with minecraft:golden_boots"]
        entities = [
            f'summon minecraft:piglin {x + 0.5} 101 {z - 2.5} {{IsImmuneToZombification:1b,PersistenceRequired:1b,Tags:["cg_trial"]}}'
        ]
        # The drops differ with RNG; record obtaining one of the intended RTA resources.
        checks = [
            success(f'if entity @s[nbt={{Inventory:[{{id:"minecraft:{item}"}}]}}]')
            for item in (
                "ender_pearl",
                "obsidian",
                "crying_obsidian",
                "string",
                "fire_charge",
                "gravel",
                "blackstone",
                "leather",
                "soul_sand",
                "quartz",
                "iron_nugget",
                "potion",
                "splash_potion",
                "spectral_arrow",
                "enchanted_book",
                "iron_boots",
            )
        ]
        tip = "金を渡し、交易品を回収する。タイムは運にも左右される"
    elif k == "pearl":
        g.append(pad(x, z + 4, 0, 1, material="emerald_block"))
        items = ["minecraft:ender_pearl 5"]
        checks = [grounded(box(x, 101, z + 4, 0, 1, 0), "if score @s cg_pearl matches 1..")]
        tip = "1マスの的へパールで転移。着地場所の精度を練習"
    else:
        raise ValueError(k)
    checks.append(fail("unless entity " + box(x - 12, 90, z - 27, 24, 40, 54)))
    return Arena(
        g,
        f"{x + 0.5} 101 {z - 22.5} 0 0",
        items,
        checks,
        "survival" if k in ("portal", "craft") else "adventure",
        tip,
        ready_plate(x, z - 20),
        entities,
        active,
        setup=setup,
    )
