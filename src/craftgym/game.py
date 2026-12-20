"""Shared physical-UI state machine: select → load → ready → active → result."""

from craftgym.arenas import arena, generate_arena
from craftgym.course_guides import guide
from craftgym.courses import COURSES, FAMILIES
from craftgym.pack import Pack, action, component, score, tell
from craftgym.stats import HISTORY_MOD, generate_stats, init_commands
from craftgym.world_ui import (
    HALL_SPAWN_OFFSET,
    LOBBY_SPAWN_Z,
    hall_center,
    hall_key,
    halls,
    lobby,
    pages,
)

DUMMY = (
    "cg_sel",
    "cg_phase",
    "cg_time",
    "cg_cd",
    "cg_result",
    "cg_window",
    "cg_rate",
    "cg_delta",
    "cg_const",
    "cg_flag",
    "cg_checkpoint",
    "cg_hp",
    "cg_health",
    "cg_prevfall",
    "cg_lastuse",
    "cg_airplaced",
    "cg_vy",
    "cg_variant",
    "cg_choice",
    "cg_sneak_prev",
    "cg_shift_ticks",
    "cg_free_ticks",
    "cg_shift_cycles",
    "cg_shift_state",
    "cg_sec",
    "cg_dec",
)
TRIGGERS = ("cg_pick", "cg_menu", "cg_exit", "cg_stats", "cg_retry")
CRITERIA = {
    "cg_deaths": "deathCount",
    "cg_wind": "minecraft.used:minecraft.wind_charge",
    "cg_pearl": "minecraft.used:minecraft.ender_pearl",
    "cg_blocks": "minecraft.used:minecraft.orange_concrete",
    "cg_placed": "minecraft.used:minecraft.white_concrete",
    "cg_trident": "minecraft.used:minecraft.trident",
    "cg_ladder": "minecraft.used:minecraft.ladder",
    **{
        f"cg_{short}": f"minecraft.used:minecraft.{item}"
        for short, item in (
            ("water", "water_bucket"),
            ("powder", "powder_snow_bucket"),
            ("web", "cobweb"),
            ("scaffold", "scaffolding"),
            ("slime", "slime_block"),
            ("hay", "hay_block"),
            ("bed", "red_bed"),
            ("boats", "oak_boat"),
        )
    },
    "cg_retry_use": "minecraft.used:minecraft.carrot_on_a_stick",
    "cg_exit_use": "minecraft.used:minecraft.warped_fungus_on_a_stick",
    "cg_sneak": "minecraft.custom:minecraft.sneak_time",
}


def dispatch(name: str, selection: str = "cg_sel") -> list[str]:
    return [
        f"execute if score @s {selection} matches {c.id} run function craftgym:{c.key}/{name}"
        for c in COURSES
    ]


def generate_setup(pack: Pack) -> None:
    pack.function(
        "load",
        ["execute unless data storage craftgym:state {schema:4} run function craftgym:setup"],
    )
    constants = {
        "two": 2,
        "history": HISTORY_MOD,
        "window": 20,
        "hundred": 100,
        "ten": 10,
        "minus": -1,
        "twenty": 20,
    }
    setup = [f"scoreboard objectives add {o} dummy" for o in DUMMY]
    setup.extend(f"scoreboard objectives add {o} trigger" for o in TRIGGERS)
    setup.extend(f"scoreboard objectives add {o} {criteria}" for o, criteria in CRITERIA.items())
    setup.extend(f"scoreboard players set #{k} cg_const {v}" for k, v in constants.items())
    for c in COURSES:
        setup.extend(init_commands(c))
    setup.append("data modify storage craftgym:state schema set value 4")
    pack.function("setup", setup)


