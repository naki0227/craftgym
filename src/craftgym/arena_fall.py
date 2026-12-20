"""MLG and clutch drills: real fall damage, one-block launch, explicit criteria."""

from craftgym.arena_courses import pad
from craftgym.arena_model import Arena
from craftgym.courses import Course
from craftgym.fall_layout import fall_base
from craftgym.geometry import box, fail, grounded, place, success


def mounted(entity: str) -> list[str]:
    # Execute on the actual root vehicle, then preserve the player as result executor.
    return [
        "scoreboard players set #mounted cg_const 0",
        f"execute on vehicle if entity @s[type=minecraft:{entity}] run scoreboard players set #mounted cg_const 1",
        success("if score #mounted cg_const matches 1"),
    ]


def boat_landing(c: Course) -> list[str]:
    # A real stationary boat can have OnGround:0b in Java 1.21.1, and its
    # passenger's feet can be below the hull. Use the hull's own location,
    # nearby solid ground, and vertical velocity rather than the rider's feet.
    target = box(c.x - 3, 101, c.z - 3, 6, 3, 6)
    vehicle = f"execute on vehicle at @s if entity @s[type=minecraft:boat] if entity {target}"
    return [
        "scoreboard players set #mounted cg_const 0",
        "scoreboard players set #boat_speed cg_const 9999",
        f"{vehicle} if entity @s[nbt={{OnGround:1b}}] run scoreboard players set #mounted cg_const 1",
        f"{vehicle} store result score #boat_speed cg_const run data get entity @s Motion[1] 1000",
        *[
            f"{vehicle} if score #boat_speed cg_const matches -20..20 if block ~ ~-0.5 ~ minecraft:{block} run scoreboard players set #mounted cg_const 1"
            for block in ("gold_block",)
        ],
        success("if score #mounted cg_const matches 1 if score @s cg_hp matches 195.."),
    ]


