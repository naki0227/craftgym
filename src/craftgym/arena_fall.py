"""MLG and clutch drills: real fall damage, one-block launch, explicit criteria."""

from craftgym.arena_model import Arena
from craftgym.courses import Course
from craftgym.geometry import Point, box, button, fail, fill, grounded, place, success


def fall_base(
    c: Course, height: int, *, wall: bool = False, offset: int = 0
) -> tuple[list[str], str, str]:
    x, z, top = c.x, c.z, 100 + height
    geometry = [
        fill(Point(x - 9, 100, z - 12), Point(x + 9, 100, z + 12), "smooth_quartz"),
        fill(Point(x - 6, 100, z - 6), Point(x + 6, 100, z + 6), "light_gray_concrete"),
        place(x + offset, top, z, "cyan_concrete"),
        *button(x + offset + 3, top + 2, z, "退出 / EXIT", "game/lobby", tag="cg_trial_label"),
    ]
    if wall:
        geometry.append(
            fill(Point(x - 1, 101, z - 5), Point(x - 1, top - 2, z + 6), "deepslate_tiles")
        )
    return (
        geometry,
        f"{x + offset + 0.5} {top + 1} {z + 0.5} 0 65",
        "unless block ~ ~-0.1 ~ minecraft:cyan_concrete",
    )


def mounted(entity: str) -> list[str]:
    # Execute on the actual root vehicle, then preserve the player as result executor.
    return [
        "scoreboard players set #mounted cg_const 0",
        f"execute on vehicle if entity @s[type=minecraft:{entity}] run scoreboard players set #mounted cg_const 1",
        success("if score #mounted cg_const matches 1"),
    ]


def mlg(c: Course) -> Arena:
    k, x, z = c.technique, c.x, c.z
    wall = k in ("ladder", "vine", "honey")
    g, start, ready = fall_base(c, c.value, wall=wall)
    target = box(x - 8, 101, z - 11, 16, 8, 22)
    items: list[str] = []
    checks: list[str] = []
    entities: list[str] = []
    active: list[str] = []
    setup: list[str] = []
    tip = ""
    blocks = {
        "water": ("water_bucket", "water"),
        "powder": ("powder_snow_bucket", "powder_snow"),
        "web": ("cobweb", "cobweb"),
        "scaffold": ("scaffolding", "scaffolding"),
        "ladder": ("ladder", "ladder"),
        "vine": ("vine", "vine"),
    }
    if k in blocks:
        item, block = blocks[k]
        items = [f"minecraft:{item}"]
        if k in ("ladder", "vine"):
            checks = [
                success(
                    f"if entity {box(x - 2, 102, z - 5, 4, c.value - 4, 11)} if block ~ ~ ~ minecraft:{block} if score @s cg_hp matches 195.."
                )
            ]
            tip = "壁に設置して落下を止める"
        else:
            checks = [
                success(
                    f"if entity {target} if block ~ ~ ~ minecraft:{block} if score @s cg_hp matches 195.."
                )
            ]
            tip = "落下中に足元へ設置し、無傷で受け止める"
    elif k in ("slime", "hay", "bed"):
        block = {"slime": "slime_block", "hay": "hay_block", "bed": "red_bed"}[k]
        items = [f"minecraft:{block}"]
        # Slime contact bounces before a stable OnGround tick; contact surface is evaluated.
        threshold = 195 if k == "slime" else 10
        block_test = "minecraft:" + block if k != "bed" else "#minecraft:beds"
        checks = [
            success(
                f"if entity {target} if block ~ ~-0.1 ~ {block_test} if score @s cg_hp matches {threshold}.."
            )
        ]
        tip = "足元に置いて反発またはダメージを軽減。被ダメージも表示"
    elif k == "honey":
        items = ["minecraft:honey_block 4"]
        active = [
            "execute if block ~-1 ~ ~ minecraft:honey_block run scoreboard players set @s cg_flag 1",
            "execute if block ~-1 ~-1 ~ minecraft:honey_block run scoreboard players set @s cg_flag 1",
        ]
        checks = [grounded(target, "if score @s cg_flag matches 1 if score @s cg_hp matches 10..")]
        tip = "壁にハチミツを置き、側面を滑ってから着地"
    elif k == "boat":
        items = ["minecraft:oak_boat"]
        active = mounted("boat")
        tip = "足元にボートを置いて落下中に乗る"
    elif k == "minecart":
        g.extend([place(x, 101, z, "rail"), place(x, 101, z + 1, "rail")])
        items = ["minecraft:minecart"]
        active = mounted("minecart")
        tip = "レール上にトロッコを置いて乗る"
    elif k == "horse":
        entities = [
            f'summon minecraft:horse {x + 0.5} 101 {z + 0.5} {{Tame:1b,NoAI:1b,PersistenceRequired:1b,Tags:["cg_trial"],SaddleItem:{{id:"minecraft:saddle",count:1}}}}'
        ]
        active = mounted("horse")
        tip = "落下中に馬へ乗る"
    elif k == "pearl":
        items = ["minecraft:ender_pearl"]
        checks = [
            grounded(target, "if score @s cg_pearl matches 1.. if score @s cg_hp matches 140..")
        ]
        tip = "地面へパールを投げ、衝突前に転移する"
    elif k == "wind":
        items = ["minecraft:wind_charge 2"]
        checks = [
            grounded(target, "if score @s cg_wind matches 1.. if score @s cg_hp matches 195..")
        ]
        tip = "着地直前に地面へウィンドチャージを投げる"
    elif k == "mace":
        items = ["minecraft:mace"]
        entities = [
            f'summon minecraft:zombie {x + 0.5} 101 {z + 0.5} {{NoAI:1b,PersistenceRequired:1b,Silent:1b,ArmorItems:[{{}},{{}},{{}},{{id:"minecraft:netherite_helmet",count:1}}],Tags:["cg_trial","cg_target"]}}'
        ]
        active = [
            "execute if score @s cg_prevfall matches 15.. unless entity @e[tag=cg_target,distance=..12] run scoreboard players set @s cg_flag 1",
            "execute if score @s cg_prevfall matches 15.. if entity @e[tag=cg_target,nbt={HurtTime:10s},distance=..12] run scoreboard players set @s cg_flag 1",
            "execute store result score @s cg_prevfall run data get entity @s FallDistance 10",
        ]
        checks = [grounded(target, "if score @s cg_flag matches 1 if score @s cg_hp matches 195..")]
        tip = "落下中にメイスで標的をスマッシュ"
    elif k == "elytra":
        setup = ["item replace entity @s armor.chest with minecraft:elytra"]
        active = [
            "execute if entity @s[nbt={FallFlying:1b}] run scoreboard players set @s cg_flag 1"
        ]
        checks = [grounded(target, "if score @s cg_flag matches 1 if score @s cg_hp matches 195..")]
        tip = "落下中に滑空を始め、水平に安全着地"
    else:
        raise ValueError(k)
    # Real health and vehicle/contact checks come before failure on unprotected landing.
    checks.extend(
        [
            fail(
                f"if entity {box(x - 9, 100, z - 12, 18, 4, 24)} if entity @s[nbt={{OnGround:1b}}] if score @s cg_time matches 5.."
            ),
            fail("unless entity " + box(x - 12, 78, z - 15, 24, c.value + 40, 30)),
        ]
    )
    return Arena(g, start, items, checks, "survival", tip, ready, entities, active, setup=setup)


