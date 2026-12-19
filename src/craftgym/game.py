"""Datapack state machine: lobby → active attempt → feedback → retry."""

from craftgym.arenas import arena, generate_arena, lobby
from craftgym.courses import COURSES, FAMILIES
from craftgym.pack import Pack, action, component, score, tell
from craftgym.stats import HISTORY_MOD, generate_stats, init_commands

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
)
TRIGGERS = ("cg_pick", "cg_menu", "cg_exit", "cg_stats", "cg_retry")


def control(text: str, command: str, color: str = "aqua") -> dict[str, object]:
    return component(
        text,
        color,
        clickEvent={"action": "run_command", "value": command},
        hoverEvent={"action": "show_text", "contents": {"text": command}},
    )


def dispatch(name: str, selection: str = "cg_sel") -> list[str]:
    return [
        f"execute if score @s {selection} matches {c.id} run function craftgym:{c.key}/{name}"
        for c in COURSES
    ]


def generate_game(pack: Pack) -> None:
    pack.function(
        "load",
        [
            "execute unless data storage craftgym:state {schema:1} run function craftgym:setup",
        ],
    )
    constants = {
        "two": 2,
        "history": HISTORY_MOD,
        "window": 20,
        "hundred": 100,
        "ten": 10,
        "minus": -1,
    }
    setup = [f"scoreboard objectives add {o} dummy" for o in DUMMY]
    setup.extend(f"scoreboard objectives add {o} trigger" for o in TRIGGERS)
    setup.append("scoreboard objectives add cg_deaths deathCount")
    setup.extend(f"scoreboard players set #{k} cg_const {v}" for k, v in constants.items())
    for c in COURSES:
        setup.extend(init_commands(c))
    setup.append("data modify storage craftgym:state schema set value 1")
    pack.function("setup", setup)

    menu = [
        tell(component("── CRAFTGYM / 練習メニュー ──", "aqua", bold=True)),
        tell(component("種目と難易度をクリック / Click a drill and level.", "gray")),
    ]
    for i, family in enumerate(FAMILIES):
        menu.append(
            tell(
                component(f"{family:8} ", "white", bold=True),
                *[
                    control(f"[{name}] ", f"/trigger cg_pick set {i * 3 + j + 1}", color)
                    for j, (name, color) in enumerate(
                        (("初級", "green"), ("中級", "yellow"), ("上級", "red"))
                    )
                ],
            )
        )
    menu.append(
        tell(
            control("[成績 / Stats] ", "/trigger cg_stats"),
            control("[ロビー / Lobby]", "/trigger cg_exit"),
        )
    )
    pack.function("game/menu", menu)
    pack.function(
        "game/join",
        [
            "tag @s add cg_joined",
            "scoreboard players set @s cg_sel 0",
            "scoreboard players set @s cg_deaths 0",
            "spawnpoint @s 0 101 0",
            "function craftgym:game/lobby",
        ],
    )
    pack.function(
        "game/lobby",
        [
            "scoreboard players set @s cg_phase 0",
            "clear @s",
            "forceload remove all",
            "gamemode adventure @s",
            "tp @s 0.5 101 0.5 0 0",
            "function craftgym:game/menu",
        ],
    )
    pack.function(
        "game/choose",
        [
            "execute unless score @s cg_pick matches 1..12 run "
            + tell(component("無効なコース / Invalid course.", "red")),
            *dispatch("select", "cg_pick"),
            "scoreboard players set @s cg_pick 0",
        ],
    )
    for c in COURSES:
        a = arena(c)
        pack.function(
            f"{c.key}/select",
            [
                f"scoreboard players set @s cg_sel {c.id}",
                f"function craftgym:{c.key}/ensure",
                tell(component(c.title, "aqua", bold=True)),
                tell(component(a.tip)),
                tell(
                    component("失敗後は自動で再開 / Auto-retry. ", "gray"),
                    control("[成績] ", "/trigger cg_stats"),
                    control("[難易度] ", "/trigger cg_menu"),
                    control("[戻る]", "/trigger cg_exit"),
                ),
                "forceload remove all",
                f"forceload add {c.x - 11} {c.z - 21} {c.x + 11} {c.z + 21}",
                "scoreboard players set @s cg_phase 3",
            ],
        )
        conditions = " ".join(
            f"if loaded {cx * 16} 100 {cz * 16}"
            for cx in range((c.x - 11) // 16, (c.x + 11) // 16 + 1)
            for cz in range((c.z - 21) // 16, (c.z + 21) // 16 + 1)
        )
        pack.function(
            f"{c.key}/warmup",
            [f"execute {conditions} run function craftgym:{c.key}/start"],
        )
        generate_stats(pack, c)
    pack.function(
        "game/success",
        ["scoreboard players set @s cg_result 1", *dispatch("record")],
    )
    pack.function(
        "game/fail",
        ["scoreboard players set @s cg_result 0", *dispatch("record")],
    )
    pack.function(
        "game/active",
        [
            "scoreboard players add @s cg_time 1",
            "execute if score @s cg_deaths matches 1.. run function craftgym:game/fail",
            "execute if score @s cg_phase matches 1 at @s run function craftgym:game/check",
            "scoreboard players set @s cg_deaths 0",
            "execute if score @s cg_phase matches 1 run "
            + action(
                component("練習中 / Training  ", "aqua"),
                score("cg_time"),
                component("t"),
                component("  |  /trigger cg_exit", "gray"),
            ),
        ],
    )
    pack.function("game/check", dispatch("tick"))
    pack.function("game/warmup", dispatch("warmup"))
    pack.function(
        "game/cooldown",
        [
            *dispatch("feedback"),
            "scoreboard players remove @s cg_cd 1",
            "execute if score @s cg_cd matches ..0 run function craftgym:game/restart",
        ],
    )
    pack.function("game/restart", ["scoreboard players set @s cg_deaths 0", *dispatch("start")])
    pads = ((-9, -9), (9, -9), (-9, 9), (9, 9))
    lobby_commands = [
        f"execute if entity @s[x={x - 2},y=101,z={z - 2},dx=4,dy=1,dz=4] "
        f"run function craftgym:{COURSES[i * 3].key}/select"
        for i, (x, z) in enumerate(pads)
    ]
    pack.function("game/pads", lobby_commands)
    pack.function(
        "game/player",
        [
            "execute unless entity @s[tag=cg_joined] run function craftgym:game/join",
            *[f"scoreboard players enable @s {o}" for o in TRIGGERS],
            "execute if score @s cg_exit matches 1.. run function craftgym:game/lobby",
            "execute if score @s cg_menu matches 1.. run function craftgym:game/menu",
            "execute unless score @s cg_pick matches 0 run function craftgym:game/choose",
            "execute if score @s cg_stats matches 1.. run function craftgym:game/stats",
            "execute if score @s cg_retry matches 1.. if score @s cg_phase matches 1 run function craftgym:game/fail",
            *[f"scoreboard players set @s {o} 0" for o in TRIGGERS if o != "cg_pick"],
            "execute if score @s cg_phase matches 0 at @s run function craftgym:game/pads",
            "execute if score @s cg_phase matches 2 run function craftgym:game/cooldown",
            "execute if score @s cg_phase matches 3 run function craftgym:game/warmup",
            "execute if score @s cg_phase matches 1 run function craftgym:game/active",
        ],
    )
    pack.function(
        "game/stats",
        [
            "execute if score @s cg_sel matches 0 run "
            + tell(component("先にコースを選択 / Select a course first.", "gray")),
            *dispatch("stats"),
        ],
    )
    pack.function(
        "tick",
        [
            "execute if data storage craftgym:state {built:1b} in minecraft:overworld "
            "as @a[limit=1,sort=arbitrary] at @s run function craftgym:game/player",
        ],
    )
    geometry = lobby()
    for c in COURSES:
        geometry.extend(generate_arena(pack, c))
    pack.function(
        "build/install",
        [
            "kill @e[type=minecraft:text_display,tag=cg_static]",
            *geometry,
            "setworldspawn 0 101 0",
            "defaultgamemode adventure",
            "difficulty peaceful",
            "gamerule spawnRadius 0",
            "gamerule doImmediateRespawn true",
            "gamerule doMobSpawning false",
            "gamerule doDaylightCycle false",
            "gamerule doWeatherCycle false",
            "gamerule fallDamage false",
            "gamerule keepInventory true",
            "gamerule commandBlockOutput false",
            "gamerule sendCommandFeedback false",
            "time set 6000",
            "weather clear",
            "data modify storage craftgym:state built set value 1b",
            "forceload remove all",
            "say CRAFTGYM_BUILD_DONE",
        ],
    )
