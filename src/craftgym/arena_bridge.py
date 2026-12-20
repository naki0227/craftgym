"""Bridge forms measured from vanilla sneak-time and real bridge blocks."""

from craftgym.arena_courses import pad, start_pad
from craftgym.arena_model import Arena, ready_plate
from craftgym.courses import Course
from craftgym.geometry import box, fail, plate, plate_condition, success

FORMS = {
    "full_shift": (
        "全シフト: スニークを押し続け、後ろ向きに1個ずつ置く。",
        "if score @s cg_shift_ticks matches 5.. if score @s cg_free_ticks matches ..2",
    ),
    "half_shift": (
        "半シフト: 後退し、縁でスニーク→設置→離すを毎回繰り返す。",
        "if score @s cg_shift_ticks matches 2.. if score @s cg_free_ticks matches 2.. if score @s cg_shift_cycles matches 2..",
    ),
    "no_shift": (
        "ノーシフト: スニークを使わず、後退しながら置くリズムを合わせる。",
        "if score @s cg_shift_ticks matches 0 if score @s cg_free_ticks matches 5..",
    ),
}


def shift_measurement(c: Course, finish_z: int) -> list[str]:
    # Only measure while walking on a placed bridge block rather than the
    # starting/ending platform. Vanilla stats expose ticks, not raw key presses.
    lane = (
        f"if entity {box(c.x - 2, 101, c.z - 17, 4, 1, finish_z - (c.z - 17) - 1)} "
        "if block ~ ~-0.1 ~ minecraft:white_concrete if entity @s[nbt={OnGround:1b}]"
    )
    sneaking = "if score @s cg_sneak > @s cg_sneak_prev"
    free = "unless score @s cg_sneak > @s cg_sneak_prev"
    return [
        f"execute {lane} {sneaking} run scoreboard players add @s cg_shift_ticks 1",
        f"execute {lane} {free} run scoreboard players add @s cg_free_ticks 1",
        f"execute {lane} {free} if score @s cg_shift_state matches 1 run scoreboard players add @s cg_shift_cycles 1",
        f"execute {lane} {sneaking} run scoreboard players set @s cg_shift_state 1",
        f"execute {lane} {free} run scoreboard players set @s cg_shift_state 0",
        "scoreboard players operation @s cg_sneak_prev = @s cg_sneak",
    ]


def bridge(c: Course) -> Arena:
    x, z, k = c.x, c.z, c.technique
    g = start_pad(c)
    finish_z = z - 17 + c.value
    finish_x = x + (6 if k == "diagonal" else 0)
    finish_y = 104 if k == "up" else 100
    g.append(pad(finish_x, finish_z, 2, 5, y=finish_y, material="emerald_block"))
    g.append(plate(finish_x, finish_y + 1, finish_z + 2))
    active: list[str] = []
    criteria = f"if score @s cg_placed matches {c.value}.."
    if k in FORMS:
        tip, form = FORMS[k]
        tip += " 橋の上のスニーク時間・切替で判定。"
        criteria += " " + form
        active = shift_measurement(c, finish_z)
    else:
        # Ordered midpoints force progress in the actual requested direction,
        # rather than flat bridging followed by a late sideways turn/pillar.
        if k == "diagonal":
            first = box(x + 1, 101, z - 14, 3, 1, 4)
            second = box(x + 3, 101, z - 9, 3, 1, 3)
            tip = "斜め前方へ橋を架ける。途中2地点を通り、対岸へ。"
        else:
            first = box(x - 4, 102, z - 14, 8, 0, 4)
            second = box(x - 4, 103, z - 9, 8, 1, 3)
            tip = "橋を架けながら4マス上昇。途中2段を通り、対岸へ。"
        on_bridge = "if entity @s[nbt={OnGround:1b}] if block ~ ~-0.1 ~ minecraft:white_concrete"
        active = [
            f"execute if score @s cg_checkpoint matches 0 if entity {first} {on_bridge} run scoreboard players set @s cg_checkpoint 1",
            f"execute if score @s cg_checkpoint matches 1 if entity {second} {on_bridge} run scoreboard players set @s cg_checkpoint 2",
        ]
        criteria += " if score @s cg_checkpoint matches 2"
    finish = plate_condition(finish_x, finish_y + 1, finish_z + 2)
    return Arena(
        g,
        f"{x + 0.5} 101 {z - 22.5} 0 0",
        ["minecraft:white_concrete 64"],
        [
            success(finish + " " + criteria),
            # Reaching the destination with the wrong form/too few placements
            # is a recorded miss, not a confusing unfinished timer.
            fail(finish),
            fail("unless entity " + box(x - 11, 90, z - 27, 22, 35, 54)),
        ],
        "survival",
        tip,
        ready_plate(x, z - 20),
        active=active,
    )
