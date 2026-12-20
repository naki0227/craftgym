"""Connect drill-specific arenas to shared geometry lifecycle and physical UX."""

from craftgym.arena_bridge import bridge
from craftgym.arena_clutch import clutch
from craftgym.arena_courses import parkour
from craftgym.arena_fall import mlg
from craftgym.arena_model import Arena
from craftgym.arena_pearl import pearl
from craftgym.arena_rta import rta
from craftgym.arena_travel import travel
from craftgym.courses import Course
from craftgym.geometry import Point, box, clear_volume, fail, fill
from craftgym.guidebook import book, lectern
from craftgym.pack import Pack, action, component
from craftgym.practice_items import practice_item
from craftgym.recovery import generate_recovery, recovery_cell
from craftgym.world_ui import result_pad, start_controls


def arena(c: Course) -> Arena:
    if c.family == "TRAVEL" and c.technique == "pearl":
        return pearl(c)
    return {
        "MLG": mlg,
        "CLUTCH": clutch,
        "PARKOUR": parkour,
        "BRIDGE": bridge,
        "TRAVEL": travel,
        "RTA": rta,
    }[c.family](c)


def generate_arena(pack: Pack, c: Course) -> None:
    a, k, x, z = arena(c), c.key, c.x, c.z
    # Geometry is prebuilt for distribution; only the active stage is force-loaded.
    trial_geometry = [*a.geometry, *start_controls(c, c.title, a.start)]
    clean_entities = [
        f"kill @e[tag=cg_trial,x={x - 12},y=75,z={z - 27},dx=24,dy=100,dz=54]",
        f"kill @e[tag=cg_trial_label,x={x - 12},y=75,z={z - 27},dx=24,dy=100,dz=54]",
        *[
            f"kill @e[type=minecraft:{entity},x={x - 12},y=75,z={z - 27},dx=24,dy=100,dz=54]"
            for entity in (
                "item",
                "boat",
                "chest_boat",
                "minecart",
                "ender_pearl",
                "arrow",
                "experience_orb",
                "wind_charge",
            )
        ],
    ]
    # Only the current exercise's mutable play region is restored. Result controls
    # are outside x±12 and stay available; immutable parkour geometry is not cleared.
    reset = [
        *clean_entities,
        *(clear_volume(x, z, 77, 170, radius=11, depth=27) if a.clear_area else []),
        *trial_geometry,
    ]
    pack.function(
        f"{k}/build",
        [
            *trial_geometry,
            fill(Point(x - 11, 74, z - 27), Point(x + 11, 74, z + 27), "gray_concrete"),
            *result_pad(c),
            lectern(c, a.tip),
            *recovery_cell(c),
        ],
    )
    ready_text = (
        "感圧板で開始 | 7番 ガイド"
        if "stone_pressure_plate" in a.ready
        else "準備完了 | 7番 ガイド"
    )
    generate_recovery(pack, c)
    pack.function(
        f"{k}/start_now",
        [
            "gamemode spectator @s",
            f"tp @s {x + 17.5} 102 {z - 3.5}",
            "clear @s",
            "effect clear @s",
            *reset,
            *a.entities,
            f"spawnpoint @s {x + 17} 101 {z - 3}",
            f"gamemode {a.mode} @s",
            "effect give @s minecraft:instant_health 1 5 true",
            "effect give @s minecraft:saturation 1 5 true",
            f"tp @s {a.start}",
            f"item replace entity @s hotbar.6 with {book(c, a.tip)}",
            *[f"give @s {practice_item(c, item)}" for item in a.items],
            *a.setup,
            *[
                f"scoreboard players set @s {o} 0"
                for o in (
                    "cg_time",
                    "cg_cd",
                    "cg_deaths",
                    "cg_flag",
                    "cg_checkpoint",
                    "cg_prevfall",
                    "cg_pearl",
                    "cg_wind",
                    "cg_blocks",
                    "cg_placed",
                    "cg_trident",
                    "cg_ladder",
                    "cg_water",
                    "cg_powder",
                    "cg_web",
                    "cg_scaffold",
                    "cg_slime",
                    "cg_hay",
                    "cg_bed",
                    "cg_boats",
                    "cg_lastuse",
                    "cg_airplaced",
                    "cg_vy",
                    "cg_sneak",
                    "cg_sneak_prev",
                    "cg_shift_ticks",
                    "cg_free_ticks",
                    "cg_shift_cycles",
                    "cg_shift_state",
                )
            ],
            "scoreboard players set #boat cg_const 0",
            "scoreboard players set @s cg_phase 4",
            action(component(ready_text, "aqua")),
        ],
    )
    pack.function(
        f"{k}/ready",
        [
            f"execute if score @s cg_phase matches 4 {a.ready} run function craftgym:game/begin",
            f"execute if score @s cg_phase matches 4 unless entity {box(x - 12, 90, z - 27, 24, 84, 54)} run function craftgym:{k}/start",
            f"execute if score @s cg_phase matches 4 if score @s cg_cd matches 1.. run function craftgym:{k}/feedback",
            "execute if score @s cg_phase matches 4 if score @s cg_cd matches 1.. run scoreboard players remove @s cg_cd 1",
            "execute if score @s cg_phase matches 4 if score @s cg_cd matches 0 run "
            + action(component(ready_text, "aqua")),
        ],
    )
    pack.function(
        f"{k}/tick",
        [
            *a.active,
            *a.checks,
            fail(f"if score @s cg_time matches {c.timeout}.."),
        ],
    )
    ending = [
        f"tp @s {x + 17.5} 101 {z - 3.5} 0 0",
        "gamemode adventure @s",
        "clear @s",
        "effect give @s minecraft:fire_resistance 30 0 true",
        "effect give @s minecraft:instant_health 1 5 true",
        f"item replace entity @s hotbar.6 with {book(c, a.tip)}",
        f"function craftgym:{k}/feedback",
    ]
    # Keep the position, but remove placement items after recording the result.
    # Protect subsequent descent and prevent modifying the arena or controls.
    if c.stay_on_result:
        ending = [
            "gamemode adventure @s",
            "clear @s",
            "effect give @s minecraft:fire_resistance 30 0 true",
            f"item replace entity @s hotbar.6 with {book(c, a.tip)}",
            "effect give @s minecraft:resistance 1000000 4 true",
            """item replace entity @s hotbar.7 with minecraft:carrot_on_a_stick[minecraft:custom_name='{"text":"再挑戦（右クリック）","color":"green","italic":false}']""",
            """item replace entity @s hotbar.8 with minecraft:warped_fungus_on_a_stick[minecraft:custom_name='{"text":"ロビー（右クリック）","color":"aqua","italic":false}']""",
            "scoreboard players set @s cg_retry_use 0",
            "scoreboard players set @s cg_exit_use 0",
            f"function craftgym:{k}/feedback",
        ]
    if not c.stay_on_result:
        ending.extend(
            [
                "item replace entity @s hotbar.7 with minecraft:carrot_on_a_stick",
                "item replace entity @s hotbar.8 with minecraft:warped_fungus_on_a_stick",
                "scoreboard players set @s cg_retry_use 0",
                "scoreboard players set @s cg_exit_use 0",
            ]
        )
    if c.auto_retry:
        ending = [
            f"execute if score @s cg_result matches 0 run function craftgym:{k}/start",
            "execute if score @s cg_result matches 0 run scoreboard players set @s cg_cd 28",
            f"execute if score @s cg_result matches 0 run function craftgym:{k}/feedback",
            *["execute if score @s cg_result matches 1 run " + cmd for cmd in ending],
        ]
    pack.function(f"{k}/finish", ending)
    result = [f"function craftgym:{k}/feedback"]
    if c.stay_on_result:
        # Emergency rescue below the arena only (e.g. after walking off the world).
        # Normal landing, standing on a clutch, and walking to retry never teleport.
        result.insert(
            0,
            f"execute at @s if entity @s[y=-64,dy=149] run tp @s {x + 17.5} 101 {z - 3.5} 0 0",
        )
    pack.function(f"{k}/result", result)