def generate_navigation(pack: Pack) -> None:
    reset = [
        "scoreboard players set @s cg_phase 0",
        "clear @s",
        "effect clear @s",
        "effect give @s minecraft:instant_health 1 5 true",
        "forceload remove all",
        "gamemode adventure @s",
        "spawnpoint @s 0 101 0",
    ]
    pack.function(
        "game/lobby",
        [
            *reset,
            f"tp @s 0.5 101 {LOBBY_SPAWN_Z} 0 0",
            action(component("種目のボタンを押す / Select a room", "aqua")),
        ],
    )
    pack.function(
        "game/join",
        [
            "tag @s add cg_joined",
            "scoreboard players set @s cg_sel 0",
            "scoreboard players set @s cg_deaths 0",
            "function craftgym:game/lobby",
        ],
    )
    for family in FAMILIES:
        for page in range(pages(family)):
            x, z = hall_center(family, page)
            pack.function(
                hall_key(family, page), [*reset, f"tp @s {x + 0.5} 101 {z + HALL_SPAWN_OFFSET} 0 0"]
            )
    for c in COURSES:
        pack.function(
            f"{c.key}/select",
            [
                f"scoreboard players set @s cg_sel {c.id}",
                f"function craftgym:{c.key}/ensure",
                "gamemode adventure @s",
                "forceload remove all",
                f"forceload add {c.x - 24} {c.z - 30} {c.x + 24} {c.z + 30}",
                "scoreboard players set @s cg_phase 3",
                action(component("コースを準備中 / Loading drill", "aqua")),
                tell(component(c.title, "aqua", bold=True)),
                tell(component("使う場面: ", "aqua"), component(guide(c).situation)),
                tell(component("操作: ", "aqua"), component(guide(c).input)),
                tell(component("クリア条件: ", "green"), component(arena(c).tip)),
            ],
        )
        conditions = " ".join(
            f"if loaded {cx * 16} 100 {cz * 16}"
            for cx in range((c.x - 24) // 16, (c.x + 24) // 16 + 1)
            for cz in range((c.z - 30) // 16, (c.z + 30) // 16 + 1)
        )
        pack.function(
            f"{c.key}/warmup", [f"execute {conditions} run function craftgym:{c.key}/start"]
        )
    # Keep legacy triggers as an emergency accessibility route, never required.
    pack.function(
        "game/choose",
        [
            (
                "execute "
                + " ".join(f"unless score @s cg_pick matches {c.id}" for c in COURSES)
                + " run "
            )
            + tell(component("無効なコース / Invalid course", "red")),
            *dispatch("select", "cg_pick"),
            "scoreboard players set @s cg_pick 0",
        ],
    )
    pack.function(
        "game/stats",
        [
            "execute if score @s cg_sel matches 0 run "
            + tell(component("先に種目を選択 / Select a drill first", "gray")),
            *dispatch("stats"),
        ],
    )
    pack.function(
        "game/retry",
        [
            "execute if score @s cg_phase matches 2..4 unless score @s cg_phase matches 3 run function craftgym:game/restart",
        ],
    )
    pack.function("game/restart", dispatch("start"))


def generate_attempts(pack: Pack) -> None:
    pack.function(
        "game/begin",
        [
            "execute if score @s cg_phase matches 4 run function craftgym:game/begin_active",
        ],
    )
    pack.function(
        "game/begin_active",
        [
            "scoreboard players set @s cg_time 0",
            "scoreboard players set @s cg_phase 1",
            action(component("START", "green", bold=True)),
        ],
    )
    for name, value in (("success", 1), ("fail", 0)):
        pack.function(
            f"game/{name}",
            [
                f"scoreboard players set @s cg_result {value}",
                *dispatch("record"),
                *dispatch("finish"),
            ],
        )
    pack.function("game/check", dispatch("tick"))
    pack.function("game/warmup", dispatch("warmup"))
    pack.function(
        "game/ready",
        [
            "execute if score @s cg_deaths matches 1.. run function craftgym:game/restart",
            "execute if score @s cg_phase matches 4 run function craftgym:game/ready_check",
        ],
    )
    pack.function("game/ready_check", dispatch("ready"))
    pack.function("game/results", dispatch("result"))
    pack.function(
        "game/time",
        [
            "scoreboard players operation @s cg_sec = @s cg_time",
            "scoreboard players operation @s cg_sec /= #twenty cg_const",
            "scoreboard players operation @s cg_dec = @s cg_time",
            "scoreboard players operation @s cg_dec %= #twenty cg_const",
            "scoreboard players operation @s cg_dec /= #two cg_const",
        ],
    )
    pack.function(
        "game/active",
        [
            "scoreboard players add @s cg_time 1",
            "function craftgym:game/time",
            "execute store result score @s cg_hp run data get entity @s Health 10",
            "execute if score @s cg_deaths matches 1.. run scoreboard players set @s cg_hp 0",
            "scoreboard players operation @s cg_health = @s cg_hp",
            "scoreboard players operation @s cg_health /= #ten cg_const",
            "execute if score @s cg_deaths matches 1.. run function craftgym:game/fail",
            "execute if score @s cg_phase matches 1 at @s run function craftgym:game/check",
            "scoreboard players set @s cg_deaths 0",
            "execute if score @s cg_phase matches 1 run "
            + action(
                component("TIME  ", "aqua"),
                score("cg_sec"),
                component("."),
                score("cg_dec"),
                component("s"),
            ),
        ],
    )
    pack.function(
        "game/player",
        [
            "execute unless entity @s[tag=cg_joined] run function craftgym:game/join",
            *[f"scoreboard players enable @s {o}" for o in TRIGGERS],
            "execute if score @s cg_exit matches 1.. run function craftgym:game/lobby",
            "execute if score @s cg_menu matches 1.. run function craftgym:game/lobby",
            "execute unless score @s cg_pick matches 0 run function craftgym:game/choose",
            "execute if score @s cg_stats matches 1.. run function craftgym:game/stats",
            "execute if score @s cg_retry matches 1.. run function craftgym:game/retry",
            "execute if score @s cg_phase matches 2 if score @s cg_retry_use matches 1.. run function craftgym:game/retry",
            "execute if score @s cg_phase matches 2 if score @s cg_exit_use matches 1.. run function craftgym:game/lobby",
            "scoreboard players set @s cg_retry_use 0",
            "scoreboard players set @s cg_exit_use 0",
            *[f"scoreboard players set @s {o} 0" for o in TRIGGERS if o != "cg_pick"],
            "execute if score @s cg_phase matches 0 at @s if entity @s[y=-64,dy=149] run function craftgym:game/lobby",
            "execute if score @s cg_phase matches 3 run function craftgym:game/warmup",
            "execute if score @s cg_phase matches 4 at @s run function craftgym:game/ready",
            "execute if score @s cg_phase matches 1 at @s run function craftgym:game/active",
            "execute if score @s cg_phase matches 2 run function craftgym:game/results",
        ],
    )
    pack.function(
        "tick",
        [
            "execute if data storage craftgym:state {built:1b} in minecraft:overworld as @a[limit=1,sort=arbitrary] at @s run function craftgym:game/player",
        ],
    )


def generate_game(pack: Pack) -> None:
    generate_setup(pack)
    generate_navigation(pack)
    generate_attempts(pack)
    for c in COURSES:
        generate_stats(pack, c)
        generate_arena(pack, c)
    pack.function(
        "build/install",
        [
            "kill @e[type=minecraft:text_display,tag=cg_static]",
            *lobby(),
            *halls(),
            "setworldspawn 0 101 0",
            "defaultgamemode adventure",
            "difficulty normal",
            "gamerule spawnRadius 0",
            "gamerule doImmediateRespawn true",
            "gamerule doMobSpawning false",
            "gamerule doDaylightCycle false",
            "gamerule doWeatherCycle false",
            "gamerule naturalRegeneration false",
            "gamerule fallDamage true",
            "gamerule keepInventory true",
            "gamerule doTileDrops false",
            "gamerule mobGriefing false",
            "gamerule commandBlockOutput false",
            "gamerule sendCommandFeedback false",
            "time set 6000",
            "weather clear",
            "data modify storage craftgym:state built set value 1b",
            "say CRAFTGYM_BUILD_DONE",
        ],
    )