def mlg(c: Course) -> Arena:
    k, x, z = c.technique, c.x, c.z
    wall = k in ("ladder", "vine", "honey")
    g, start, ready = fall_base(c, c.value, wall=wall)
    target = box(x - 3, 102, z - 3, 6, 8, 6) if not wall else box(x - 8, 101, z - 11, 16, 8, 22)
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
            start = start.rsplit(" ", 2)[0] + " 90 55"
            active = [
                "execute store result score @s cg_vy run data get entity @s Motion[1] 1000",
                "execute if score @s cg_ladder > @s cg_lastuse if score @s cg_prevfall matches 30.. run scoreboard players set @s cg_flag 1",
                "scoreboard players operation @s cg_lastuse = @s cg_ladder",
                "execute store result score @s cg_prevfall run data get entity @s FallDistance 10",
            ]
            checks = [
                success(
                    f"if entity {box(x - 2, 102, z - 5, 4, c.value - 4, 11)} if block ~ ~ ~ minecraft:{block} if score @s cg_ladder matches 1.. if score @s cg_flag matches 1 if score @s cg_vy matches -200..200 if score @s cg_hp matches 195.."
                )
            ]
            tip = "壁に設置して落下を止める"
        else:
            usage = {
                "water": "cg_water",
                "powder": "cg_powder",
                "web": "cg_web",
                "scaffold": "cg_scaffold",
            }[k]
            extra = ""
            if k == "web":
                active = [
                    "execute store result score @s cg_vy run data get entity @s Motion[1] 1000"
                ]
                extra = " if score @s cg_vy matches -300..200"
            checks = [
                success(
                    f"if entity {target} if block ~ ~ ~ minecraft:{block} if score @s {usage} matches 1.. if score @s cg_hp matches 195..{extra}"
                )
            ]
            tip = "落下中に足元へ設置し、無傷で受け止める"
    elif k in ("slime", "hay", "bed"):
        block = {"slime": "slime_block", "hay": "hay_block", "bed": "red_bed"}[k]
        items = [f"minecraft:{block}"]
        # Slime contact bounces before a stable OnGround tick; contact surface is evaluated.
        threshold = {"slime": 195, "hay": 150, "bed": 140}[k]
        use = {"slime": "cg_slime", "hay": "cg_hay", "bed": "cg_bed"}[k]
        active = ["execute store result score @s cg_vy run data get entity @s Motion[1] 1000"]
        contact = (
            "if entity @s[nbt={OnGround:1b}]" if k == "hay" else "if score @s cg_vy matches 0.."
        )
        block_test = "minecraft:" + block if k != "bed" else "#minecraft:beds"
        checks = [
            success(
                f"if entity {target} if block ~ ~-0.1 ~ {block_test} if score @s {use} matches 1.. {contact} if score @s cg_hp matches {threshold}.."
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
        active = boat_landing(c)
        tip = "落下中にボートを設置→もう一度右クリックで乗る→地面に着地"
    elif k == "minecart":
        g.extend([place(x, 101, z, "rail"), place(x, 101, z + 1, "rail")])
        items = ["minecraft:minecart"]
        active = mounted("minecart")
        tip = "レール上にトロッコを置いて乗る"
    elif k == "horse":
        entities = [
            f'summon minecraft:horse {x + 0.5} 102 {z + 0.5} {{Tame:1b,NoAI:1b,PersistenceRequired:1b,Tags:["cg_trial"],SaddleItem:{{id:"minecraft:saddle",count:1}}}}'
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
            f'summon minecraft:zombie {x + 0.5} 102 {z + 0.5} {{NoAI:1b,PersistenceRequired:1b,Silent:1b,ArmorItems:[{{}},{{}},{{}},{{id:"minecraft:netherite_helmet",count:1}}],Tags:["cg_trial","cg_target"]}}'
        ]
        active = [
            "execute if score @s cg_prevfall matches 15.. unless entity @e[tag=cg_target,distance=..12] run scoreboard players set @s cg_flag 1",
            "execute if score @s cg_prevfall matches 15.. if entity @e[tag=cg_target,nbt={HurtTime:10s},distance=..12] run scoreboard players set @s cg_flag 1",
            "execute store result score @s cg_prevfall run data get entity @s FallDistance 10",
        ]
        checks = [grounded(target, "if score @s cg_flag matches 1 if score @s cg_hp matches 195..")]
        tip = "落下中にメイスで標的をスマッシュ"
    elif k == "elytra":
        # A real emergency deployment needs space to pull out of the dive.
        # Move the launch to one end of a long runway, not directly over the landing.
        g, start, ready = fall_base(c, c.value, launch_z=-18)
        g.extend([pad(x, z - 20, 9, 42), pad(x, z + 8, 7, 13, material="emerald_block")])
        start = f"{x + 0.5} {101 + c.value} {z - 17.5} 0 25"
        target = box(x - 7, 101, z + 8, 14, 3, 12)
        setup = ["item replace entity @s armor.chest with minecraft:elytra"]
        active = [
            "execute if entity @s[nbt={FallFlying:1b}] run scoreboard players set @s cg_flag 1"
        ]
        checks = [grounded(target, "if score @s cg_flag matches 1 if score @s cg_hp matches 195..")]
        tip = "落下中に滑空を始め、水平に安全着地"
    else:
        raise ValueError(k)
    # Let the server process the final item-use packet and water contact before
    # declaring a dry landing. Health is still the real impact health; a late
    # bucket after taking damage cannot turn a water failure into a success.
    floor = (
        box(x - 9, 100, z - 20, 18, 4, 41) if k == "elytra" else box(x - 9, 100, z - 12, 18, 4, 24)
    )
    active.extend(
        [
            f"execute if entity {floor} if entity @s[nbt={{OnGround:1b}}] if score @s cg_time matches 5.. run scoreboard players add @s cg_checkpoint 1",
            "execute unless entity @s[nbt={OnGround:1b}] run scoreboard players set @s cg_checkpoint 0",
        ]
    )
    checks.extend(
        [
            fail("if score @s cg_checkpoint matches 5.."),
            fail("unless entity " + box(x - 12, 78, z - 24, 24, c.value + 40, 48)),
        ]
    )
    return Arena(g, start, items, checks, "adventure", tip, ready, entities, active, setup=setup)