def clutch(c: Course) -> Arena:
    k, x, z = c.technique, c.x, c.z
    h = 18
    g, start, ready = fall_base(c, h, wall=True, offset=c.value)
    items = ["minecraft:orange_concrete 16"]
    target = box(x - 6, 104, z - 8, 12, 14, 16)
    checks: list[str] = []
    active: list[str] = []
    entities: list[str] = []
    block = "orange_concrete"
    tip = "壁面にブロックを置いて足場に着地"
    if k in ("ladder", "water_wall"):
        item, block = ("ladder", "ladder") if k == "ladder" else ("water_bucket", "water")
        items = [f"minecraft:{item}"]
        checks = [
            success(
                f"if entity {target} if block ~ ~ ~ minecraft:{block} if score @s cg_hp matches 195.."
            )
        ]
        tip = "壁へ設置した道具で落下を止める"
    elif k == "trapdoor":
        items, block = ["minecraft:oak_trapdoor 8"], "oak_trapdoor"
        checks = [grounded(target, "if block ~ ~-0.1 ~ minecraft:oak_trapdoor")]
        tip = "壁にトラップドアを設置し、その上で止まる"
    elif k in ("pearl", "wind"):
        g.append(fill(Point(x + 7, 107, z - 2), Point(x + 10, 107, z + 2), "emerald_block"))
        item = "ender_pearl" if k == "pearl" else "wind_charge"
        items = [f"minecraft:{item} 3"]
        stat = "cg_pearl" if k == "pearl" else "cg_wind"
        checks = [grounded(box(x + 7, 108, z - 2, 3, 1, 4), f"if score @s {stat} matches 1..")]
        tip = "落下前に道具を使い、緑色の復帰用足場へ"
    elif k in ("knockback", "combo"):
        top = 100 + h
        px = x + c.value
        g.extend(
            [
                place(
                    px,
                    top + 1,
                    z - 3,
                    'dispenser[facing=south]{Items:[{Slot:0b,id:"minecraft:arrow",count:8}]}',
                ),
                *button(
                    px + 3, top + 1, z - 2, "発射 / LAUNCH", "game/begin", tag="cg_trial_label"
                ),
            ]
        )
        active = [
            f"execute if score @s cg_time matches 1 run {place(px + 1, top + 1, z - 3, 'redstone_block')}",
            f"execute if score @s cg_time matches 5 run {place(px + 1, top + 1, z - 3, 'air')}",
            "execute if entity @s[nbt={HurtTime:10s}] run scoreboard players set @s cg_flag 1",
        ]
        if k == "combo":
            active.extend(
                [
                    f"execute if score @s cg_time matches 10 run {place(px + 1, top + 1, z - 3, 'redstone_block')}",
                    f"execute if score @s cg_time matches 15 run {place(px + 1, top + 1, z - 3, 'air')}",
                ]
            )
        checks = [
            grounded(
                target, "if block ~ ~-0.1 ~ minecraft:orange_concrete if score @s cg_flag matches 1"
            )
        ]
        ready = "if score @s cg_phase matches -1"  # launch button starts the attempt
        tip = "発射ボタンから矢のノックバックを受け、足場を設置"
    else:
        requirement = "if score @s cg_blocks matches 3.." if k == "chain" else ""
        checks = [grounded(target, f"if block ~ ~-0.1 ~ minecraft:{block} {requirement}")]
        if k == "chain":
            tip = "3個以上連続で設置し、最後の足場に着地"
    checks.extend(
        [
            fail("if entity @s[y=100,dy=3] if entity @s[nbt={OnGround:1b}]"),
            fail("unless entity " + box(x - 12, 79, z - 15, 24, 60, 30)),
        ]
    )
    return Arena(g, start, items, checks, "survival", tip, ready, entities, active)
